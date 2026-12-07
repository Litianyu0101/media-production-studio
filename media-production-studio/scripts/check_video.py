"""Measure an exported video and produce a report for editorial review."""

import argparse
import json
import re
import subprocess
from pathlib import Path


def run(*command):
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip()[-1200:] or f"{command[0]} failed")
    return result


def inspect(source, args):
    metadata = json.loads(run(
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source)
    ).stdout)
    streams = metadata["streams"]
    video = next((stream for stream in streams if stream["codec_type"] == "video"
                  and not stream.get("disposition", {}).get("attached_pic")), None)
    audio = next((stream for stream in streams if stream["codec_type"] == "audio"), None)
    blockers = []
    if not video:
        blockers.append("missing_video")
    if not audio:
        blockers.append("missing_audio")
    if video and args.width and [video["width"], video["height"]] != [args.width, args.height]:
        blockers.append("wrong_dimensions")

    findings = {}
    if video:
        log = run(
            "ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-xerror", "-i", str(source),
            "-map", f"0:{video['index']}", "-an", "-vf",
            f"blackdetect=d={args.black_seconds}:pix_th=0.10,freezedetect=n=-55dB:d=1",
            "-f", "null", "-"
        ).stderr
        findings["black_intervals"] = [
            [float(start), float(end)] for start, end in re.findall(
                r"black_start:(\S+)\s+black_end:(\S+)", log
            )
        ]
        findings["freeze_starts"] = [float(time) for time in re.findall(r"freeze_start:\s*(\S+)", log)]

    if audio:
        log = run(
            "ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-xerror", "-i", str(source),
            "-map", f"0:{audio['index']}", "-vn", "-af",
            f"silencedetect=n=-50dB:d={args.silence_seconds},ebur128=peak=true", "-f", "null", "-"
        ).stderr
        findings["silence_intervals"] = [
            [float(start), float(end)] for start, end in re.findall(
                r"silence_start:\s*(\S+)[\s\S]*?silence_end:\s*(\S+)", log
            )
        ]
        summary = log.rsplit("Summary:", 1)[-1]
        loudness = re.search(r"\bI:\s*(-?[\d.]+)\s+LUFS", summary)
        peak = re.search(r"\bPeak:\s*(-?[\d.]+)\s+dBFS", summary)
        findings["integrated_lufs"] = float(loudness[1]) if loudness else None
        findings["true_peak_dbtp"] = float(peak[1]) if peak else None
        if peak and float(peak[1]) > args.peak:
            blockers.append("true_peak_above_target")

    duration = float(metadata.get("format", {}).get("duration") or 0)
    if duration <= 0:
        blockers.append("invalid_duration")
    if args.frames and duration > 0 and video:
        args.frames.mkdir(parents=True, exist_ok=False)
        for name, seconds in (("first", 0), ("middle", duration / 2),
                              ("near-end", max(0, duration - 0.15))):
            run("ffmpeg", "-hide_banner", "-v", "error", "-ss", str(seconds), "-i",
                str(source), "-map", f"0:{video['index']}", "-frames:v", "1",
                str(args.frames / f"{name}.png"))
    return {
        "source": str(source), "duration_seconds": duration,
        "dimensions": [video["width"], video["height"]] if video else None,
        "video_codec": video["codec_name"] if video else None,
        "color_transfer": video.get("color_transfer") if video else None,
        "audio_codec": audio["codec_name"] if audio else None,
        "technical_blockers": blockers, "findings": findings,
        "status": "technical_block" if blockers else "needs_review",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--frames", type=Path)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--peak", type=float, default=-1.0)
    parser.add_argument("--black-seconds", type=float, default=0.25)
    parser.add_argument("--silence-seconds", type=float, default=0.8)
    args = parser.parse_args()
    if bool(args.width) != bool(args.height) or args.black_seconds <= 0 or args.silence_seconds <= 0:
        parser.error("Supply width and height together and use positive detection thresholds")
    try:
        source = args.video.resolve(strict=True)
        if args.report.exists():
            raise ValueError("Choose a new report path")
        report = inspect(source, args)
        with args.report.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
    raise SystemExit(2 if report["technical_blockers"] else 0)


if __name__ == "__main__":
    main()
