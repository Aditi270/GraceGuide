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

```
User → Next.js Chat UI → FastAPI
                          ├── Safety moderation (config/safety_rules.json)
                          ├── RAG retrieval (ChromaDB or keyword fallback)
                          ├── Bible verification (SQLite from local JSON)
                          ├── LLM generation (OpenAI)
                          └── Image generation (OpenAI DALL·E)
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for design decisions.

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
