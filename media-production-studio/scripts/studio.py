"""Run Media Production Studio tools and validate reusable project artifacts."""

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

from scan_inbox import inventory


HERE = Path(__file__).resolve().parent
STEPS = {
    "scan": "scan_inbox.py", "transcribe": "transcribe.py", "cuts": "review_transcript.py",
    "subtitles": "bilingual_subtitles.py", "voice": "clone_voice.py", "qc": "check_video.py",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def emit(report, destination=None):
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if destination is None:
        sys.stdout.write(payload.encode(sys.stdout.encoding or "utf-8", "backslashreplace")
                         .decode(sys.stdout.encoding or "utf-8"))
    else:
        with destination.open("x", encoding="utf-8") as output:
            output.write(payload)


def plan(args):
    profile = read_json(args.profiles)
    job = read_json(args.input)
    platform = job["platform"]
    rules = profile["platforms"][platform]
    tier, mode = job["tier"], job["mode"]
    tier_settings = profile["tiers"][tier]
    mode_direction = profile["modes"][mode]
    if platform in ("xiaohongshu", "zhihu"):
        raise ValueError("This storyboard validator expects a video platform")
    previous_end = 0.0
    broll = 0.0
    shots = job["shots"]
    if not shots:
        raise ValueError("Include at least one shot")
    for index, shot in enumerate(shots, 1):
        try:
            start, end = float(shot["start"]), float(shot["end"])
            if not math.isfinite(start) or not math.isfinite(end) or end <= start or start < 0:
                raise ValueError("Invalid time range")
            if abs(start - previous_end) > 0.001:
                raise ValueError("Timeline contains a gap or overlap")
            kind = shot["type"]
            if kind not in {"cover", "presenter", "photo", "footage", "graphic"}:
                raise ValueError("Unknown shot type")
            for field in ("line", "visual", "motion", "caption", "sound", "transition"):
                if not isinstance(shot[field], str):
                    raise ValueError(f"{field} must be a string")
            if not shot["visual"].strip():
                raise ValueError("Describe the intended visual")
            if index == 1 and rules.get("firstFrameCover") and kind != "cover":
                raise ValueError("The first shot must be the requested cover")
            if kind in {"photo", "footage"}:
                broll += end - start
            previous_end = end
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Shot {index}: {error}") from error
    if not math.isclose(float(job["duration_seconds"]), previous_end, abs_tol=0.001, rel_tol=0):
        raise ValueError("Duration does not match the last shot")
    emit({
        "platform": platform, "mode": mode, "tier": tier,
        "direction": mode_direction, "tier_settings": tier_settings,
        "duration_seconds": previous_end, "broll_percent": round(broll / previous_end * 100, 1),
        "broll_reference_range": rules.get("broll"), "shots": shots,
    }, args.output)


def probe(argv):
    if not shutil.which(argv[0]):
        return None
    try:
        result = subprocess.run(argv, capture_output=True, encoding="utf-8",
                                errors="replace", timeout=8, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip().splitlines()


def doctor(args):
    space = shutil.disk_usage(args.workspace.resolve(strict=True))
    gpu = probe(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader"])
    versions = {}
    for name, flag in (("ffmpeg", "-version"), ("ffprobe", "-version"), ("node", "--version")):
        lines = probe([name, flag])
        versions[name] = lines[0] if lines else None
    emit({
        "python": sys.version.split()[0], "tools": versions,
        "nvidia_gpu_rows_mib": gpu, "disk_free_gib": round(space.free / 2**30, 2),
    })


def catalog(args):
    root = args.inbox.resolve(strict=True)
    tags = read_json(args.metadata) if args.metadata else {}
    report = inventory(root)
    groups = {}
    for asset in report["files"]:
        path = asset["path"]
        with (root / path).open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        asset["sha256"] = digest
        asset["metadata"] = tags.get(path, {})
        groups.setdefault(digest, []).append(path)
    report["byte_identical_groups"] = [paths for paths in groups.values() if len(paths) > 1]
    report["metadata_paths_without_files"] = sorted(set(tags) - {a["path"] for a in report["files"]})
    emit(report, args.output)


def version(args):
    root = args.project.resolve(strict=True)
    if not root.is_dir() or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.slug):
        raise ValueError("Choose an existing project and an ASCII topic slug")
    versions = root / "output" / args.slug
    if not versions.resolve().is_relative_to(root):
        raise ValueError("Output must stay inside the project")
    versions.mkdir(parents=True, exist_ok=True)
    highest = max((int(p.name[1:]) for p in versions.iterdir()
                   if re.fullmatch(r"v[0-9]+", p.name)), default=0)
    while True:
        highest += 1
        target = versions / f"v{highest:03d}"
        try:
            target.mkdir()
            break
        except FileExistsError:
            continue
    record = {"topic": args.slug, "version": target.name, "note": args.note, "status": "in_production"}
    emit(record, target / "version.json")
    emit({"path": str(target), **record})


def main():
    if len(sys.argv) > 1 and sys.argv[1] in STEPS:
        return subprocess.call([sys.executable, str(HERE / STEPS[sys.argv[1]]), *sys.argv[2:]])
    parser = argparse.ArgumentParser(description=__doc__, epilog="Existing tools: " + ", ".join(STEPS))
    sub = parser.add_subparsers(dest="step", required=True)
    check = sub.add_parser("doctor", help="Inspect local tools, GPU and free workspace disk")
    check.add_argument("workspace", nargs="?", default=Path.cwd(), type=Path)
    check.set_defaults(handler=doctor)
    storyboard = sub.add_parser("plan", help="Validate a finished storyboard JSON")
    storyboard.add_argument("input", type=Path)
    storyboard.add_argument("output", type=Path)
    storyboard.add_argument("--profiles", type=Path, default=HERE.parent / "assets" / "production-profiles.json")
    storyboard.set_defaults(handler=plan)
    assets = sub.add_parser("catalog", help="Index project assets and find exact duplicates")
    assets.add_argument("inbox", type=Path)
    assets.add_argument("output", type=Path)
    assets.add_argument("--metadata", type=Path)
    assets.set_defaults(handler=catalog)
    release = sub.add_parser("version", help="Allocate a new output version directory")
    release.add_argument("project", type=Path)
    release.add_argument("slug")
    release.add_argument("--note", default="")
    release.set_defaults(handler=version)
    args = parser.parse_args()
    try:
        args.handler(args)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
