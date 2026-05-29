# Required APIs & Configuration

GraceGuide does **not** ship with hardcoded Bible text. You must provide:

1. **OpenAI API key** — chat + image generation  
2. **Local Bible JSON file** — scripture grounding & citation verification

---

## 1. OpenAI API (Required)

| Variable | Required | Example |
|----------|----------|---------|
| `OPENAI_API_KEY` | **Yes** | `sk-...` |
| `OPENAI_MODEL` | No | `gpt-4o-mini` |
| `OPENAI_IMAGE_MODEL` | No | `dall-e-3` |
| `OPENAI_BASE_URL` | No | `https://api.openai.com/v1` |

**Get a key:** [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_IMAGE_MODEL=dall-e-3
```

---

## 2. Local Bible JSON (Required)

All scripture grounding comes from a **local JSON file** you provide. It is imported into SQLite on first startup.

| Variable | Required | Example |
|----------|----------|---------|
| `BIBLE_JSON_PATH` | **Yes** | `data/bible/web.json` |
| `BIBLE_TRANSLATION` | No | `WEB` |
| `DATABASE_PATH` | No | `data/bible/bible.db` |

### JSON format

See `data/bible/verses.sample.json`:

```json
[
  {
    "book": "John",
    "chapter": 3,
    "verse": 16,
    "text": "For God so loved the world, that he gave his one and only Son...",
    "translation": "WEB"
  }
]
```

Each entry needs: `book`, `chapter`, `verse`, `text`. Optional: `translation`.

### Where to get a full Bible JSON

- [World English Bible (WEB)](https://ebible.org/web/) — public domain  
- [Bible SuperSearch JSON exports](https://www.biblesupersearch.com/)  
- Convert USFM/OSIS Bible files with open-source tools  

Place your file at `data/bible/web.json` and point `BIBLE_JSON_PATH` to it.

**Already included:** Full World English Bible (31,098 verses) at `data/bible/web.json`.

To rebuild from source:
```bash
cd backend
python scripts/build_bible_json.py
python scripts/import_bible.py
```

---

## 3. Optional — ChromaDB vector retrieval

Semantic RAG over your imported corpus. Falls back to keyword search if not installed.

```bash
pip install chromadb
```

| Variable | Default |
|----------|---------|
| `CHROMA_PATH` | `../data/chroma` |

---

## 4. Frontend

| Variable | Required | Example |
|----------|----------|---------|
| `NEXT_PUBLIC_API_URL` | No | `http://localhost:8000/api` |

Add to `frontend/.env.local`.

---

## 5. Editable config (not secrets)

| File | Purpose |
|------|---------|
| `config/book_aliases.json` | Book name aliases (e.g. `jn` → `John`) |
| `config/denominations.json` | Tradition-specific prompt guidance |
| `config/prompts.json` | System prompt template, refusals, image guardrails |
| `config/safety_rules.json` | Moderation regex rules |

| Variable | Default |
|----------|---------|
| `CONFIG_DIR` | `../config` |

---

## Minimal `backend/.env`

```env
OPENAI_API_KEY=sk-your-key-here
BIBLE_JSON_PATH=data/bible/web.json
BIBLE_TRANSLATION=WEB
DATABASE_PATH=data/bible/bible.db
CORS_ORIGINS=http://localhost:3000
```

---

## Startup validation

| Missing | Behavior |
|---------|----------|
| `OPENAI_API_KEY` | Chat/image requests return a configuration error |
| `BIBLE_JSON_PATH` or empty JSON | Verse lookups fail; citation warnings shown |
| ChromaDB | Keyword search used instead of vector RAG |

Check status: `GET /api/health` returns `llm_configured`, `local_bible_json`, and `verse_count`.

---

## Production recommendations

- Import a **full Bible translation** you have rights to use  
- Add [OpenAI Moderation API](https://platform.openai.com/docs/guides/moderation) as a second safety layer  
- Never commit real API keys — use `.env` locally and a secrets manager in production  
- Use HTTPS and restrict `CORS_ORIGINS`
