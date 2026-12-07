"""Export reviewed bilingual cues aligned to the final narration."""

import argparse
import json
import math
from pathlib import Path


def clock(seconds, decimals, separator):
    unit = 10**decimals
    whole, remainder = divmod(round(seconds * unit), unit)
    hours, remainder_seconds = divmod(whole, 3600)
    minutes, seconds = divmod(remainder_seconds, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}{separator}{remainder:0{decimals}}"


def load_cues(path):
    manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    duration = float(manifest["duration_seconds"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("duration_seconds must be positive and finite")
    previous_end = 0.0
    cues = manifest["cues"]
    if not cues:
        raise ValueError("At least one translated cue is required")
    for index, cue in enumerate(cues, 1):
        start, end = float(cue["start"]), float(cue["end"])
        if not 0 <= previous_end <= start < end <= duration:
            raise ValueError(f"Cue {index} overlaps or falls outside the final audio")
        if round(start * 100) >= round(end * 100):
            raise ValueError(f"Cue {index} is too short for ASS")
        lines = [cue[key].strip() for key in ("zh", "en")]
        if any(not line or "\n" in line or "\r" in line or "-->" in line for line in lines):
            raise ValueError(f"Cue {index} requires clean, single-line Chinese and English")
        if any(any(character in line for character in "\\{}") for line in lines):
            raise ValueError(f"Cue {index} contains ASS control characters")
        previous_end = end
        yield start, end, *lines


def render(cues, kind):
    if kind == "ass":
        header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Bilingual,Noto Sans CJK SC,56,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,76,120,244,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        return header + "\n".join(
            f"Dialogue: 0,{clock(start, 2, '.')},{clock(end, 2, '.')},Bilingual,,0,0,0,,"
            + zh + r"\N{\fs34}" + en for start, end, zh, en in cues
        ) + "\n"
    sep = "," if kind == "srt" else "."
    blocks = [
        f"{index}\n{clock(start, 3, sep)} --> {clock(end, 3, sep)}\n{zh}\n{en}"
        for index, (start, end, zh, en) in enumerate(cues, 1)
    ]
    return ("WEBVTT\n\n" if kind == "vtt" else "") + "\n\n".join(blocks) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output_prefix", type=Path)
    args = parser.parse_args()
    outputs = {kind: args.output_prefix.with_suffix("." + kind) for kind in ("srt", "vtt", "ass")}
    try:
        cues = list(load_cues(args.cues))
        if any(path.exists() for path in outputs.values()):
            raise ValueError("Choose a new output prefix")
        for kind, path in outputs.items():
            with path.open("x", encoding="utf-8") as stream:
                stream.write(render(cues, kind))
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
