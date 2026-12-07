import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1] / "media-production-studio/scripts/studio.py"


def cli(*args):
    return subprocess.run([sys.executable, str(STUDIO), *map(str, args)], capture_output=True,
                          text=True, encoding="utf-8")


class StudioTests(unittest.TestCase):
    def test_plan_catalog_and_version(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fields = dict(line="", visual="Title", motion="", caption="", sound="", transition="")
            plan = {
                "platform": "douyin", "mode": "policy", "tier": "standard", "duration_seconds": 4,
                "shots": [dict(fields, start=0, end=1, type="cover"),
                          dict(fields, start=1, end=4, type="footage")],
            }
            source = root / "plan.json"
            source.write_text(json.dumps(plan), encoding="utf-8")
            output = root / "verified.json"
            result = cli("plan", source, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["broll_percent"], 75)
            plan["shots"][1]["start"] = 0.5
            source.write_text(json.dumps(plan), encoding="utf-8")
            result = cli("plan", source, root / "invalid.json")
            self.assertIn("gap or overlap", result.stderr)
            self.assertEqual(result.returncode, 2)

            inbox = root / "inbox"
            inbox.mkdir()
            (inbox / "one.txt").write_bytes(b"same")
            (inbox / "two.txt").write_bytes(b"same")
            metadata = root / "metadata.json"
            metadata.write_text('{"one.txt":{"license":"test-only"}}', encoding="utf-8")
            catalog = root / "catalog.json"
            result = cli("catalog", inbox, catalog, "--metadata", metadata)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(catalog.read_text(encoding="utf-8"))
            self.assertEqual(data["byte_identical_groups"], [["one.txt", "two.txt"]])
            self.assertEqual(data["files"][0]["metadata"]["license"], "test-only")

            for version in ("v001", "v002"):
                result = cli("version", root, "topic", "--note", "Smoke test")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["version"], version)
                self.assertTrue((root / "output" / "topic" / version / "version.json").is_file())


if __name__ == "__main__":
    unittest.main()
