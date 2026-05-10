# LLM-Based AI Agent for Automated Customer Support Service

## 1. Purpose

Coursework implementation (Assignment 3): an ecommerce customer-support interface backed by a small **agent-style** control loop—intent classification, tool invocation, response generation, SQLite logging, and escalation. Intent detection uses **keyword / rule-based** matching with confidence scores (no external LLM API).

## 2. Relation to Assignment 2

Assignment 2 addressed LLM-based agents for task automation. Assignment 3 instantiates that concept as a bounded **customer-support agent**: intent → action selection → internal tools → response → persistence → escalation where applicable.

## 3. Stack and Modules

| Layer | Technology |
|--------|------------|
| Client | HTML, CSS, JavaScript (`frontend/`) |
| API | FastAPI (`backend/main.py`) |
| Agent | `backend/agent.py` |
| Intent | `backend/intent_classifier.py` |
| Tools / domain logic | `backend/tools.py` |
| Persistence | SQLite via `backend/database.py` |
| Contracts | Pydantic `backend/schemas.py` |
| Tests | `pytest`, `tests/test_chatbot.py` |

FAQ text: `data/faq_dataset.json`. Runtime database: `data/support_chat.db` (created on first use).

## 4. Repository layout

```
PFAI/
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── intent_classifier.py
│   ├── tools.py
│   ├── database.py
│   ├── schemas.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── data/
│   ├── faq_dataset.json
│   └── support_chat.db    # generated at runtime
├── tests/
│   └── test_chatbot.py
├── pytest.ini
└── README.md
```

## 5. How to run

### 5.1 Prerequisites

- Python **3.10+** recommended  
- `pip` available on `PATH`  
- Port **8000** free on `127.0.0.1`

### 5.2 Install dependencies

From the **repository root** (`PFAI/`):

```powershell
cd backend
pip install -r requirements.txt
```

Use a virtual environment if required by the course policy:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 5.3 Start the API

Still inside `backend/`:

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Expected: process binds to `http://127.0.0.1:8000`. Interactive schema: `http://127.0.0.1:8000/docs`.

### 5.4 Start the client

With the API running, open the static client:

- Path: `frontend/index.html`  
- Method: open in a browser from the file system, or serve the `frontend/` directory with any static file server if preferred.

The client posts to `http://127.0.0.1:8000/ask`. CORS is configured for local use.

### 5.5 Smoke check

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/health -Method Get
```

Expected JSON includes `"status":"ok"`.

### 5.6 Automated tests

From **repository root** (not `backend/`), with the same interpreter that has dependencies installed:

```powershell
cd ..
pytest
```

`pytest.ini` sets `pythonpath` so imports resolve without manual `PYTHONPATH`.

## 6. HTTP API (summary)

Base URL: `http://127.0.0.1:8000`

| Method | Path | Role |
|--------|------|------|
| `GET` | `/health` | Liveness |
| `POST` | `/ask` | Body: `{"message":"<string>"}` → reply, intent, confidence, escalation, ticket id |
| `POST` | `/escalate` | Body: `{"message":"<string>","intent":"<optional>"}` → manual ticket |
| `GET` | `/logs` | JSON list of `chat_logs` rows |

Full request/response shapes: **OpenAPI** at `/docs` or `/redoc`. Example `POST /ask` success payload fields: `response`, `intent`, `confidence`, `escalated`, `ticket_id` (`null` unless escalated). Ticket identifiers are opaque strings prefixed with `TICKET-`.

## 7. Example queries (manual testing)

- `Where is my order 1001?`  
- `What is your refund policy?`  
- `How long does delivery take?`  
- `I want to return my product`  
- `Cancel my order 1002`  
- `My payment failed`  
- `I want to talk to a human`  
- `What is the weather today?` (exercises `unknown` / escalation path)

Sample order identifiers supported in tools: **1001–1004**.

## 8. SQLite

Path: `data/support_chat.db`. Schema is initialised by `database.init_db()`. Rows may be inspected with any SQLite client (e.g. DB Browser for SQLite).

## 9. Assignment artefacts

Report figures (UI, FAQ reply, order lookup, escalation, logs, `/docs` or equivalent) are produced locally from a running instance; they are not stored in this repository.
