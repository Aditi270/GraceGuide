from __future__ import annotations

from app.models.schemas import Denomination
from app.utils.config_loader import get_denomination_guidance, get_prompt_templates


def build_system_prompt(denomination: Denomination, grounded_verses: str) -> str:
    templates = get_prompt_templates()
    guidance = get_denomination_guidance()
    return templates["system_template"].format(
        denomination_label=denomination.value.replace("_", " ").title(),
        denomination_guidance=guidance[denomination.value],
        theological_difficulty_guidance=templates["theological_difficulty_guidance"],
        grounded_verses=grounded_verses or templates["no_verses_fallback"],
    )
