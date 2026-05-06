# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

**Backend** (FastAPI, port 8000):
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend** (React/Vite, port 3000):
```bash
cd frontend
npm run dev
```

Both must run simultaneously. The Vite dev server proxies `/api/*` to `http://localhost:8000`, so the frontend always hits the backend via `/api/chat`.

**Environment**: Copy `.env.example` to `backend/.env` and populate `OPENAI_API_KEY` and `ANTHROPIC_API_KEY`.

## Build

```bash
# Frontend production build
cd frontend && npm run build   # outputs to frontend/dist/

# Backend production (no --reload)
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Architecture

This app implements a **3-stage dual-AI pipeline** where GPT-4o and Claude critique each other's work:

1. **GPT Draft** — GPT-4o generates an initial response to the user's message
2. **Claude Critique** — Claude-Sonnet fact-checks the draft, identifying errors and suggesting corrections
3. **GPT Merge** — GPT-4o produces a final answer incorporating valid critique

All three outputs are returned together and shown in the UI as collapsible stage blocks (final answer open by default).

### Backend (`backend/app/`)

- **`main.py`** — FastAPI app; single `POST /chat` endpoint calls the pipeline, plus `GET /health`
- **`core/config.py`** — Pydantic `Settings` loaded from `.env`; accessed via `get_settings()` dependency. Configures model names (`openai_model` defaults to `gpt-4o`, `anthropic_model` defaults to `claude-sonnet-4-6`)
- **`models/schemas.py`** — `ChatRequest` (message 1–4000 chars) and `ChatResponse` (all four fields: user message + three stage outputs)
- **`services/pipeline.py`** — The core logic. Three async functions called sequentially: `generate_gpt_draft` → `generate_claude_critique` → `generate_final_response`. Each function has its own system prompt defining its role

### Frontend (`frontend/src/`)

- **`App.jsx`** — Main component managing state (`messages`, `input`, `loading`, `error`). POSTs to `/api/chat`, auto-scrolls, handles Enter-to-submit (Shift+Enter for newline)
- **`components/ChatMessage.jsx`** — Renders a full exchange: user bubble + three `StageBlock` components color-coded by role (green = draft, orange = critique, blue = final). Stages are collapsible
