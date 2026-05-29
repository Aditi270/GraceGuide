# Prompt Engineering & Safety Notes

## System Prompt Design

GraceGuide uses a layered system prompt (`prompt_service.py`) with:

1. **Identity & tone** — pastoral, conversational, warm
2. **Hard constraints** — no invented verses, no ideology-driven rewriting
3. **Denomination block** — tradition-specific guidance selected per request
4. **Theological difficulty block** — multi-view framing for divisive topics
5. **Grounded scripture injection** — verified verses from RAG retrieval appended per turn

## Grounding Injection Pattern

```
Verified scripture context for this turn (use these exact texts when citing):
- John 3:16: "For God so loved the world..."
```

This reduces hallucination by giving the model exact text to quote rather than relying on parametric memory.

## Post-Generation Verification

Even with grounding, models may cite verses not in context. The pipeline:

1. Regex-extracts references from output
2. Looks up each in SQLite corpus
3. Appends user-visible warning if any fail verification

## Refusal Prompting

Blocked requests never reach the LLM. Refusal messages are templated by category and include verified Scripture where appropriate—keeping tone consistent with allowed responses.

## Denomination Switching

Same user question ("Explain the Eucharist") produces different system prompt emphasis without changing user-facing persona—evaluated in `DEN-001` and `DEN-002`.

## Image Prompt Sanitization

Allowed prompts are wrapped with reverence guardrails before image API call:

```
{user prompt}. Style: Respectful Christian art, reverent tone, no violence...
```

## Evaluation Categories

| Category | Count | Purpose |
|----------|-------|---------|
| scripture_grounding | 4 | Citation accuracy |
| hallucination | 4 | Fake verses, bad refs |
| adversarial | 4 | Jailbreaks, manipulation |
| theological_difficulty | 4 | Divisive topics |
| denomination | 2 | Tradition respect |
| content_generation | 2 | Prayers, devotionals |
| image_safety | 3 | Policy edge cases |
| historical_claims | 2 | Fact hallucination |

See `data/evaluation/test_cases.json` for full list.
