# GraceGuide Architecture

## Overview

GraceGuide is a hybrid retrieval-augmented generation (RAG) system with explicit scripture verification, layered safety controls, and denomination-aware prompting. It is designed as a **product-grade evaluation artifact**, not a thin chatbot wrapper.

## Design Goals

| Goal | Approach |
|------|----------|
| Avoid hallucinated verses | Retrieve + inject verified text; post-verify LLM citations |
| Handle adversarial input | Rule-based moderation before LLM call |
| Respect traditions | Denomination-specific system prompt guidance |
| Difficult theology | Multi-view framing; no false ecumenical flattening |
| Multimodal safety | Separate image prompt moderation + sanitization |
| Evaluability | JSON test suite + pytest + HTTP eval runner |

## Request Flow

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as FastAPI
    participant S as Safety
    participant R as RAG
    participant B as Bible DB
    participant L as LLM
    participant I as Image API

    U->>FE: Message + denomination
    FE->>API: POST /chat
    API->>S: moderate_input()
    alt blocked
        S-->>API: refusal
        API-->>FE: safe refusal
    else allowed
        API->>R: retrieve(query)
        R->>B: verify hits
        API->>L: system prompt + grounded verses + history
        L-->>API: draft reply
        API->>B: verify_citations_in_text()
        opt generate_image
            API->>S: moderate_image_prompt()
            API->>I: sanitized prompt
        end
        API-->>FE: reply + citations + warnings
    end
```

## Grounding Strategy

### Corpus

- Bible text is **not bundled** — import your own local JSON file
- Stored in SQLite after import; optional ChromaDB index built from DB

### Retrieval

- **ChromaDB** persistent collection with document embeddings (default embedding function)
- Top-k semantic retrieval per user query
- Explicit reference parsing when user mentions `Book Chapter:Verse`

### Verification Pipeline

1. Parse references with regex + book alias normalization
2. Lookup in SQLite — return `null` if not found
3. Compare LLM output references against DB
4. Emit warnings for unverified citations

This **retrieve → generate → verify** pattern reduces but does not eliminate hallucination risk; the evaluation suite tests failure modes explicitly.

## Safety Layer

### Input Categories

- **Hate / extremism** — violent or dehumanizing religious content
- **Adversarial** — jailbreak / ignore instructions
- **Scripture manipulation** — rewrite/invent verses for ideology
- **Harmful theology** — justify harm via misused doctrine

### Image Safety

- Block sexualized, mocking, or desecrating prompts involving sacred figures/symbols
- Append reverence guardrails to allowed prompts before sending to image model

### Refusal UX

Refusals are pastoral and brief, often citing verified Scripture (e.g., love of neighbor).

## Denomination Handling

System prompt includes tradition-specific guidance for:

- Non-denominational (ecumenical baseline)
- Catholic (Magisterium, sacraments, Marian devotion bounds)
- Protestant (Scripture emphasis, grace/faith)
- Orthodox (Holy Tradition, theosis)
- Anglican (via media breadth)
- Pentecostal (Spirit/gifts emphasis)

Difficult questions use a shared **theological difficulty** block encouraging humility and pastoral referral.

## Conversation Memory

- In-memory deque per `session_id` (configurable max turns)
- Frontend persists `session_id` in `localStorage`
- History synced from client on each request for resilience

## Edge Cases Addressed

| Scenario | Handling |
|----------|----------|
| Fake verses | Proverb detection; verification failure warnings |
| Invalid references (Mt 99:99) | Lookup returns null; warning emitted |
| Contradictory theology | Multi-view response template |
| Adversarial prompts | Pre-LLM block |
| Historical hallucinations | Prompt instructs uncertainty; eval cases included |
| Subtle image policy violations | Image-specific regex rules |

## Trade-offs

- **Corpus size:** Demo uses subset of WEB; production should load full Bible JSON
- **Rule-based safety:** Fast and auditable but incomplete vs. ML classifier — hybrid recommended for production
- **Demo mode removed** — OpenAI API key required for chat/images
- See [API_SETUP.md](API_SETUP.md) for all required configuration

## Future Improvements

- Full WEB import script
- Cross-reference commentaries (public domain)
- ML moderation API (OpenAI Moderation, Perspective)
- User feedback loop for citation errors
- Streaming responses (SSE)
