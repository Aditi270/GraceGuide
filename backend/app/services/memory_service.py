from __future__ import annotations

from collections import defaultdict, deque

from app.config import get_settings
from app.models.schemas import ChatMessage, MessageRole


class MemoryService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._sessions: dict[str, deque[ChatMessage]] = defaultdict(deque)

    def get_history(self, session_id: str) -> list[ChatMessage]:
        return list(self._sessions.get(session_id, []))

    def append(self, session_id: str, role: MessageRole, content: str) -> None:
        history = self._sessions[session_id]
        history.append(ChatMessage(role=role, content=content))
        while len(history) > self.settings.max_conversation_turns * 2:
            history.popleft()

    def sync_history(self, session_id: str, history: list[ChatMessage]) -> None:
        trimmed = history[-self.settings.max_conversation_turns * 2 :]
        self._sessions[session_id] = deque(trimmed)

    def clear(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)


_memory_service: MemoryService | None = None


def get_memory_service() -> MemoryService:
    global _memory_service
    if _memory_service is None:
        _memory_service = MemoryService()
    return _memory_service
