# SupportIQ — Intelligent Customer Support Triage Platform

> An end-to-end, production-ready AI engineering project that automatically classifies, prioritises, and drafts responses to customer support tickets using **Anthropic Claude**.

![CI](https://github.com/saisarantottempudi/supportiq/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![React](https://img.shields.io/badge/React-18-61dafb)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Problem Statement

Large companies receive thousands of support tickets daily. Agents spend ~40% of their time just reading, routing, and manually triaging tickets before doing any actual resolution work. SupportIQ solves this with AI-powered automation:

- **Auto-classification** — category, priority, and sentiment scored by Claude in < 2 seconds
- **Draft responses** — Claude generates a professional, empathetic reply for the agent to send or edit
- **Analytics** — real-time dashboard showing ticket trends, category breakdowns, resolution metrics
- **Async pipeline** — tickets are processed in the background via Celery; the API never blocks

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Browser                             │
│             React + TypeScript + Tailwind UI                │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP (REST)
┌────────────────────────▼────────────────────────────────────┐
│                    FastAPI Backend                           │
│  ┌──────────┐  ┌───────────┐  ┌──────────────────────────┐ │
│  │ Auth     │  │ Tickets   │  │ Analytics                │ │
│  │ (JWT)    │  │ CRUD API  │  │ Aggregation              │ │
│  └──────────┘  └─────┬─────┘  └──────────────────────────┘ │
└────────────────────────┼────────────────────────────────────┘
                         │ enqueue
┌────────────────────────▼────────────────────────────────────┐
│                  Celery Worker                               │
│  1. Classify ticket (Claude claude-haiku-4-5)               │
│  2. Generate draft response (Claude claude-haiku-4-5)       │
│  3. Write results back to PostgreSQL                        │
└────────┬──────────────────────────┬─────────────────────────┘
         │                          │
┌────────▼──────┐          ┌────────▼──────┐
│  PostgreSQL   │          │    Redis       │
│  (data store) │          │  (broker +     │
│               │          │   result store)│
└───────────────┘          └───────────────┘
         │
         └──── Anthropic Claude API (external)
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | FastAPI 0.115, Python 3.12 |
| ORM / DB | SQLAlchemy 2.0 async, PostgreSQL 16, Alembic |
| Task Queue | Celery 5.4, Redis 7 |
| AI / LLM | Anthropic Claude (claude-haiku-4-5) |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Rate Limiting | slowapi |
| Logging | structlog (JSON in prod, colored in dev) |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Charts | Recharts |
| State | Zustand |
| Routing | React Router v6 |
| CI/CD | GitHub Actions |
| Container | Docker + Docker Compose |

---

## Features

### Agent Dashboard
- KPI cards: total, open, resolved tickets, avg resolution time
- Recent open tickets table with AI-processed indicators

### Ticket Management
- Create tickets (via API or UI form)
- Filter by status, priority, category; full-text search
- Paginated list view
- Detail view with AI summary, confidence score, and draft response
- One-click resolve with resolution notes
- Re-trigger AI analysis on any ticket

### AI Processing (Async)
- **Category**: billing, technical, account, shipping, returns, general
- **Priority**: low / medium / high / critical
- **Sentiment**: positive / neutral / negative / frustrated
- **Summary**: 1-2 sentence digest
- **Draft response**: 150-250 word professional reply
- Confidence score (0.0–1.0) returned per classification
- Retry with exponential backoff on API failures (tenacity)

### Analytics Dashboard
- Ticket volume trend (area chart, configurable date range)
- Category breakdown (horizontal bar chart)
- Priority distribution (pie chart)
- Sentiment distribution (bar chart)
- Status distribution (pie chart)

---

## Project Structure

```
supportiq/
├── .github/
│   └── workflows/ci.yml        # GitHub Actions — lint, test, build
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py          # JWT auth dependency
│   │   │   └── routes/
│   │   │       ├── auth.py      # POST /auth/register, /auth/login
│   │   │       ├── tickets.py   # CRUD + resolve + reprocess
│   │   │       ├── analytics.py # GET /analytics/summary
│   │   │       └── health.py    # GET /health
│   │   ├── core/
│   │   │   ├── config.py        # Pydantic Settings
│   │   │   ├── database.py      # Async engine + session
│   │   │   ├── logging.py       # structlog config
│   │   │   └── security.py      # JWT + bcrypt
│   │   ├── models/
│   │   │   ├── ticket.py        # Ticket + TicketComment ORM models
│   │   │   └── user.py          # User ORM model
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── classifier.py    # Anthropic AI classifier + drafter
│   │   │   ├── ticket_service.py
│   │   │   └── analytics_service.py
│   │   ├── workers/
│   │   │   ├── celery_app.py    # Celery configuration
│   │   │   └── tasks.py         # process_ticket_ai task
│   │   └── scripts/seed.py      # Demo data seeder
│   ├── alembic/                 # DB migrations
│   ├── tests/                   # pytest test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── layout/          # Sidebar, AppLayout
│       │   ├── tickets/         # TicketRow, TicketBadges, CreateTicketModal
│       │   └── ui/              # Button, Card, Badge, Input, Select
│       ├── hooks/               # useAuth, useTickets
│       ├── lib/                 # axios client, utils
│       ├── pages/               # Login, Dashboard, Tickets, TicketDetail, Analytics
│       └── types/               # TypeScript interfaces
├── docker-compose.yml
├── Makefile
└── .env.example
```

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- An Anthropic API key ([get one here](https://console.anthropic.com))

### 1. Clone and configure

```bash
git clone https://github.com/saisarantottempudi/supportiq.git
cd supportiq
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY=sk-ant-...
```

### 2. Start all services

```bash
make up
# or: docker compose up -d --build
```

Services started:
| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

### 3. Seed demo data

```bash
make migrate   # run DB migrations
make seed      # create 2 users + 15 sample tickets
```

### 4. Login

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@supportiq.dev | Admin@1234 |
| Agent | agent@supportiq.dev | Agent@1234 |

---

## API Reference

All endpoints under `/api/v1/`. Interactive docs at `/docs`.

### Authentication

```
POST /api/v1/auth/register   — create user
POST /api/v1/auth/login      — returns JWT token
```

### Tickets

```
POST   /api/v1/tickets                        — create (triggers AI async)
GET    /api/v1/tickets?page=1&status=open     — list with filters
GET    /api/v1/tickets/{id}                   — get single ticket
PATCH  /api/v1/tickets/{id}                   — update status/priority/etc
POST   /api/v1/tickets/{id}/resolve           — mark resolved
POST   /api/v1/tickets/{id}/reprocess         — re-trigger AI
POST   /api/v1/tickets/{id}/comments          — add comment
```

### Analytics

```
GET /api/v1/analytics/summary?days=30   — full metrics summary
```

### Health

```
GET /health      — liveness
GET /health/db   — db connectivity check
```

---

## Development

### Run backend locally (without Docker)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env  # configure DATABASE_URL + ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

### Run Celery worker

```bash
celery -A app.workers.celery_app worker --loglevel=info
```

### Run frontend locally

```bash
cd frontend
npm install
npm run dev
```

### Run tests

```bash
make test
# or:
cd backend && pytest tests/ -v
```

### Linting

```bash
make lint     # ruff + mypy
make format   # ruff format
```

---

## AI Integration Details

The `AIClassifier` service in `backend/app/services/classifier.py` uses two prompts:

**Classification prompt** — returns structured JSON:
```json
{
  "category": "billing",
  "priority": "high",
  "sentiment": "frustrated",
  "summary": "Customer double-charged on order #45231.",
  "confidence": 0.94
}
```

**Response draft prompt** — returns plain-text, empathetic agent reply.

Both calls use `claude-haiku-4-5` (fast + cost-efficient). The full pipeline runs asynchronously via Celery so ticket creation is non-blocking (< 50ms API response). The worker processes the AI job in the background and writes results back to the database.

---

## Production Considerations

| Concern | Implementation |
|---------|---------------|
| Auth | JWT with configurable expiry, bcrypt passwords |
| Rate limiting | 200 req/min per IP (slowapi) |
| Database | Connection pooling (pool_size=10, max_overflow=20) |
| Logging | Structured JSON logs (structlog) |
| Retries | Exponential backoff on Anthropic API calls (tenacity) |
| Worker | `acks_late=True`, `prefetch_multiplier=1` for reliability |
| Migrations | Alembic with async support |
| CI/CD | GitHub Actions: lint → test → build on every push |
| Secrets | All via environment variables, never hardcoded |

---

## Roadmap

- [ ] Email notifications on ticket creation / resolution
- [ ] Ticket assignment workflow (round-robin or supervisor-assign)
- [ ] SLA breach alerting (overdue tickets)
- [ ] Customer portal (submit tickets without agent login)
- [ ] Webhook integration (Slack/Teams alert on critical tickets)
- [ ] Vector similarity search for related past tickets
- [ ] MLflow experiment tracking for prompt iteration

---

## License

MIT — see [LICENSE](LICENSE)
