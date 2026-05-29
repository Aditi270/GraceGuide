from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.config import get_settings


def load_json_config(filename: str) -> dict[str, Any]:
    path = get_settings().resolved_config_dir / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Missing config file: {path}. See docs/API_SETUP.md for setup instructions."
        )
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache
def get_book_aliases() -> dict[str, str]:
    data = load_json_config("book_aliases.json")
    return {k.lower(): v for k, v in data["aliases"].items()}


@lru_cache
def get_denomination_guidance() -> dict[str, str]:
    data = load_json_config("denominations.json")
    return data["guidance"]


@lru_cache
def get_prompt_templates() -> dict[str, str]:
    data = load_json_config("prompts.json")
    return data


@lru_cache
def get_safety_rules() -> dict[str, Any]:
    return load_json_config("safety_rules.json")
