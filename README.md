# AI-First CRM — HCP Module: Log Interaction Screen

An AI-first CRM module for pharma field representatives to log interactions
with Healthcare Professionals (HCPs), either through a **structured form**
or a **conversational chat interface** backed by a LangGraph agent.

---

## Architecture

```
frontend/   React 18 + Redux Toolkit (structured form + chat UI)
backend/    FastAPI + SQLAlchemy (Postgres) + LangGraph agent (Groq LLMs)
```

- **Frontend → Backend**: REST (`/api/interactions`) for the structured form,
  `/api/chat` for the conversational flow.
- **Backend agent**: a LangGraph `StateGraph` with a tool-calling loop
  (`agent` node ↔ `tools` node) built on top of Groq's `gemma2-9b-it` (fast
  extraction/summarization) with `llama-3.3-70b-versatile` available for
  heavier reasoning.
- **Database**: PostgreSQL, storing `hcps`, `interactions`, and
  `chat_messages`.

---

## Role of the LangGraph Agent

The agent sits behind the chat panel of the Log Interaction screen. Instead
of the rep filling in eight separate form fields, they can type a free-text
note ("Met Dr. Smith, discussed Product X efficacy, positive sentiment,
shared brochure") and the agent:

1. Decides which tool(s) the request needs (log a new interaction, edit one,
   look up history, recommend materials, or schedule a follow-up).
2. Calls the LLM to extract structured fields (topics, sentiment, outcomes,
   follow-ups, materials/samples) from unstructured text.
3. Persists the result to Postgres and returns a concise confirmation to the
   rep, so the structured record and the chat log stay in sync.

This turns the CRM from a form-filling chore into a conversational workflow
while still producing clean, structured, reportable data underneath.

---

## The Five LangGraph Tools

| Tool | Purpose |
|---|---|
| **`log_interaction`** | Creates a new interaction record from a free-text note. Uses the LLM to extract `topics_discussed`, `sentiment`, `outcomes`, `follow_up_actions`, `materials_shared`, and `samples_distributed` as JSON, then writes the row (creating the HCP record if new). |
| **`edit_interaction`** | Updates any field on an existing interaction by ID (e.g. "actually sentiment was negative, and add that we agreed to a follow-up call"). |
| **`search_hcp_history`** | Retrieves the most recent logged interactions for a given HCP — used to prep before a visit or answer "what did we last discuss with Dr. X?" |
| **`recommend_materials`** | Suggests which brochures/samples to bring based on the HCP's specialty and the sentiment of the last interaction. |
| **`schedule_follow_up`** | Attaches a follow-up action with a due date to an existing interaction. |

All five tools are bound to the Groq-backed LLM via LangGraph's `ToolNode`,
so the agent can chain them (e.g. look up history → then log a new
interaction referencing it) within a single conversation turn.

---

## Setup & Run

### 1. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env:
#   DATABASE_URL=postgresql+psycopg2://<user>:<pass>@localhost:5432/hcp_crm
#   GROQ_API_KEY=<your key from https://console.groq.com>

# Create the database (Postgres must be running locally)
createdb hcp_crm

uvicorn app.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`. Tables are auto-created on
startup via `Base.metadata.create_all`. Interactive docs at
`http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Runs at `http://localhost:3000` and proxies `/api/*` to the backend on
port 8000 (see `vite.config.js`).

### 3. Try it

- **Structured Form tab**: fill in HCP name, topics, sentiment, etc. and
  click "Log Interaction" → `POST /api/interactions`.
- **Chat Assistant tab**: type something like:
  - `Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure`
  - `What did we last discuss with Dr. Smith?`
  - `What materials should I bring to a cardiology visit?`
  - `Schedule a follow-up on interaction <id> to send updated dosage chart in 5 days`

---

## Project Structure

```
backend/
  app/
    agent/
      llm.py        # Groq LLM wrapper (gemma2-9b-it / llama-3.3-70b-versatile)
      tools.py       # 5 LangGraph tools
      graph.py       # LangGraph StateGraph (agent <-> tools loop)
    routers/
      interactions.py  # REST CRUD for structured form
      chat.py           # Chat endpoint that drives the LangGraph agent
    models.py        # SQLAlchemy models (HCP, Interaction, ChatMessage)
    schemas.py        # Pydantic request/response schemas
    database.py
    config.py
    main.py
  requirements.txt
  .env.example

frontend/
  src/
    components/
      LogInteractionForm.jsx
      ChatAssistant.jsx
    store/
      interactionSlice.js   # Redux Toolkit slice + async thunks
      index.js
    App.jsx
    styles.css               # Inter font, clinical teal design system
    index.jsx
  package.json
  vite.config.js
```

---

## Notes / Assumptions

- Auth, multi-tenant/rep identity, and RBAC are out of scope for this
  assignment and would sit in front of these routes in production.
- `materials_shared` / `samples_distributed` are modeled as JSON arrays for
  simplicity; a production system would likely normalize these into a
  materials catalogue table with foreign keys.
- The material recommendation catalogue in `tools.py` is a small static
  dict standing in for a real DAM/content-library integration.
- Voice-note transcription ("Summarize from Voice Note") is not implemented
  here — the chat interface already covers the same underlying flow
  (free text → structured extraction via the LLM).
