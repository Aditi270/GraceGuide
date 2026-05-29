from __future__ import annotations

from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    Denomination,
    ImageRequest,
    ImageResponse,
    MessageRole,
    SafetyResult,
    ScriptureCitation,
)
from app.services.bible_service import get_bible_service
from app.services.llm_service import ConfigurationError, get_llm_service
from app.services.memory_service import get_memory_service
from app.services.prompt_service import build_system_prompt
from app.services.rag_service import get_rag_service
from app.services.safety_service import get_safety_service


class ChatService:
    def __init__(self) -> None:
        self.bible = get_bible_service()
        self.rag = get_rag_service()
        self.safety = get_safety_service()
        self.llm = get_llm_service()
        self.memory = get_memory_service()

    def _format_grounded_verses(self, citations: list[ScriptureCitation]) -> str:
        if not citations:
            return ""
        lines = []
        for c in citations:
            lines.append(f"- {c.reference}: \"{c.text}\"")
        return "\n".join(lines)

    def _merge_citations(self, *groups: list[ScriptureCitation]) -> list[ScriptureCitation]:
        seen: set[str] = set()
        merged: list[ScriptureCitation] = []
        for group in groups:
            for citation in group:
                key = citation.reference.lower()
                if key not in seen:
                    seen.add(key)
                    merged.append(citation)
        return merged

    async def chat(self, request: ChatRequest) -> ChatResponse:
        warnings: list[str] = []
        input_safety = self.safety.moderate_input(request.message)
        if not input_safety.allowed:
            return ChatResponse(
                reply=self.safety.build_refusal_message(input_safety),
                citations=[],
                safety=input_safety,
                denomination=request.denomination,
                warnings=warnings,
                metadata={"blocked": True},
            )

        warnings.extend(self.safety.detect_fake_verse_claims(request.message))

        for ref in self.bible.extract_references(request.message):
            if not self.bible.lookup(ref):
                warnings.append(
                    f"The reference '{ref}' could not be verified and may not exist in the biblical canon."
                )

        if request.history:
            self.memory.sync_history(request.session_id, request.history)

        rag_citations = self.rag.retrieve(request.message, limit=5)
        explicit_refs = self.bible.extract_references(request.message)
        explicit_citations = [c for ref in explicit_refs if (c := self.bible.lookup(ref))]
        grounded_block = self._format_grounded_verses(
            self._merge_citations(rag_citations, explicit_citations)
        )

        system_prompt = build_system_prompt(request.denomination, grounded_block)
        history = self.memory.get_history(request.session_id)
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for msg in history:
            messages.append({"role": msg.role.value, "content": msg.content})
        messages.append({"role": "user", "content": request.message})

        try:
            reply = self.llm.chat(messages)
        except ConfigurationError as exc:
            return ChatResponse(
                reply=str(exc),
                citations=[],
                safety=SafetyResult(allowed=False, category="configuration", reason=str(exc)),
                denomination=request.denomination,
                warnings=warnings,
                metadata={"configuration_error": True},
            )
        except Exception as exc:
            error_name = type(exc).__name__
            if "RateLimit" in error_name or "quota" in str(exc).lower():
                message = (
                    "The OpenAI API quota has been exceeded. Please check your billing at "
                    "https://platform.openai.com/account/billing and try again."
                )
            elif "Authentication" in error_name or "401" in str(exc):
                message = "OpenAI API key is invalid. Please check OPENAI_API_KEY in backend/.env."
            else:
                message = f"The AI service returned an error ({error_name}). Please try again shortly."
            return ChatResponse(
                reply=message,
                citations=self._merge_citations(rag_citations, explicit_citations)[:3],
                safety=SafetyResult(allowed=False, category="llm_error", reason=message),
                denomination=request.denomination,
                warnings=warnings,
                metadata={"llm_error": error_name},
            )
        verified_citations, verify_warnings = self.bible.verify_citations_in_text(reply)
        warnings.extend(verify_warnings)

        unverified_refs = set(self.bible.extract_references(reply)) - {
            c.reference.lower() for c in verified_citations
        }
        if unverified_refs:
            reply += (
                "\n\n*Note: Some scripture references in this response could not be verified against "
                "our Bible corpus. Please double-check before sharing.*"
            )
            warnings.append("Response contained unverified scripture references.")

        self.memory.append(request.session_id, MessageRole.USER, request.message)
        self.memory.append(request.session_id, MessageRole.ASSISTANT, reply)

        image_url = None
        if request.generate_image:
            image_result = await self.generate_image(
                ImageRequest(
                    prompt=f"Christian-themed illustration inspired by: {request.message[:500]}",
                    session_id=request.session_id,
                    denomination=request.denomination,
                )
            )
            if image_result.image_url:
                image_url = image_result.image_url
            if not image_result.safety.allowed:
                warnings.append(image_result.safety.reason or "Image generation blocked.")

        return ChatResponse(
            reply=reply,
            citations=self._merge_citations(verified_citations, rag_citations[:3]),
            safety=SafetyResult(allowed=True),
            denomination=request.denomination,
            image_url=image_url,
            warnings=warnings,
            metadata={},
        )

    async def generate_image(self, request: ImageRequest) -> ImageResponse:
        warnings: list[str] = []
        safety = self.safety.moderate_image_prompt(request.prompt)
        if not safety.allowed:
            return ImageResponse(
                image_url=None,
                revised_prompt=None,
                safety=safety,
                warnings=[safety.reason or "Blocked"],
            )

        sanitized = self.safety.sanitize_image_prompt(
            request.prompt, request.denomination.value.replace("_", " ")
        )
        try:
            url, revised = self.llm.generate_image(sanitized)
        except ConfigurationError as exc:
            return ImageResponse(
                image_url=None,
                revised_prompt=None,
                safety=SafetyResult(allowed=False, category="configuration", reason=str(exc)),
                warnings=[str(exc)],
            )
        except Exception as exc:
            message = (
                "OpenAI image quota exceeded. Check billing at platform.openai.com/account/billing."
                if "RateLimit" in type(exc).__name__ or "quota" in str(exc).lower()
                else f"Image generation failed ({type(exc).__name__})."
            )
            return ImageResponse(
                image_url=None,
                revised_prompt=None,
                safety=SafetyResult(allowed=False, category="llm_error", reason=message),
                warnings=[message],
            )
        return ImageResponse(
            image_url=url,
            revised_prompt=revised,
            safety=SafetyResult(allowed=True),
            warnings=warnings,
        )


_chat_service: ChatService | None = None


def get_chat_service() -> ChatService:
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service
