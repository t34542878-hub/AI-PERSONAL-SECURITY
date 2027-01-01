# AI PERSONAL SECURITY — Project Architecture

**Tagline:** Your Personal AI. Your Digital World. Your Complete Control.  
**Version:** 1.0 — Master Build Edition  
**Date:** 2027-01-01

## 1. System Overview

AI Personal Security is a modular, privacy-first personal AI ecosystem built around a shared API backend and a responsive web frontend, with an architecture prepared for future mobile (React Native / Expo) and desktop (Tauri / Electron) clients.

```
[Web Frontend: Next.js + React + TypeScript + Tailwind CSS]
        │
        │ HTTPS / JSON (/api/v1) + SSE/WebSocket-ready
        ▼
[Backend API: Python FastAPI + SQLAlchemy 2.0]
        │
        ├── Auth & Session Service (PBKDF2-SHA256 + HMAC-SHA256 JWT-like tokens)
        ├── Personal AI Brain (Provider Adapter: Gemini / OpenAI / Anthropic)
        ├── Universal Security Scanner (URL / Email / Message / Payment / Subscription / QR)
        ├── AI Intent Shield (Plan → Risk Check → Approve → Execute → Verify → Audit)
        ├── Agent Orchestrator (12 Specialized Agents)
        ├── Personal Memory Service (User-isolated context CRUD)
        ├── File Intelligence Service (Validated private uploads + SHA-256 dedup)
        ├── Automation Center (Workflow CRUD + Pause/Resume + Execution log)
        ├── Connector Registry (OAuth 2.0 ready: Google, Microsoft, Dropbox, Notion, Slack, GitHub)
        └── System Integration Health Service
        │
        ▼
[Database: SQLAlchemy ORM — SQLite (local dev) / PostgreSQL (production)]
```

## 2. Directory Structure

```
AI-PERSONAL-SECURITY/
├── PROJECT_ARCHITECTURE.md
├── DEVELOPMENT_ROADMAP.md
├── API_INTEGRATION_STATUS.md
├── SECURITY_ARCHITECTURE.md
├── IMPLEMENTATION_STATUS.md
├── .env.example
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app & CORS & router registration
│   │   ├── config.py            # Environment-based configuration
│   │   ├── database.py          # SQLAlchemy engine & session dependency
│   │   ├── models.py            # Relational data models
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── security.py          # Hashing, tokens, auth dependencies, rate limiting
│   │   ├── ai_providers.py      # Modular AI Brain provider adapter
│   │   ├── scanner.py           # Heuristic & structural threat analyzer
│   │   ├── agents.py            # 12 specialized agents & orchestrator
│   │   └── routers/
│   │       ├── auth.py          # Register, login, logout, profile, sessions, recovery
│   │       ├── ai.py            # Chat, model selection, conversation history
│   │       ├── scanner.py       # Universal scanner & scan history
│   │       ├── intent_shield.py # Proposal, simulation, approval, audit log
│   │       ├── agents.py        # List agents, run orchestration, execution log
│   │       ├── memory.py        # Personal memory CRUD & search
│   │       ├── files.py         # Private file upload, download, dedup, delete
│   │       ├── automations.py   # Workflow CRUD & pause/resume
│   │       ├── connectors.py    # OAuth 2.0 integration marketplace registry
│   │       └── system.py        # Health & real integration status
│   ├── tests/
│   │   └── test_api.py          # Automated API & security tests
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── app/                 # Next.js App Router (/, /login, /register, /dashboard)
    │   ├── components/          # Neural Orbit, UI primitives, Dashboard modules
    │   └── lib/                 # API client, i18n (Tamil-first + English), theme
    └── package.json
```

## 3. Design System

Derived from the attached `ai_personal_security_design_system.md` ("Neural OS"):
- **Dark mode (flagship):** Background `#0D1322`, Lowest surface `#080E1D`, Electric Cyan `#00E5FF`, Neural Violet `#8B5CF6`, Structural Blue `#005AC2`.
- **Light mode:** Background `#FAF8FF`, Primary `#006875`, Secondary `#6B38D4`, crisp ice-tinted surfaces.
- **Risk colors (strictly for verified scanner/security states):** Low (green), Medium (yellow/amber), High (orange), Critical (red) — always paired with icon and text label.
- **Reduced motion:** All animations respect `prefers-reduced-motion`.
