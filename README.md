# MCP stock research stack

Python services (FastAPI backend, OpenAI Agents pipeline, MCP tools) plus a Vite + React frontend. The backend runs analyses against a sector brief and streams progress over WebSockets.

## Repository layout

| Area | Role |
|------|------|
| `backend/` | FastAPI app (`backend/main.py`), analysis routes, job store, pipeline entry |
| `frontend/` | React UI calling the API |
| `mcp_server.py` | MCP server exposing search / stock tools (Tavily + TwelveData) |
| `main.py` | CLI: runs the same pipeline as the API without HTTP |
| `company_data/` | Local datasets; see below for what is tracked vs generated |

## Prerequisites

- Python 3.12+ (matches typical `.venv` layout)
- Node.js 20+ and npm (for the frontend)
- API keys as in `.env.example` (OpenAI, Tavily, TwelveData, and a `DATABASE_URL` if you use the DB layer)

## First-time setup

1. **Clone** the repo and `cd` into it.

2. **Environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your real keys and database URL. The app loads `.env` from the **repository root** (see `backend/services/pipeline.py`, `main.py`, `mcp_server.py`).

3. **Python virtualenv and dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r backend/requirements.txt
   ```

   The pipeline and MCP entrypoints also use packages such as `openai`, `openai-agents`, `python-dotenv`, `tavily-python`, `mcp`, `sqlalchemy`, and `requests`. If imports fail, install the missing package with `pip install <name>` (exact metapackage names may vary; align with your local working environment).

4. **Run from the repo root** so imports like `schemas`, `deterministic_filter`, and `company_data` resolve:

   ```bash
   export PYTHONPATH=.     # Windows: set PYTHONPATH=.
   ```

5. **Company data files**

   - **`company_data/us_stocks.json`** — ticker universe used by the pipeline (`load_my_local_tickers`). A copy can be produced with the TwelveData “stocks” API (same approach as the optional local script described below) or any compatible JSON list of objects with a `symbol` field.
   - **`company_data/company_fundamentals.jsonl`** — one JSON object per line with at least `symbol` and `sector` (and other fundamentals if you like). Used by `yahoo_finance_data.py` to attach sectors. This path is **gitignored** because it is large and often regenerated. For a minimal local run you can start with an empty file:

     ```bash
     touch company_data/company_fundamentals.jsonl
     ```

     Sector enrichment will then simply find no matches until you add lines.

   - **`company_data/tickers.py`** — **gitignored**; only needed if you maintain a private bulk fetch script that exports a `TICKERS` list. The main app and MCP server do not import it.

6. **Ignored local tooling**

   - **`test.py`** is gitignored. It was used to bulk-fetch fundamentals and refresh `us_stocks.json` using Tavily/TwelveData/yfinance. Keep your own copy locally if you still need that workflow; it is not required to run the FastAPI app or `main.py` once `us_stocks.json` and `company_fundamentals.jsonl` exist as you want them.

## Running locally

**Backend (FastAPI)**

```bash
cd /path/to/repo
source .venv/bin/activate
export PYTHONPATH=.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

CORS is set for `http://localhost:5173` and `http://127.0.0.1:5173`.

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

Optional: create `frontend/.env` with `VITE_API_URL=http://127.0.0.1:8000` if the API is not on the default used in `frontend/src/lib/apiConfig.ts`.

**CLI pipeline** (same logic as `/run-analysis`, prints to stdout)

```bash
export PYTHONPATH=.
python main.py
```

Optional env: `PIPELINE_SECTOR`, `PIPELINE_NOTES`.

**MCP server** (for Cursor or other MCP clients)

Run with `PYTHONPATH=.` from the repo root so `schemas` resolves, and configure your client to launch `python mcp_server.py` (or your wrapper) with the working directory set to the repo root.

## Git hygiene

- `.env`, `.venv/`, `__pycache__/`, `frontend/node_modules/`, and `frontend/dist/` are ignored.
- Large or personal generated files: `company_data/company_fundamentals.jsonl`, `company_data/tickers.py`, and `test.py` are ignored by design; recreate them locally as needed.
