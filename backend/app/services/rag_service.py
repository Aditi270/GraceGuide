from __future__ import annotations

from app.config import Settings, get_settings
from app.models.schemas import ScriptureCitation
from app.services.bible_service import get_bible_service

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings

    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False


class RAGService:
    COLLECTION_NAME = "bible_verses"

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.bible = get_bible_service()
        self.collection = None
        if CHROMA_AVAILABLE and self.bible.verse_count() > 0:
            self._init_chroma()

    def _init_chroma(self) -> None:
        chroma_path = self.settings.resolved_chroma_path
        chroma_path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        collection = client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        if collection.count() == 0:
            ids: list[str] = []
            documents: list[str] = []
            metadatas: list[dict[str, str | int]] = []
            for verse in self.bible.iter_all_verses():
                ref = f"{verse['book']} {verse['chapter']}:{verse['verse']}"
                ids.append(ref)
                documents.append(f"{ref} — {verse['text']}")
                metadatas.append(
                    {
                        "book": str(verse["book"]),
                        "chapter": int(verse["chapter"]),
                        "verse": int(verse["verse"]),
                        "reference": ref,
                    }
                )
            if ids:
                collection.add(ids=ids, documents=documents, metadatas=metadatas)
        self.collection = collection

    def retrieve(self, query: str, limit: int = 5) -> list[ScriptureCitation]:
        if self.collection is not None and self.collection.count() > 0:
            results = self.collection.query(query_texts=[query], n_results=min(limit, 10))
            citations: list[ScriptureCitation] = []
            metadatas = results.get("metadatas", [[]])[0]
            for meta in metadatas:
                if not meta:
                    continue
                ref = str(meta.get("reference", ""))
                verified = self.bible.lookup(ref)
                if verified:
                    citations.append(verified)
            if citations:
                return citations[:limit]
        return self.bible.search_keyword(query, limit=limit)


_rag_service: RAGService | None = None


def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
