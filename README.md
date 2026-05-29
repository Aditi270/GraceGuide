# GraceGuide

A Christianity-focused AI assistant built to demonstrate **prompt engineering**, **scripture grounding**, **multimodal workflows**, **AI safety**, and **denomination-aware** theological guidance.

## Features

- **Chat interface** — Next.js web app with conversation memory
- **Scripture-aware responses** — RAG + SQLite corpus with post-generation citation verification
- **Hallucination handling** — Unverified references flagged; fake proverb detection
- **Christian image generation** — Reverent art flow with prompt sanitization and policy checks
- **Safety layer** — Blocks hate, adversarial jailbreaks, scripture manipulation, and policy-violating images
- **Denomination awareness** — Catholic, Protestant, Orthodox, Anglican, Pentecostal, and non-denominational modes
- **Difficult theology** — Presents multiple Christian views without false unanimity
- **Evaluation dataset** — 24 edge-case, adversarial, and hallucination test cases

## Required setup

**No Bible text or LLM responses are hardcoded.** Before running, configure:

1. **OpenAI API key** — chat + image generation
2. **Local Bible JSON file** — scripture grounding & citations

See **[docs/API_SETUP.md](docs/API_SETUP.md)** for the full checklist.

## Architecture

GraceGuide is a full-stack Christianity-focused AI assistant built with a Next.js chat frontend and a FastAPI backend. When a user sends a message, the frontend calls the backend chat API with the message, selected denomination, optional image flag, and conversation history.

On the backend, requests first pass through a rule-based safety layer defined in `config/safety_rules.json`, which blocks harmful, adversarial, or scripture-manipulating prompts before any AI call is made. Allowed requests then go through a retrieval step: the system searches the local Bible corpus for relevant verses using optional ChromaDB semantic search, with keyword search as a fallback. Retrieved verses are injected into a denomination-aware system prompt built from files in `/config`, so the model answers with verified Scripture rather than relying on memory alone.

The Bible corpus itself comes from a local JSON file (`data/bible/web.json`) containing the full World English Bible, imported into SQLite for fast lookup and citation verification. After OpenAI generates a response, the backend extracts any scripture references from the output and verifies them against the local database. Unverified references trigger user-visible warnings, implementing a retrieve → generate → verify grounding strategy.

For multimodal requests, image prompts are separately moderated and sanitized before being sent to OpenAI’s image API. Conversation memory is maintained per session on the backend, with the frontend persisting the session ID locally. Secrets such as the OpenAI API key live only in `backend/.env`, while prompts, safety rules, denominations, and book aliases remain editable config files rather than hardcoded application logic.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full design decisions.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key
- Local Bible JSON file

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # fill in OPENAI_API_KEY + BIBLE_JSON_PATH
python scripts/import_bible.py   # if using local JSON
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
copy .env.local.example .env.local
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Configuration (not hardcoded)

| Location | Contents |
|----------|----------|
| `backend/.env` | API keys, Bible JSON path, model names |
| `config/book_aliases.json` | Book name aliases |
| `config/denominations.json` | Tradition-specific guidance |
| `config/prompts.json` | System prompt template, refusals |
| `config/safety_rules.json` | Moderation patterns |
| `data/bible/*.json` | Your Bible corpus (you provide) |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/chat` | Chat with grounding, safety, optional image |
| POST | `/api/image` | Christian-themed image generation |
| POST | `/api/verse/lookup` | Verify a scripture reference |
| DELETE | `/api/session/{id}` | Clear conversation memory |

## Evaluation

```bash
cd backend
pytest                              # unit tests (uses test fixtures)
python scripts/run_evaluation.py    # requires OPENAI_API_KEY + Bible JSON in .env
```

Test cases: [data/evaluation/test_cases.json](data/evaluation/test_cases.json)

## Project Structure

```
graceguide/
├── backend/           # FastAPI services
├── frontend/          # Next.js chat UI
├── config/            # Prompts, safety rules, denominations (editable)
├── data/
│   ├── bible/         # Your Bible JSON + SQLite DB
│   ├── chroma/        # Vector index (auto-created)
│   └── evaluation/    # Test cases
└── docs/
    ├── API_SETUP.md   # Required APIs & env vars
    └── ARCHITECTURE.md
```

## License

MIT — Provide your own licensed Bible translation or use public domain text (e.g. WEB).
