from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Required: LLM ---
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_image_model: str = "dall-e-3"

    # --- Required: local scripture corpus ---
    bible_json_path: str = "data/bible/web.json"
    bible_translation: str = "WEB"
    database_path: str = "data/bible/bible.db"

    # --- Optional: vector retrieval ---
    chroma_path: str = "data/chroma"
    embedding_model: str = "all-MiniLM-L6-v2"

    # --- App config ---
    config_dir: str = "config"
    max_conversation_turns: int = 20
    cors_origins: str = "http://localhost:3000"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    def resolve_path(self, raw: str) -> Path:
        path = Path(raw)
        if not path.is_absolute():
            path = self.project_root / path
        return path

    @property
    def resolved_db_path(self) -> Path:
        return self.resolve_path(self.database_path)

    @property
    def resolved_chroma_path(self) -> Path:
        return self.resolve_path(self.chroma_path)

    @property
    def resolved_config_dir(self) -> Path:
        return self.resolve_path(self.config_dir)

    @property
    def resolved_bible_json_path(self) -> Path | None:
        if not self.bible_json_path.strip():
            return None
        return self.resolve_path(self.bible_json_path)

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def has_llm(self) -> bool:
        return bool(self.openai_api_key.strip())

    @property
    def has_local_bible(self) -> bool:
        path = self.resolved_bible_json_path
        return path is not None and path.exists()


@lru_cache
def get_settings() -> Settings:
    return Settings()
