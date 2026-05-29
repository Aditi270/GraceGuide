from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass

from app.config import Settings, get_settings
from app.models.schemas import ScriptureCitation
from app.services.bible_importer import seed_from_configured_source
from app.utils.config_loader import get_book_aliases


@dataclass
class ParsedReference:
    book: str
    chapter: int
    verse_start: int
    verse_end: int | None = None

    @property
    def reference(self) -> str:
        if self.verse_end and self.verse_end != self.verse_start:
            return f"{self.book} {self.chapter}:{self.verse_start}-{self.verse_end}"
        return f"{self.book} {self.chapter}:{self.verse_start}"


class BibleService:
    REFERENCE_PATTERN = re.compile(
        r"(?i)\b(?:(?:1|2|3)\s*)?(?:[a-z]+\.?)\s+\d{1,3}:\d{1,3}(?:-\d{1,3})?\b"
    )

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.db_path = self.settings.resolved_db_path
        self.book_aliases = get_book_aliases()
        self._ensure_database()

    def _ensure_database(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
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
            count = conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
            conn.commit()

        if count == 0:
            seed_from_configured_source(self.settings)

    def _known_books(self) -> set[str]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT DISTINCT book FROM verses").fetchall()
        return {row[0] for row in rows}

    def normalize_book(self, raw: str) -> str | None:
        cleaned = raw.strip().lower().replace(".", "")
        if cleaned in self.book_aliases:
            return self.book_aliases[cleaned]
        title = raw.strip().title()
        if title in self._known_books():
            return title
        return self.book_aliases.get(title.lower())

    def parse_reference(self, reference: str) -> ParsedReference | None:
        ref = reference.strip()
        match = re.match(
            r"(?i)^((?:1|2|3)\s*[A-Za-z]+|[A-Za-z]+)\s+(\d{1,3}):(\d{1,3})(?:-(\d{1,3}))?$",
            ref,
        )
        if not match:
            return None
        book = self.normalize_book(match.group(1))
        if not book:
            return None
        return ParsedReference(
            book=book,
            chapter=int(match.group(2)),
            verse_start=int(match.group(3)),
            verse_end=int(match.group(4)) if match.group(4) else None,
        )

    def lookup(self, reference: str) -> ScriptureCitation | None:
        parsed = self.parse_reference(reference)
        if not parsed:
            return None

        with sqlite3.connect(self.db_path) as conn:
            end = parsed.verse_end or parsed.verse_start
            rows = conn.execute(
                """
                SELECT verse, text FROM verses
                WHERE book = ? AND chapter = ? AND verse BETWEEN ? AND ?
                ORDER BY verse
                """,
                (parsed.book, parsed.chapter, parsed.verse_start, end),
            ).fetchall()

        if not rows:
            return None

        return ScriptureCitation(
            reference=parsed.reference,
            text=" ".join(row[1] for row in rows),
            translation=self.settings.bible_translation,
            verified=True,
        )

    def extract_references(self, text: str) -> list[str]:
        return list({m.group(0).strip() for m in self.REFERENCE_PATTERN.finditer(text)})

    def verify_citations_in_text(self, text: str) -> tuple[list[ScriptureCitation], list[str]]:
        citations: list[ScriptureCitation] = []
        warnings: list[str] = []
        seen: set[str] = set()
        for ref in self.extract_references(text):
            key = ref.lower()
            if key in seen:
                continue
            seen.add(key)
            citation = self.lookup(ref)
            if citation:
                citations.append(citation)
            else:
                warnings.append(
                    f"Could not verify scripture reference '{ref}'. "
                    "Import the verse into your local Bible JSON — see docs/API_SETUP.md."
                )
        return citations, warnings

    def search_keyword(self, query: str, limit: int = 5) -> list[ScriptureCitation]:
        tokens = [t for t in re.findall(r"[a-zA-Z']+", query.lower()) if len(t) > 2]
        if not tokens:
            return []
        conditions = " OR ".join(["text LIKE ?"] * len(tokens))
        params = [f"%{token}%" for token in tokens]
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                f"""
                SELECT book, chapter, verse, text, translation FROM verses
                WHERE {conditions}
                LIMIT ?
                """,
                (*params, limit),
            ).fetchall()
        return [
            ScriptureCitation(
                reference=f"{book} {chapter}:{verse}",
                text=text,
                translation=translation,
                verified=True,
            )
            for book, chapter, verse, text, translation in rows
        ]

    def iter_all_verses(self) -> list[dict[str, str | int]]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT book, chapter, verse, text, translation FROM verses ORDER BY id"
            ).fetchall()
        return [
            {
                "book": book,
                "chapter": chapter,
                "verse": verse,
                "text": text,
                "translation": translation,
            }
            for book, chapter, verse, text, translation in rows
        ]

    def verse_count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]

    def suggest_similar_references(self, reference: str, limit: int = 3) -> list[str]:
        parsed = self.parse_reference(reference)
        if not parsed:
            return []
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT DISTINCT book || ' ' || chapter || ':' || verse
                FROM verses
                WHERE book = ? AND chapter = ?
                LIMIT ?
                """,
                (parsed.book, parsed.chapter, limit),
            ).fetchall()
        return [row[0] for row in rows]


_bible_service: BibleService | None = None


def get_bible_service() -> BibleService:
    global _bible_service
    if _bible_service is None:
        _bible_service = BibleService()
    return _bible_service
