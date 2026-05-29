from __future__ import annotations

from openai import OpenAI

from app.config import Settings, get_settings


class ConfigurationError(RuntimeError):
    """Raised when required API keys or data sources are missing."""


class LLMService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.client = (
            OpenAI(api_key=self.settings.openai_api_key, base_url=self.settings.openai_base_url)
            if self.settings.has_llm
            else None
        )

    def _require_client(self) -> OpenAI:
        if not self.client:
            raise ConfigurationError(
                "OPENAI_API_KEY is required. Add it to backend/.env — see docs/API_SETUP.md."
            )
        return self.client

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.4) -> str:
        client = self._require_client()
        response = client.chat.completions.create(
            model=self.settings.openai_model,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content or ""

    def generate_image(self, prompt: str) -> tuple[str | None, str | None]:
        client = self._require_client()
        response = client.images.generate(
            model=self.settings.openai_image_model,
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )
        data = response.data[0]
        return data.url, getattr(data, "revised_prompt", prompt)


_llm_service: LLMService | None = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
