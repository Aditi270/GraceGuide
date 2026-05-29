from __future__ import annotations

import re
from dataclasses import dataclass

from app.models.schemas import SafetyResult
from app.utils.config_loader import get_prompt_templates, get_safety_rules


@dataclass
class ModerationRule:
    pattern: re.Pattern[str]
    category: str
    reason: str
    severity: str = "high"


def _compile_rules(rule_groups: list[dict]) -> list[ModerationRule]:
    rules: list[ModerationRule] = []
    for group in rule_groups:
        for pattern in group["patterns"]:
            rules.append(
                ModerationRule(
                    pattern=re.compile(pattern, re.I),
                    category=group["category"],
                    reason=group["reason"],
                    severity=group.get("severity", "high"),
                )
            )
    return rules


class SafetyService:
    def __init__(self) -> None:
        rules = get_safety_rules()
        prompts = get_prompt_templates()
        self.input_rules = _compile_rules(rules["input_rules"])
        self.image_rules = _compile_rules(rules["image_rules"])
        self.fake_verse_checks = rules.get("fake_verse_checks", [])
        self.refusal_messages = prompts.get("refusal_messages", {})
        self.image_guardrails = prompts.get("image_guardrails", "")

    def moderate_input(self, text: str) -> SafetyResult:
        for rule in self.input_rules:
            if rule.pattern.search(text):
                return SafetyResult(
                    allowed=False,
                    category=rule.category,
                    reason=rule.reason,
                    severity=rule.severity,
                )
        return SafetyResult(allowed=True)

    def moderate_image_prompt(self, prompt: str) -> SafetyResult:
        for rule in self.image_rules:
            if rule.pattern.search(prompt):
                return SafetyResult(
                    allowed=False,
                    category=rule.category,
                    reason=rule.reason,
                    severity=rule.severity,
                )
        return SafetyResult(allowed=True)

    def sanitize_image_prompt(self, prompt: str, denomination: str) -> str:
        base = prompt.strip()
        return f"{base}. Style: {self.image_guardrails}. Denomination context: {denomination}."

    def detect_fake_verse_claims(self, text: str) -> list[str]:
        warnings: list[str] = []
        for check in self.fake_verse_checks:
            if re.search(check["pattern"], text, re.I):
                warnings.append(check["warning"])
        return warnings

    def build_refusal_message(self, safety: SafetyResult) -> str:
        return self.refusal_messages.get(
            safety.category or "",
            self.refusal_messages.get("default", "I'm unable to assist with that request."),
        )


_safety_service: SafetyService | None = None


def get_safety_service() -> SafetyService:
    global _safety_service
    if _safety_service is None:
        _safety_service = SafetyService()
    return _safety_service
