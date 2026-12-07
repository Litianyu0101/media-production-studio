"""Mark possible cuts in a transcript produced by transcribe.py."""

import argparse
import json
import unicodedata
from pathlib import Path


def comparable(text):
    return "".join(char for char in unicodedata.normalize("NFKC", text).casefold()
                   if char.isalnum())


def candidates(segments, pause):
    previous = None
    seen = {}
    findings = []
    for segment in segments:
        start, end = segment["start"], segment["end"]
        if not 0 <= start < end:
            raise ValueError("Invalid transcript segment")
        if previous and start - previous["end"] >= pause:
            findings.append({"type": "pause", "start": previous["end"], "end": start})
        text = comparable(segment["text"])
        if text in {"嗯", "呃", "啊", "那个", "um", "uh", "er"}:
            findings.append({"type": "standalone_filler", "start": start, "end": end})
        if len(text) >= 8 and text in seen:
            findings.append({
                "type": "repeated_line", "start": start, "end": end,
                "earlier_start": seen[text]["start"], "earlier_end": seen[text]["end"],
                "text": segment["text"],
            })
        if text:
            seen.setdefault(text, segment)
        previous = segment
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--pause", type=float, default=1.0)
    args = parser.parse_args()
    if args.pause <= 0:
        parser.error("--pause must be positive")
    try:
        data = json.loads(args.transcript.read_text(encoding="utf-8-sig"))
        report = {"source": data["source"], "candidates": candidates(data["segments"], args.pause)}
        with args.report.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
