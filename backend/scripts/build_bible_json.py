"""Convert midvash WEB format to GraceGuide flat verse JSON."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def convert(source: Path, output: Path, translation: str = "WEB") -> int:
    payload = json.loads(source.read_text(encoding="utf-8"))
    verses: list[dict] = []

    for book in payload["books"]:
        book_name = book.get("englishName") or book.get("book")
        if book_name == "Psalms":
            book_name = "Psalm"
        for chapter in book["chapters"]:
            chapter_num = chapter["chapter"]
            for verse in chapter["verses"]:
                verses.append(
                    {
                        "book": book_name,
                        "chapter": chapter_num,
                        "verse": verse["number"],
                        "text": verse["text"].strip(),
                        "translation": translation,
                    }
                )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(verses, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(verses)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build GraceGuide Bible JSON from WEB source")
    parser.add_argument(
        "--source",
        default=str(Path(__file__).resolve().parents[2] / "data" / "bible" / "web_raw.json"),
    )
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parents[2] / "data" / "bible" / "web.json"),
    )
    args = parser.parse_args()

    count = convert(Path(args.source), Path(args.output))
    print(f"Wrote {count} verses to {args.output}")


if __name__ == "__main__":
    main()
