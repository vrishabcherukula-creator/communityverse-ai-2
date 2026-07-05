# CommunityVerse AI — Backend (Phase 4 + Phase 5)

FastAPI backend + Gemini reasoning layer for the Decision Intelligence Platform.

## Quick start

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then paste your Gemini key in GEMINI_API_KEY
uvicorn main:app --reload --port 8000
```

Open `http://localhost:8000/docs` for interactive Swagger docs — this is generated
automatically from `app/schemas.py`, so it's always in sync with the real contract.
Point the React frontend's API client at `http://localhost:8000/api`.

## Architecture

```
Frontend (React)
      │  fetch('/api/...')
      ▼
FastAPI routers (app/routers/*)       ← thin, no business logic
      │
      ▼
reasoning_engine.py                   ← orchestration: grounds prompts in
      │        │                        live data, shapes responses
      │        ▼
      │   gemini_service.py + prompts.py   ← all LLM calls + prompt templates
      ▼
simulation_engine.py                  ← deterministic "digital twin" math
      │
      ▼
data/mock_data.py                     ← swap for real ingestion later
      +
models_db.py (SQLAlchemy)             ← users, action plans, chat history
```

**Why this layering:** routers stay dumb (auth check → call service → return),
all Gemini calls funnel through one module so the prompt contract and error
handling are enforced everywhere, and the simulation math is separated from
the AI narration — the numbers are deterministic and auditable, the
sentences explaining them are generated. That split is what makes
"Explainable AI" a real, inspectable property instead of a slide bullet.

## API surface

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/login` | Email/password → JWT |
| GET | `/api/auth/me` | Current user from token |
| GET | `/api/zones` | All Digital Twin zones (map markers) |
| GET | `/api/zones/{id}` | Single zone detail |
| GET | `/api/alerts` | Smart Alerts feed |
| GET | `/api/dashboard/health-score` | Community Health Score + breakdown |
| POST | `/api/chat` | AI Assistant — natural language in, structured reasoning out |
| POST | `/api/simulate` | "What If" scenario engine |
| GET | `/api/plans` | List action plans |
| POST | `/api/plans/generate/{zone_id}` | AI-generate a new plan for a zone |
| POST | `/api/plans/{id}/decide` | Approve / reject / modify a plan |
| GET | `/api/reports/complaints` | Citizen complaints table |

## Gemini integration model

Every AI-facing endpoint follows the same three-step pattern (see
`reasoning_engine.py`):

1. **Ground** — pull the live snapshot from `data/mock_data.py`
   (`community_snapshot_text()`) and inject it into the prompt. The model
   never answers from its own world knowledge about "Riverside District" —
   it only knows what's in that snapshot.
2. **Constrain output** — every prompt in `prompts.py` demands a specific
   JSON shape (`response_mime_type: application/json`), including a
   `reasoning_chain` array and a `confidence` score. This is what powers the
   "Explainable AI Recommendations" and "why this recommendation?" UI.
3. **Separate computation from narration** — for the simulator, numbers come
   from `simulation_engine.py`'s deterministic formulas; Gemini only writes
   the plain-language summary (`narrate_simulation`). This means judges/users
   can't get a hallucinated number in a high-stakes projection.

### Confidence scoring

The prompts explicitly define what the confidence score should represent:
data completeness/recency and directness of support — not how fluent the
answer sounds. This is a prompt-level convention, not a separate model; if
false confidence becomes a problem in testing (Phase 10), the next step is a
lightweight rule-based override (e.g. cap confidence at 60 if any cited
zone's data is >24h old) sitting in `reasoning_engine.py`.

## Auth model

Simple JWT bearer auth (`app/core/security.py`) with three roles:
`viewer` (read-only), `operator` (can approve/generate plans),
`admin` (full access). Extend `require_role(...)` calls in routers as new
permission boundaries are needed. No registration endpoint yet — seed users
directly via a DB script or add `/api/auth/register` following the same
pattern as `login`.

## Database

SQLite for local/hackathon dev (`aiosqlite`, zero setup). Only `users`,
`action_plans`, and `chat_messages` are persisted — zones/alerts/complaints
stay in-memory mock data until real ingestion pipelines exist. Swapping
`DATABASE_URL` to a Postgres/Cloud SQL connection string is the only change
needed for production; for real schema evolution, add Alembic instead of
relying on `Base.metadata.create_all`.

## What's stubbed vs. real

| Piece | Status |
|---|---|
| FastAPI structure, routing, schemas | Real, runnable |
| JWT auth, password hashing | Real |
| SQLAlchemy models + async DB | Real |
| Gemini prompt design + service wrapper | Real, needs a `GEMINI_API_KEY` to call live |
| Simulation math | Real, deterministic, matches the frontend prototype |
| Zones / alerts / complaints data | Mocked (`data/mock_data.py`) — swap for real feeds |
| WebSocket/live push for alerts | Not built — currently polled; see note in `routers/alerts.py` |
| User registration | Not built — seed users manually for the demo |

## Next steps toward Phase 6–11

- Phase 6 (Digital Twin Engine): replace `mock_data.py` with real dataset
  loaders (start with one real open dataset, e.g. a city's 311/complaints
  API or NOAA rainfall feed, to make one zone "real" for the demo).
- Phase 9 (Analytics): add a `/api/reports/export` endpoint returning a PDF/
  CSV — reuse the `pdf` generation approach separately from this API.
- Phase 11 (Deployment): this app is stateless aside from SQLite — for Cloud
  Run, switch `DATABASE_URL` to Cloud SQL (Postgres) first, since Cloud Run
  containers don't persist local disk between instances.
