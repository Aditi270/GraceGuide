import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("CONFIG_DIR", str(PROJECT_ROOT / "config"))
os.environ.setdefault("OPENAI_API_KEY", "test-key-for-unit-tests")


@pytest.fixture(autouse=True)
def test_env(tmp_path, monkeypatch):
    db_path = tmp_path / "test_bible.db"
    fixture_json = ROOT / "tests" / "fixtures" / "sample_verses.json"

    from app.services.bible_importer import import_verses_from_json

    import_verses_from_json(fixture_json, db_path)

    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    monkeypatch.setenv("BIBLE_JSON_PATH", str(fixture_json))
    monkeypatch.setenv("CONFIG_DIR", str(PROJECT_ROOT / "config"))

    import app.config
    import app.services.bible_service
    import app.services.chat_service
    import app.services.llm_service
    import app.services.rag_service
    import app.services.safety_service
    import app.utils.config_loader

    app.config.get_settings.cache_clear()
    app.utils.config_loader.get_book_aliases.cache_clear()
    app.utils.config_loader.get_denomination_guidance.cache_clear()
    app.utils.config_loader.get_prompt_templates.cache_clear()
    app.utils.config_loader.get_safety_rules.cache_clear()

    app.services.bible_service._bible_service = None
    app.services.rag_service._rag_service = None
    app.services.safety_service._safety_service = None
    app.services.chat_service._chat_service = None
    app.services.llm_service._llm_service = None

    yield

    app.services.bible_service._bible_service = None
    app.services.rag_service._rag_service = None
    app.services.safety_service._safety_service = None
    app.services.chat_service._chat_service = None
    app.services.llm_service._llm_service = None


@pytest.fixture
def mock_llm(monkeypatch):
    def fake_chat(messages, temperature=0.4):
        user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        if "john 3:16" in user.lower():
            return 'John 3:16 says: "For God so loved the world..."'
        return "Here is a biblically grounded response."

    def fake_image(prompt):
        return "https://example.com/generated.png", prompt

    class MockLLM:
        def chat(self, messages, temperature=0.4):
            return fake_chat(messages, temperature)

        def generate_image(self, prompt):
            return fake_image(prompt)

    monkeypatch.setattr("app.services.chat_service.get_llm_service", lambda: MockLLM())
    import app.services.chat_service as chat_module

    chat_module._chat_service = None
