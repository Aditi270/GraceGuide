"""Import Bible verses from a JSON file into the local SQLite corpus."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import get_settings
from app.services.bible_importer import import_verses_from_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Import Bible JSON into GraceGuide SQLite corpus")
    parser.add_argument(
        "--json",
        help="Path to verse JSON file (defaults to BIBLE_JSON_PATH from .env)",
    )
    parser.add_argument(
        "--db",
        help="SQLite output path (defaults to DATABASE_PATH from .env)",
    )
    args = parser.parse_args()

    settings = get_settings()
    json_path = Path(args.json) if args.json else settings.resolved_bible_json_path
    db_path = Path(args.db) if args.db else settings.resolved_db_path

    if not json_path or not json_path.exists():
        raise SystemExit(
            "Bible JSON file not found. Set BIBLE_JSON_PATH in backend/.env or pass --json.\n"
            "See docs/API_SETUP.md and data/bible/verses.sample.json for format."
        )

    count = import_verses_from_json(json_path, db_path)
    print(f"Imported {count} verses into {db_path}")


if __name__ == "__main__":
    main()
