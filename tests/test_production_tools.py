"""Smoke test the portable subtitle, cut-review, and video inspection path."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "media-production-studio" / "scripts"


def run(root, command, expected=0):
    result = subprocess.run(command, cwd=root, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.returncode != expected:
        raise AssertionError(f"{command}: {result.stderr}")
    return result.stdout


def write_json(path, content):
    path.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg and FFprobe required")
class ProductionSmokeTest(unittest.TestCase):
    def test_subtitles_cut_candidates_and_video_gate(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_json(root / "transcript.json", {"source": "fixture", "segments": [
                {"start": 0.2, "end": 0.4, "text": "嗯。"},
                {"start": 1.6, "end": 2.2, "text": "这是一个可以核查的例子"},
                {"start": 2.5, "end": 3.1, "text": "这是一个可以核查的例子。"},
            ]})
            run(root, [sys.executable, str(SCRIPTS / "review_transcript.py"), "transcript.json", "cuts.json"])
            cuts = json.loads((root / "cuts.json").read_text(encoding="utf-8"))["candidates"]
            self.assertEqual([cut["type"] for cut in cuts], ["standalone_filler", "pause", "repeated_line"])

            write_json(root / "cues.json", {"duration_seconds": 4, "cues": [
                {"start": 0.35, "end": 2.8, "zh": "先看三个重点。", "en": "Start with three key points."},
            ]})
            run(root, [sys.executable, str(SCRIPTS / "bilingual_subtitles.py"), "cues.json", "demo"])
            for name in ("demo.srt", "demo.vtt", "demo.ass"):
                self.assertIn("先看三个重点。", (root / name).read_text(encoding="utf-8"))
            run(root, ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                       "testsrc2=size=270x480:rate=30:duration=4", "-f", "lavfi", "-i",
                       "sine=frequency=440:sample_rate=48000:duration=4", "-vf",
                       "subtitles=demo.ass", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "demo.mp4"])
            checker = [sys.executable, str(SCRIPTS / "check_video.py"), "demo.mp4"]
            run(root, checker + ["report.json", "--width", "270", "--height", "480", "--frames", "frames"])
            report = json.loads((root / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "needs_review")
            self.assertIsNotNone(report["findings"]["integrated_lufs"])
            self.assertEqual(len(list((root / "frames").glob("*.png"))), 3)
            run(root, checker + ["bad.json", "--width", "480", "--height", "270"], expected=2)
            blocked = json.loads((root / "bad.json").read_text(encoding="utf-8"))
            self.assertIn("wrong_dimensions", blocked["technical_blockers"])


if __name__ == "__main__":
    unittest.main()
