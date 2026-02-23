# Aperio

Aperio is a local-first, agentic job application copilot: it helps you draft tailored materials (resume/cover letter/answers) and then **navigates ATS forms** (Workday/Greenhouse/Lever/Generic, etc.) to fill fields with a human-in-the-loop workflow.

## What it does

- **Application pipeline**: Planner → parallel(Resume + CoverLetter + Answer) → Synthesis → Preview Gate → Navigator → Tracker
- **Split-panel workspace UI**: left panel for URL + activity feed + corrections/pause/resume; right panel streams a live screencast of the browser session via WebSocket
- **Confidence gating**:
  - ≥ 0.75: auto-fill (green)
  - < 0.75: review/override (yellow)
  - < 0.40: blocks submission (red)
- **Resume upload**: optional PDF/DOCX upload stored locally (never committed)
- **Background tracker**: periodically re-opens portals and diffs status changes

## Architecture (high level)

- **Backend**: FastAPI app that serves API routes + WebSocket + the built frontend SPA
- **Frontend**: Vite + React + Tailwind; dev server proxies `/api` and `/ws` to the backend
- **Navigator**: Playwright-driven browser automation; streams CDP screencast frames to the frontend

## Prerequisites

- Python **3.11+**
- Node **18+** (recommended) for the frontend
- Playwright browsers installed (see setup below)

## Setup

From the `aperio/` directory:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m playwright install
```

Frontend dependencies:

```bash
cd frontend
npm install
```

## Configuration

Aperio reads settings from environment variables with the `APERIO_` prefix (via `aperio/config.py`).

Create `aperio/.env` (do **not** commit it) with:

```bash
APERIO_OPENAI_API_KEY=sk-...
APERIO_BROWSERBASE_API_KEY=bb_live_...
APERIO_BROWSERBASE_PROJECT_ID=...
```

You can also set/update the OpenAI key and confidence thresholds at runtime from the **Settings** page (the API key is never returned back to the client).

## Run (dev)

Start backend:

```bash
cd aperio
aperio
```

Start frontend dev server (optional, for UI development):

```bash
cd aperio/frontend
npm run dev
```

Then open the app at `http://127.0.0.1:5173` (frontend dev) or `http://127.0.0.1:3001` (backend serving built assets).

## Build frontend (served by backend)

```bash
cd aperio/frontend
npm run build
```

This outputs to `aperio/aperio/static/` (see `frontend/vite.config.ts`), which the FastAPI server serves at runtime.

## Tests

```bash
cd aperio
pytest
```

## Security & data handling

- **Never commit secrets**: `.env` and `resumes/` are ignored via `aperio/.gitignore`.
- **Resume files** are stored locally under `aperio/resumes/` by default.
- Treat API keys as sensitive; rotate them if you suspect exposure.

