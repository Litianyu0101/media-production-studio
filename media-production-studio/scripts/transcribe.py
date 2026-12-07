import argparse
import json
from dataclasses import asdict
from pathlib import Path

from faster_whisper import WhisperModel


def main():
    parser = argparse.ArgumentParser(description="Transcribe local speech with word timestamps.")
    parser.add_argument("media", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--models", type=Path, default=None)
    parser.add_argument("--model", default="small")
    parser.add_argument("--language", default="zh")
    args = parser.parse_args()

    media = args.media.resolve(strict=True)
    output = args.output.resolve()
    if output.exists():
        parser.error("Output already exists. Choose a new path.")
    model = WhisperModel(
        args.model, device="cpu", compute_type="int8",
        cpu_threads=4, download_root=str(args.models) if args.models else None, local_files_only=True,
    )
    segments, info = model.transcribe(str(media), language=args.language, word_timestamps=True)
    result = {
        "source": str(media),
        "time_unit": "seconds",
        "language": info.language,
        "segments": [asdict(segment) for segment in segments],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
