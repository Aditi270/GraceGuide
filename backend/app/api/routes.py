from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    ImageRequest,
    ImageResponse,
    VerseLookupRequest,
    VerseLookupResponse,
)
from app.services.bible_service import get_bible_service
from app.services.chat_service import get_chat_service
from app.services.memory_service import get_memory_service

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str | bool | int]:
    from app.config import get_settings
    from app.services.bible_service import get_bible_service

    settings = get_settings()
    bible = get_bible_service()
    return {
        "status": "ok",
        "service": "graceguide-api",
        "llm_configured": settings.has_llm,
        "local_bible_json": settings.has_local_bible,
        "verse_count": bible.verse_count(),
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    service = get_chat_service()
    return await service.chat(request)


@router.post("/image", response_model=ImageResponse)
async def generate_image(request: ImageRequest) -> ImageResponse:
    service = get_chat_service()
    return await service.generate_image(request)


@router.post("/verse/lookup", response_model=VerseLookupResponse)
async def lookup_verse(request: VerseLookupRequest) -> VerseLookupResponse:
    bible = get_bible_service()
    citation = bible.lookup(request.reference)
    if citation:
        return VerseLookupResponse(found=True, citation=citation)
    suggestions = bible.suggest_similar_references(request.reference)
    return VerseLookupResponse(found=False, suggestions=suggestions)


@router.delete("/session/{session_id}")
async def clear_session(session_id: str) -> dict[str, str]:
    get_memory_service().clear(session_id)
    return {"status": "cleared", "session_id": session_id}
