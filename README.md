# Appointment Reminder Agent (Take-home)

This project is a beginner-friendly full-stack implementation for the SKORE Intelligence assignment.

## What it does

1. Loads upcoming appointments from a DB (SQLite).
2. Uses an LLM-based agent to decide reminder channel (`sms`, `email`, `phone_call`) based on:
   - patient age
   - visit history (including no-shows)
   - appointment type
3. Drafts reminder text.
4. Lets staff review/edit/approve.
5. "Dispatches" by marking as dispatched in DB (no real sending).

## Tech stack

- Backend: FastAPI + SQLAlchemy + SQLite
- Frontend: React + Vite
- LLM: OpenAI (`chat.completions` with function/tool calling)

## Project structure

```text
backend/
  app/
    agent.py         # LLM + tool-calling logic
    database.py      # DB connection/session
    main.py          # API endpoints
    models.py        # SQLAlchemy models
    schemas.py       # Request/response schemas
    seed.py          # Demo data
  requirements.txt
  .env.example
frontend/
  src/
    App.jsx
    api.js
    main.jsx
    styles.css
  package.json
README.md
```

## Prerequisites

- Python 3.11+ installed
- Node.js installed (you already have this)

## Step-by-step run guide (Windows / PowerShell)

### 1) Backend setup

```powershell
cd "d:\reminder agent\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Now open `backend/.env` and set your real OpenAI key:

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1-mini
```

Start backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend setup (new terminal)

```powershell
cd "d:\reminder agent\frontend"
npm install
npm run dev
```

Open:
- Frontend: <http://localhost:5173>
- Backend docs: <http://127.0.0.1:8000/docs>

## How to use the app

1. Click **Seed Demo Data**.
2. Select 1+ appointments.
3. Click **Generate Reminder Queue**.
4. Review channel/message.
5. Edit message if needed.
6. Click **Approve**.
7. Click **Dispatch (DB only)**.

## API summary

- `POST /seed` -> resets and inserts sample patients/visits/appointments
- `GET /appointments` -> list all appointments and reminder states
- `POST /generate-queue` -> LLM drafts channel+message
- `PUT /appointments/{id}/review` -> staff-approved channel+message
- `POST /appointments/{id}/dispatch` -> mark as dispatched

## Tool-calling behavior

In `backend/app/agent.py`, the model is forced to use a function tool:

- Tool name: `get_patient_history`
- Tool response: visit counts + no-show rate
- Agent then chooses best channel and writes draft message

If no API key is set, app still works via deterministic fallback rules (useful for local demo).

## What to include in submission note

Use this short template:

> Total time spent: X.X hours  
> Used coding agents: Cursor (for scaffold + boilerplate + debugging help).  
> Mistakes from agent I fixed manually: (example) adjusted data model field names, fixed API payload mismatch in review endpoint.

## If you run out of time (assignment instruction)

Add a "Next steps" section in this README. Suggested items:

- Add login/auth for staff users
- Add unit tests (backend service + API tests)
- Add frontend form validation and optimistic UI
- Add audit log for who approved/dispatched and when
- Add background job queue for real send integrations later
