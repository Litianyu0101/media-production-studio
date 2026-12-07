"""List source files available to a media-production task."""

import argparse
import json
import stat
from pathlib import Path


MEDIA_TYPES = {
    "video": ".mp4 .mov .m4v .mkv .webm .avi .mts .mxf",
    "audio": ".wav .mp3 .m4a .aac .flac .ogg .opus",
    "image": ".jpg .jpeg .png .webp .heic .gif .tif .tiff .svg",
    "document": ".pdf .docx .pptx .xlsx .txt .md .csv .json",
    "subtitles": ".srt .vtt .ass",
}
TYPE_BY_SUFFIX = {
    suffix: kind for kind, suffixes in MEDIA_TYPES.items() for suffix in suffixes.split()
}


def inventory(root: Path) -> dict:
    files = []
    ignored = []
    pending = [root]
    while pending:
        directory = pending.pop()
        for entry in sorted(directory.iterdir(), key=lambda path: (path.name.casefold(), path.name)):
            info = entry.lstat()
            relative = entry.relative_to(root).as_posix()
            if entry.name.startswith((".", "~$")):
                continue
            reparse = getattr(info, "st_file_attributes", 0) & getattr(
                stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0
            )
            if stat.S_ISLNK(info.st_mode) or reparse:
                ignored.append({"path": relative, "reason": "link or reparse point"})
            elif stat.S_ISDIR(info.st_mode):
                pending.append(entry)
            elif stat.S_ISREG(info.st_mode):
                kind = TYPE_BY_SUFFIX.get(entry.suffix.lower())
                if kind is None:
                    ignored.append({"path": relative, "reason": "unsupported suffix"})
                else:
                    files.append({"path": relative, "type": kind, "bytes": info.st_size})
    return {
        "root": str(root),
        "files": sorted(files, key=lambda item: (item["path"].casefold(), item["path"])),
        "ignored": sorted(ignored, key=lambda item: (item["path"].casefold(), item["path"])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inbox", nargs="?", default=Path("inbox"), type=Path)
    args = parser.parse_args()
    try:
        root = args.inbox.resolve(strict=True)
        if not root.is_dir():
            parser.error(f"Not a directory: {args.inbox}")
        result = inventory(root)
    except OSError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
