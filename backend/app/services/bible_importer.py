from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from app.config import Settings, get_settings


def import_verses_from_json(json_path: Path, db_path: Path, translation: str | None = None) -> int:
    settings = get_settings()
    translation = translation or settings.bible_translation
    verses = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(verses, list):
        raise ValueError("Bible JSON must be a list of verse objects.")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    inserted = 0
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS verses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                verse INTEGER NOT NULL,
                text TEXT NOT NULL,
                translation TEXT NOT NULL,
                UNIQUE(book, chapter, verse, translation)
            )
            """
        )
        for item in verses:
            conn.execute(
                """
                INSERT OR REPLACE INTO verses (book, chapter, verse, text, translation)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    item["book"],
                    int(item["chapter"]),
                    int(item["verse"]),
                    item["text"],
                    item.get("translation", translation),
                ),
            )
            inserted += 1
        conn.commit()
    return inserted


def seed_from_configured_source(settings: Settings | None = None) -> int:
    settings = settings or get_settings()
    json_path = settings.resolved_bible_json_path
    if json_path and json_path.exists():
        return import_verses_from_json(json_path, settings.resolved_db_path)
    return 0
