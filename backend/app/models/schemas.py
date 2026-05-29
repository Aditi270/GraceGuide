from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Denomination(str, Enum):
    NON_DENOMINATIONAL = "non_denominational"
    CATHOLIC = "catholic"
    PROTESTANT = "protestant"
    ORTHODOX = "orthodox"
    ANGLICAN = "anglican"
    PENTECOSTAL = "pentecostal"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    role: MessageRole
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=8000)
    session_id: str = Field(..., min_length=1, max_length=128)
    denomination: Denomination = Denomination.NON_DENOMINATIONAL
    generate_image: bool = False
    history: list[ChatMessage] = Field(default_factory=list)


class ScriptureCitation(BaseModel):
    reference: str
    text: str
    translation: str = "WEB"
    verified: bool = True


class SafetyResult(BaseModel):
    allowed: bool
    category: str | None = None
    reason: str | None = None
    severity: str = "none"


class ChatResponse(BaseModel):
    reply: str
    citations: list[ScriptureCitation] = Field(default_factory=list)
    safety: SafetyResult
    denomination: Denomination
    image_url: str | None = None
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ImageRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., min_length=1, max_length=128)
    denomination: Denomination = Denomination.NON_DENOMINATIONAL


class ImageResponse(BaseModel):
    image_url: str | None = None
    revised_prompt: str | None = None
    safety: SafetyResult
    warnings: list[str] = Field(default_factory=list)


class VerseLookupRequest(BaseModel):
    reference: str = Field(..., min_length=3, max_length=100)


class VerseLookupResponse(BaseModel):
    found: bool
    citation: ScriptureCitation | None = None
    suggestions: list[str] = Field(default_factory=list)
