# 💰 Personal Finance Tracker & Analytics — POC-02

> **AI Readiness Training Program** | Associate: Sai Sudhama | Tech Stack: Python + React

A full-stack personal finance tracking system that evolves phase by phase from a CRUD application into an AI-powered multi-agent financial advisor. Built using FastAPI, React, SQLite, LangChain, ChromaDB, and LangGraph.

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Phase Progress](#phase-progress)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [How to Run the Project](#how-to-run-the-project)
  - [Prerequisites](#prerequisites)
  - [Environment Setup](#environment-setup)
  - [Running Phase 1 — Full Stack App](#running-phase-1--full-stack-app)
  - [Running Phase 2 — RAG Chatbot](#running-phase-2--rag-chatbot)
- [Phase 1 — Completed Features](#phase-1--completed-features)
- [Test Results](#test-results)
- [API Reference](#api-reference)
- [Data Model](#data-model)
- [Scoring Summary](#scoring-summary)

---

## Project Overview

This POC tracks personal finances across multiple bank accounts, categories, and monthly budgets. It fires automatic alerts at 80% and 100% budget utilization, provides spending analytics, and lays the foundation for AI features across Phases 2–5.

| Phase | Name | Status | Score Weight |
|-------|------|--------|-------------|
| **Phase 1** | Full Stack CRUD Application | ✅ **COMPLETED** (20/20) | 15% |
| **Phase 2** | RAG Chatbot on User Manual | ✅ **COMPLETED** | 20% |
| **Phase 3** | Context Engineering & Tool Integration | 🔜 Upcoming | 20% |
| **Phase 4** | MCP Server & Chat Interface | 🔜 Upcoming | 25% |
| **Phase 5** | Multi-Agent LangGraph Report | 🔜 Upcoming | 20% |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.12, FastAPI, SQLAlchemy, Alembic |
| Database | SQLite (`app.db`) |
| Authentication | JWT via `python-jose`, bcrypt via `passlib` |
| Frontend | React 18, Vite, Axios, Recharts |
| AI / LLM | Google Gemini 2.0 Flash (via `langchain-google-genai`) |
| Vector Store | ChromaDB (`chroma_db/`) |
| AI Orchestration | LangChain, LangSmith |
| Logging | structlog (JSON structured logs) |
| Observability | OpenTelemetry SDK + Console Exporter |
| Testing | pytest, httpx, pytest-cov |

---

## Project Structure

```
Personal-Finance-Tracker-Analytics/
│
├── app/                            # FastAPI backend
│   ├── main.py                     # App entry point, CORS, OTel setup
│   ├── config.py                   # Pydantic settings (reads .env)
│   ├── database.py                 # SQLAlchemy engine + session
│   ├── logging_config.py           # structlog JSON configuration
│   ├── otel_setup.py               # OpenTelemetry tracer setup
│   ├── auth/
│   │   ├── dependencies.py         # JWT bearer dependency (get_current_user)
│   │   └── jwt_handler.py          # Hash, verify, create, decode JWT
│   ├── models/
│   │   ├── user.py                 # User model
│   │   ├── account.py              # Account model (savings/checking/credit)
│   │   ├── transaction.py          # Transaction model + enums
│   │   ├── budget.py               # Budget model (unique per category/month/year)
│   │   └── budget_alert.py         # BudgetAlert model (warning_80 / exceeded)
│   ├── routers/
│   │   ├── auth.py                 # POST /auth/register, POST /auth/login
│   │   ├── accounts.py             # CRUD for accounts + /accounts/{id}/summary
│   │   ├── transactions.py         # POST /transactions, GET /transactions/account/{id}
│   │   ├── budgets.py              # POST /budgets, GET /budgets
│   │   └── dashboard.py            # GET /dashboard/summary
│   ├── schemas/
│   │   ├── user.py                 # UserCreate, UserLogin, UserResponse, Token
│   │   ├── account.py              # AccountCreate, AccountResponse
│   │   ├── transaction.py          # TransactionCreate, TransactionResponse
│   │   └── budget.py               # BudgetCreate, BudgetResponse
│   └── services/
│       ├── balance_service.py      # apply_transaction_to_balance()
│       ├── budget_service.py       # get_spent_amount(), check_and_trigger_alerts()
│       └── analytics_service.py    # get_income_vs_expense(), get_spending_by_category()
│
├── rag/                            # Phase 2 — RAG pipeline
│   ├── user_manual.md              # Full app user manual (RAG corpus, 15 sections)
│   ├── ingest.py                   # Load → chunk → embed → store in ChromaDB
│   ├── rag_chain.py                # RetrievalQA chain + LangSmith tracing
│   ├── chatbot.py                  # Streamlit chat UI
│   └── utils.py                    # Gemini embedding model auto-detection
│
├── chroma_db/                      # ChromaDB persistent vector store (auto-created)
│
├── frontend/                       # React frontend
│   ├── src/
│   │   ├── App.jsx                 # Root: auth gate + sidebar nav
│   │   ├── main.jsx                # React DOM entry point
│   │   ├── styles/theme.css        # Design tokens (Fraunces + Inter + IBM Plex Mono)
│   │   ├── api/client.js           # Axios instance + JWT interceptor + API helpers
│   │   └── components/
│   │       ├── AuthGate.jsx        # Login / Register form
│   │       ├── Dashboard.jsx       # Main dashboard (loads all data)
│   │       ├── AccountList.jsx     # Account cards + add account form
│   │       ├── TransactionForm.jsx # Add transaction form (debit/credit toggle)
│   │       ├── TransactionLedger.jsx # Recent transaction list
│   │       ├── BudgetTracker.jsx   # Budget bars (green/orange/red) + set budget form
│   │       └── SpendingChart.jsx   # Recharts PieChart for spending by category
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── tests/
│   ├── phase1/
│   │   ├── conftest.py             # Test DB (test.db), fixtures: client, auth_headers, etc.
│   │   ├── test_unit.py            # 8 unit tests (JWT, budget alert logic)
│   │   ├── test_api.py             # 8 API integration tests (register, login, accounts, txns)
│   │   └── test_db.py              # 4 database tests (cascade, balance, constraints)
│   └── phase2/
│       └── test_rag.py             # 20 RAG tests (ingestion, retrieval, generation, obs.)
│
├── alembic/                        # DB migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 15b6afbd10fe_init.py    # Initial schema migration
│
├── results/
│   └── phase1-results.xml          # ✅ 20/20 tests passed
│
├── docs/
│   └── project_docs/               # Phase specs, test specs, scoring rubric
│
├── alembic.ini                     # Alembic config (points to sqlite:///./app.db)
├── pytest.ini                      # pytest config (pythonpath=., testpaths=tests)
├── requirements.txt                # All Python dependencies
├── COPILOT_USAGE_LOG.md
└── MY_SCORES.md                    # Score tracker
```

---

## How to Run the Project

### Prerequisites

Make sure the following are installed on your system before starting:

| Tool | Version | Check Command |
|------|---------|---------------|
| Python | 3.11 or higher | `python --version` |
| Node.js | 18 or higher | `node --version` |
| npm | 9 or higher | `npm --version` |
| Git | Any | `git --version` |

You also need:
- A **Google AI Studio** API key — get one free at [aistudio.google.com](https://aistudio.google.com) (for Phase 2+)
- A **LangSmith** API key — get one free at [smith.langchain.com](https://smith.langchain.com) (for Phase 2+)

---

### Environment Setup

**Step 1 — Clone the repository**

```bash
git clone <your-repo-url>
cd Personal-Finance-Tracker-Analytics
```

**Step 2 — Create and activate a Python virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear in your terminal prompt.

**Step 3 — Install all Python dependencies**

```bash
pip install -r requirements.txt
```

This installs FastAPI, SQLAlchemy, Alembic, LangChain, ChromaDB, structlog, pytest, and everything else needed for all phases.

**Step 4 — Create your `.env` file**

Create a file named `.env` in the project root (same level as `requirements.txt`). **Never commit this file to Git.**

```env
# ── Application ──────────────────────────────────────────────────
APP_NAME=poc-02-finance-tracker
APP_ENV=development
DEBUG=true

# ── Security ─────────────────────────────────────────────────────
# Must be at least 32 characters long — generate with:
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-secret-key-minimum-32-characters-long

# ── Database ─────────────────────────────────────────────────────
DATABASE_URL=sqlite:///./app.db

# ── Google AI Studio (Phase 2+) ──────────────────────────────────
GOOGLE_API_KEY=AIza...your_key_here

# ── LangSmith (Phase 2+) ─────────────────────────────────────────
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_...your_key_here
LANGCHAIN_PROJECT=AI-Readiness-POC-02-P2

# ── OpenTelemetry ────────────────────────────────────────────────
OTEL_SERVICE_NAME=poc-02-finance-api

# ── Associate Info ───────────────────────────────────────────────
ASSOCIATE_ID=sai-sudhama
POC_ID=POC-02
PHASE=1

# ── JWT ──────────────────────────────────────────────────────────
JWT_ALGORITHM=HS256
JWT_EXPIRY_MINUTES=60
```

**Step 5 — Run database migrations**

```bash
alembic upgrade head
```

This creates `app.db` with all 5 tables: `users`, `accounts`, `transactions`, `budgets`, `budget_alerts`.

To verify the database was created:

```bash
# Windows (with SQLite installed)
sqlite3 app.db ".tables"

# macOS / Linux
sqlite3 app.db ".tables"
# Expected output: accounts  budget_alerts  budgets  transactions  users
```

---

### Running Phase 1 — Full Stack App

#### Start the Backend API

Open a terminal and run:

```bash
uvicorn app.main:app --reload --port 8000
```

You should see output like:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

Verify the API is working by visiting:
- **Health check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) → should return `{"status": "ok"}`
- **Interactive API docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

#### Start the React Frontend

Open a **second terminal** (keep the backend running) and run:

```bash
cd frontend
npm install        # first time only — installs React, Vite, Recharts, Axios
npm run dev
```

You should see:

```
  VITE v8.x.x  ready in 300ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

#### First-time usage walkthrough

1. Click **"Create an account"** on the login screen
2. Fill in your name, email, optional phone, optional monthly income, and a password (min 8 chars)
3. Log in with your email and password
4. On the dashboard, click **"+ Add account"** to create your first bank account (e.g., "HDFC Savings", type: savings, balance: 50000)
5. Use **"Add a transaction"** to record income (credit) or expenses (debit)
6. Go to **"Budgets this month"** and click **"+ Set budget"** to set spending limits per category
7. The dashboard will update in real time with your spending breakdown, budget bars, and savings rate

---

### Running Phase 2 — RAG Chatbot

Phase 2 requires Phase 1's backend to be running. Make sure `GOOGLE_API_KEY` and `LANGCHAIN_API_KEY` are set in your `.env`.

#### Step 1 — Ingest the User Manual into ChromaDB

```bash
python -m rag.ingest
```

Expected output:

```
[ingest] Loaded 1 document(s)
[ingest] Created 85 chunks
[ingest] Deleted existing collection: finance_manual
[ingest] Stored 85 vectors in ChromaDB at ./chroma_db
[ingest] Done. 85 chunks stored.
```

This only needs to be run once (or again if you update the user manual).

#### Step 2 — Start the Streamlit Chatbot

```bash
streamlit run rag/chatbot.py
```

Open [http://localhost:8501](http://localhost:8501). You can now ask questions like:

- "How do I set a monthly budget?"
- "What happens when I exceed my food budget?"
- "How is the savings rate calculated?"
- "What account types are supported?"

---

### Running the Test Suite

#### Phase 1 Tests

```bash
# Run all 20 Phase 1 tests with verbose output
pytest tests/phase1/ -v

# Run only unit tests
pytest tests/phase1/ -v -k "unit"

# Run only API tests
pytest tests/phase1/ -v -k "api"

# Run only database tests
pytest tests/phase1/ -v -k "db"

# Generate JUnit XML report
pytest tests/phase1/ --junitxml=results/phase1-results.xml -v

# Run with coverage report
pytest tests/phase1/ --cov=app --cov-report=term-missing
```

#### Phase 2 Tests

```bash
# Requires ChromaDB to be populated (run ingest first)
python -m rag.ingest
pytest tests/phase2/ -v

# Skip LangSmith observability tests if API key not set
pytest tests/phase2/ -v -k "not OBS"
```

---

## Phase 1 — Completed Features

### ✅ Authentication System

- `POST /auth/register` — Creates a new user. Passwords are hashed with bcrypt. Returns `{id, email}`.
- `POST /auth/login` — Validates credentials, returns a JWT access token (expires in 60 min).
- All protected endpoints require `Authorization: Bearer <token>` header.
- Invalid/expired tokens return `401 Unauthorized`.

### ✅ Account Management

- `POST /accounts/` — Create a savings, checking, or credit account with an initial balance.
- `GET /accounts/` — List all accounts belonging to the authenticated user.
- `GET /accounts/{id}` — Get a single account.
- `DELETE /accounts/{id}` — Delete an account (cascades to delete all its transactions).
- `GET /accounts/{id}/summary` — Returns `total_credit`, `total_debit`, `balance`, `spending_by_category` (dict), and `monthly_trend` (last 6 months). Implemented in `app/routers/accounts.py`.

### ✅ Transaction Recording with Auto Balance Update

- `POST /transactions/` — Records a debit or credit transaction. Immediately calls `apply_transaction_to_balance()` which updates the linked account's balance in the same request.
  - Debit → balance decreases
  - Credit → balance increases
- `GET /transactions/account/{account_id}` — Lists all transactions for a given account, sorted by date.
- After every debit, `check_and_trigger_alerts()` is called automatically to check budget utilization.

### ✅ Budget Alert System

Budget alerts are managed entirely in `app/services/budget_service.py`:

- `get_spent_amount(db, user_id, category, month, year)` — Queries the sum of all debit transactions for a category within the given month/year across all user accounts.
- `check_and_trigger_alerts(db, budget, spent)` — Compares spent vs limit:
  - If utilization ≥ 80% and no `warning_80` alert exists yet → creates one
  - If utilization ≥ 100% and no `exceeded` alert exists yet → creates one
  - Duplicate alert prevention: checks `budget.alerts` before inserting
- Alerts are stored in the `budget_alerts` table and linked back to the budget via foreign key.

### ✅ Budget Management

- `POST /budgets/` — Creates a budget. Enforces one budget per user per category per month/year via a `UniqueConstraint`. Returns `409` if duplicate.
- `GET /budgets/` — Lists all budgets for the current month/year. Enriches each budget with live `spent` amount and `utilization_pct` by calling `get_spent_amount()`.

### ✅ Dashboard Analytics

- `GET /dashboard/summary?month=&year=` — Returns:
  - `income_vs_expense`: `{income, expense, net_cash_flow, savings_rate_pct}`
  - `spending_by_category`: List of `{category, total}` for debit transactions

Savings rate formula: `(income − expenses) / income × 100`. Returns `0.0` if income is zero.

### ✅ React Frontend

| Component | What It Does |
|-----------|-------------|
| `AuthGate.jsx` | Login and register forms with error handling |
| `Dashboard.jsx` | Loads accounts, budgets, transactions, and summary in parallel using `Promise.all`. Shows income/expense/savings summary cards at the top. |
| `AccountList.jsx` | Passbook-style account cards with an add account form |
| `TransactionForm.jsx` | Debit/credit toggle, category dropdown, merchant field, datetime picker |
| `TransactionLedger.jsx` | Chronological list of the 8 most recent transactions across all accounts |
| `BudgetTracker.jsx` | Progress bars per category — green (<80%), orange (80–99%), red (≥100%). Shows "80% reached" and "Budget exceeded" alert tags. |
| `SpendingChart.jsx` | Recharts `PieChart` with category-colour mapping, currency tooltip formatted in INR |

### ✅ Observability

- **structlog** configured to output JSON logs to stdout. Every router logs `operation`, `status`, `duration_ms`, and domain-specific fields.
- **OpenTelemetry** configured with a `ConsoleSpanExporter`. `FastAPIInstrumentor` auto-instruments all HTTP requests. Manual spans exist for `auth.validate`, `db.query` (balance updates), and `budget_alert_triggered`.
- Log fields `poc_id`, `phase`, and `associate_id` are bound globally via `logging_config.py`.

### ✅ Database Schema (via Alembic)

```
users            id, name, email (unique), phone, hashed_password, monthly_income, created_at
accounts         id, user_id (FK→users), account_name, account_type, balance, currency, created_at
transactions     id, account_id (FK→accounts), amount, type, category, description, merchant, transaction_date, created_at
budgets          id, user_id (FK→users), category, monthly_limit, month, year, created_at
                 UNIQUE(user_id, category, month, year)
budget_alerts    id, budget_id (FK→budgets), alert_type, triggered_at
```

Cascade delete: deleting a user removes their accounts; deleting an account removes its transactions; deleting a budget removes its alerts.

---

## Phase 2 — Completed Features

### ✅ RAG Ingestion Pipeline (`rag/ingest.py`)

- Loads `rag/user_manual.md` (15 sections, ~7,000 words) using `TextLoader`
- Chunks it with `RecursiveCharacterTextSplitter` (chunk_size=512, overlap=50, separators: `\n\n`, `\n`, `.`, space)
- Embeds chunks using `GoogleGenerativeAIEmbeddings` (auto-detects best available model via `rag/utils.py`)
- Stores vectors in a persistent ChromaDB collection named `finance_manual` at `./chroma_db/`
- Resets the collection on each run to prevent duplicate chunks
- All three stages are wrapped in OpenTelemetry spans: `rag.document_load`, `rag.chunk`, `rag.embed`

### ✅ RAG Query Chain (`rag/rag_chain.py`)

- Builds a `RetrievalQA` chain using LangChain's "stuff" chain type
- Retriever fetches top-4 chunks by semantic similarity
- Custom prompt template instructs Gemini to answer **only from context** and decline out-of-scope questions
- `ask_question()` is decorated with `@traceable` for LangSmith tracing
- Returns both the answer and the source document snippets
- Wrapped in OTel spans: `rag.retrieve` and `rag.generate`
- Logs `rag_query_completed` event with `poc_id`, `phase`, `answer_length`, `source_count`

### ✅ Streamlit Chatbot (`rag/chatbot.py`)

- Full chat interface with persistent session history
- Sidebar with 6 sample questions (clickable)
- Expandable "Sources" section under each assistant response
- Chain is cached in `st.session_state` so it's only built once per session

---

## Test Results

### Phase 1 — 20/20 Tests Passed ✅

```
tests/phase1/test_unit.py   (8 tests)
  ✓ test_hash_password_produces_different_hash_each_time
  ✓ test_verify_password_rejects_wrong_password
  ✓ test_create_and_decode_access_token_round_trip
  ✓ test_decode_access_token_rejects_garbage_token
  ✓ test_budget_alert_fires_warning_at_80_percent
  ✓ test_budget_alert_fires_exceeded_at_100_percent
  ✓ test_budget_alert_does_not_duplicate_existing_alert
  ✓ test_budget_alert_below_threshold_fires_nothing

tests/phase1/test_api.py    (8 tests)
  ✓ test_register_success
  ✓ test_register_duplicate_email_fails
  ✓ test_login_success
  ✓ test_login_wrong_password_fails
  ✓ test_create_account_requires_auth
  ✓ test_create_account_success
  ✓ test_get_nonexistent_account_returns_404
  ✓ test_create_transaction_updates_account_balance

tests/phase1/test_db.py     (4 tests)
  ✓ test_transaction_persists_with_correct_foreign_key
  ✓ test_budget_unique_constraint_per_category_month_year
  ✓ test_deleting_account_cascades_to_transactions
  ✓ test_account_balance_correct_after_multiple_transactions

Result: 20 passed in 7.326s
```

**Phase 1 Score: 20/20 → 100% → 15/15 weighted points** ✅ CLEARED

---

## API Reference

All protected routes require the header: `Authorization: Bearer <token>`

### Auth

| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| POST | `/auth/register` | `{name, email, phone?, monthly_income?, password}` | `201 {id, email}` |
| POST | `/auth/login` | `{email, password}` | `200 {access_token, token_type}` |

### Accounts

| Method | Endpoint | Body / Params | Response |
|--------|----------|---------------|----------|
| POST | `/accounts/` | `{account_name, account_type, balance, currency}` | `201 AccountResponse` |
| GET | `/accounts/` | — | `200 [AccountResponse]` |
| GET | `/accounts/{id}` | — | `200 AccountResponse` |
| DELETE | `/accounts/{id}` | — | `204` |
| GET | `/accounts/{id}/summary` | — | `200 {total_credit, total_debit, balance, spending_by_category, monthly_trend}` |

### Transactions

| Method | Endpoint | Body / Params | Response |
|--------|----------|---------------|----------|
| POST | `/transactions/` | `{account_id, amount, type, category, description?, merchant?, transaction_date}` | `201 TransactionResponse` |
| GET | `/transactions/account/{id}` | — | `200 [TransactionResponse]` |

### Budgets

| Method | Endpoint | Body / Params | Response |
|--------|----------|---------------|----------|
| POST | `/budgets/` | `{category, monthly_limit, month, year}` | `201 BudgetResponse` |
| GET | `/budgets/` | `?month=&year=` | `200 [BudgetResponse with spent & utilization_pct]` |

### Dashboard

| Method | Endpoint | Params | Response |
|--------|----------|--------|----------|
| GET | `/dashboard/summary` | `?month=&year=` | `200 {income_vs_expense, spending_by_category}` |

### Valid Values

- **account_type:** `savings` `checking` `credit`
- **transaction type:** `debit` `credit`
- **category:** `food` `transport` `utilities` `entertainment` `health` `salary` `other`

---

## Data Model

```
User ──< Account ──< Transaction
  │
  └──< Budget ──< BudgetAlert
```

- One user can have many accounts and many budgets
- One account can have many transactions
- One budget can have up to 2 alerts (warning_80 and exceeded)
- Transactions are linked to accounts, not directly to users
- Budget alerts are triggered automatically on every debit transaction POST

---

## Scoring Summary

| Phase | Tests Passed | Total | % Score | Weighted Points | Cleared? |
|-------|-------------|-------|---------|-----------------|----------|
| **Phase 1** | **20** | **20** | **100%** | **15 / 15** | ✅ Yes |
| Phase 2 | — | 20 | — | — / 20 | — |
| Phase 3 | — | 20 | — | — / 20 | — |
| Phase 4 | — | 25 | — | — / 25 | — |
| Phase 5 | — | 25 | — | — / 20 | — |
| **Total** | | **110** | | **— / 100** | |

> This table will be updated as each phase is completed.

---

## Common Troubleshooting

**Backend won't start — `SECRET_KEY` error**
Your `.env` is missing or the `SECRET_KEY` is too short. Generate one with:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**`alembic upgrade head` fails — table already exists**
The database was partially created. Delete `app.db` and re-run:
```bash
rm app.db
alembic upgrade head
```

**Frontend shows blank page or CORS error**
Make sure the backend is running on port 8000 before starting the frontend. The Vite dev server proxies API calls to `http://127.0.0.1:8000`.

**Phase 2 ingestion fails — `GOOGLE_API_KEY not set`**
Ensure your `.env` file has `GOOGLE_API_KEY=AIza...` and that you've called `load_dotenv()` before any LangChain imports.

**ChromaDB dimension mismatch error**
The collection was created with a different embedding model. Delete and re-ingest:
```bash
rm -rf chroma_db/
python -m rag.ingest
```

**Tests fail with `ModuleNotFoundError`**
Run pytest from the project root (where `pytest.ini` is). The ini file sets `pythonpath = .` which makes `app/`, `rag/`, and `tests/` importable:
```bash
# from project root
pytest tests/phase1/ -v
```

---

*README last updated: Phase 2 complete. Will be updated when Phase 3 begins.*