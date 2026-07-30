# Layer8 Operator

> An autonomous AI avatar with built-in governance, reasoning, and resilience.
>
> salti8.com — Built by Rob.

The Layer8 Operator is not a chatbot. It is a live demonstration of layered AI governance: **SALTI** reasons, **Arkham** reviews, **BEAVE** learns, and the **Layer8 Gateway** routes every request through policy before it reaches the user. To visitors, it appears as one coherent intelligence. Internally, every layer divides responsibility, audits every action, and escalates when appropriate.

---

## Architecture

```
User
  |
  v
┌─────────────────────────────────────────────────────────────────┐
│                    Layer8 Gateway (FastAPI)                      │
│   Identity resolution • Session management • Rate limiting       │
└─────────────────────────────────────────────────────────────────┘
  |
  v
┌─────────────────────────────────────────────────────────────────┐
│                      SALTI Intent Engine                         │
│   Classify intent • Retrieve context • Plan response             │
│   8 intent categories • Mode selection • Confidence scoring      │
└─────────────────────────────────────────────────────────────────┘
  |
  v
┌─────────────────────────────────────────────────────────────────┐
│                     Knowledge Retrieval                          │
│   Vector search • Metadata filtering • Source citation           │
│   Identity profile • Platform docs • Operational memory          │
└─────────────────────────────────────────────────────────────────┘
  |
  v
┌─────────────────────────────────────────────────────────────────┐
│                      Arkham Review                               │
│   Policy enforcement • Adversarial detection • Risk scoring      │
│   Check permissions • Requires human review?                     │
└─────────────────────────────────────────────────────────────────┘
  |
  v
┌─────────────────────────────────────────────────────────────────┐
│                      BEAVE Learning Cycle                        │
│   Record interaction • Update memory • Repair workflows          │
│   Emit audit event • Suggest next action                         │
└─────────────────────────────────────────────────────────────────┘
  |
  v
Response or Approved Action
```

---

## Components

| Component | Responsibility | Technology |
|-----------|---------------|------------|
| **Layer8 Gateway** | Request routing, auth, session resolution, rate limiting | FastAPI, python-jose, redis |
| **SALTI** | Intent classification, reasoning, context retrieval, planning | LangChain, OpenAI, structured output parsing |
| **Arkham** | Adversarial review, policy enforcement, risk scoring | Keyword detection, heuristics, weighted scoring |
| **BEAVE** | Operational memory, workflow repair, learning cycle | SQLAlchemy async, Postgres, state machines |
| **Knowledge Store** | Vector search with metadata filtering | ChromaDB (local), Pinecone (production) |
| **Audit Pipeline** | Immutable event logging | JSON stdout, Redis Stream |
| **Avatar** | Animated 3D human interface | React Three Fiber, Three.js, WebGL |
| **Console** | Live status indicators, chat, mode switching | WebSocket, Zustand, Tailwind CSS |

---

## Project Structure

```
layer8-operator/
├── apps/
│   ├── web/                        # Next.js 14 — Landing + Platform + Avatar
│   │   └── src/
│   │       ├── app/
│   │       │   ├── page.tsx        # Landing page (salti8.com)
│   │       │   ├── sign-up/        # Account creation
│   │       │   ├── sign-in/        # Account login
│   │       │   └── (platform)/     # Gated dashboard
│   │       │       ├── avatar/     # Operator console (3D avatar + chat)
│   │       │       ├── docs/       # Platform documentation viewer
│   │       │       └── admin/      # Settings, authority config
│   │       ├── components/
│   │       │   ├── avatar/
│   │       │   │   └── AvatarScene.tsx      # R3F 3D scene with particles
│   │       │   └── console/
│   │       │       ├── OperationalConsole.tsx  # SALTI/ARKHAM/BEAVE/L8 indicators
│   │       │       ├── ChatPanel.tsx           # Real-time chat with streaming
│   │       │       ├── ModeSelector.tsx        # 6 operating modes
│   │       │       └── ActionBar.tsx           # Diagram / Assessment / Meeting
│   │       └── lib/store.ts        # Zustand state management
│   │
│   └── api/                        # FastAPI — All backend services
│       └── src/
│           ├── main.py             # App entry, WebSocket, REST pipeline
│           ├── layer8/gateway.py   # Request context, auth, rate limiting
│           ├── salti/intent.py     # Intent classification (8 categories)
│           ├── arkham/policy.py    # Risk scoring, adversarial detection
│           ├── beave/memory.py     # Operational memory, learning cycle
│           ├── knowledge/          # Document ingestion, retrieval, filtering
│           ├── audit/logger.py     # Event emission to stdout + Redis
│           ├── tools/escalation.py # Human escalation with compact briefing
│           └── models/schemas.py   # Pydantic v2 schemas
│
├── docs/platform-docs/             # Seeded knowledge base
│   ├── architecture-overview.md
│   ├── salti-workflows.md
│   ├── arkham-threat-models.md
│   ├── beave-resilience.md
│   ├── pricing.md
│   ├── faq.md
│   ├── case-studies.md
│   └── competitor-comparisons.md
│
├── packages/shared-types/          # TypeScript interfaces (web + api)
├── infrastructure/                 # Docker compose (postgres, redis, chroma)
└── .github/workflows/              # CI pipeline (type-check, lint)
```

---

## Getting Started

### Prerequisites

- Node.js 20+
- pnpm 9+
- Python 3.11+
- Docker & Docker Compose

### 1. Clone and setup

```bash
git clone https://github.com/robs46859-eng/layer8-operator.git
cd layer8-operator
```

### 2. Infrastructure (Postgres, Redis, ChromaDB)

```bash
cd infrastructure
docker compose up -d
cd ..
```

Services:
- Postgres on `localhost:5432`
- Redis on `localhost:6379`
- ChromaDB on `localhost:8000`

### 3. Environment variables

```bash
cp .env.example .env
# Edit .env with your credentials:
#   OPENAI_API_KEY=sk-...
#   CLERK_SECRET_KEY=sk_test_...
#   CLERK_PUBLISHABLE_KEY=pk_test_...
#   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/layer8
#   REDIS_URL=redis://localhost:6379/0
```

### 4. Web app

```bash
cd apps/web
pnpm install
pnpm dev
```

Opens at `http://localhost:3000`

### 5. API server

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd src
uvicorn main:app --reload --port 8000
```

Opens at `http://localhost:8000`

Health check: `GET http://localhost:8000/health`

---

## Authority Levels

The Operator does not launch with unrestricted autonomy.

| Level | Name | Capabilities |
|-------|------|-------------|
| **0** | Presenter | Explains work, answers questions from approved sources |
| **1** | Concierge | Qualifies visitors, recommends use cases, gathers contact info |
| **2** | Assistant | Drafts emails, proposals, summaries for Rob's approval |
| **3** | Delegate | Schedules meetings, opens CRM records, creates tickets (limited) |
| **4** | Operator | Executes bounded ops without individual approval, full audit |

For the `salti8.com` release, Levels 0–2 are active with limited Level 3 scheduling.

---

## Operating Modes

One consistent identity. Policy, tools, and depth change.

| Mode | Trigger | Depth |
|------|---------|-------|
| **Founder** | Vision, mission, market positioning | High-level |
| **Architect** | Technical design, integration | Deep |
| **Sales Engineer** | Discovery, solution mapping | Interactive |
| **Demonstration** | "How do you work?" | Transparent |
| **Support** | Troubleshooting, documentation | Diagnostic |
| **Red-team** | "Test your security" | Controlled |

Mode is auto-selected by SALTI based on intent classification.

---

## API Reference

### REST Endpoints

```
GET  /health                → Health check
POST /chat                  → Full pipeline with sync response
GET  /chat/history/{id}     → Session message history
GET  /audit/events          → Paginated audit log
GET  /knowledge/search      → Vector search with metadata filters
```

### WebSocket Protocol

```
WS /ws/chat?user_id={id}&session_id={sid}&authority={level}&mode={mode}

Messages (client → server):
  { "messages": [{"role":"user","content":"..."}], "session_id":"...", "context":{} }

Messages (server → client):
  { "type": "status",  "stage": "classifying" | "retrieving" | "planning" | "reviewing" | "responding" }
  { "type": "intent",  "data": { "intent": "...", "confidence": 0.92, "mode": "architect" } }
  { "type": "risk",    "data": { "score": 0.87, "requires_human_review": false } }
  { "type": "chunk",   "content": "word" }
  { "type": "done",    "content": "Full response text" }
```

---

## Knowledge Management

Documents live in `docs/platform-docs/` and are ingested into the vector store with metadata:

```json
{
  "document_type": "architecture",
  "product": "Layer8",
  "confidentiality": "public",
  "version": "1.0",
  "approved_for_avatar": true
}
```

To re-ingest after edits:

```bash
cd apps/api/src
python -m knowledge.ingest --docs-dir ../../../docs/platform-docs
```

Unapproved documents or those with wrong metadata are automatically rejected from avatar responses.

---

## Confidence & Escalation

The Operator answers only when it has adequate evidence:

| Confidence | Action |
|------------|--------|
| **High** (>0.8) + approved source | Answer directly |
| **Moderate** (0.5–0.8) | Answer with limitations, cite material |
| **Low** (<0.5) | State that source material does not establish the answer |
| **Contractual / legal / financial / security-sensitive** | Escalate to Rob with compact briefing |

Escalation format:
```
Customer:     Acme Utilities
Request:      Production pilot proposal
Need:         Integrate sensor feeds with AI incident-response agent
Risk:         Customer requested an uptime commitment
Avatar action: Explained architecture but made no commitment
Next step:    Founder review and technical discovery call
```

---

## Related Repositories

| Repo | Purpose |
|------|---------|
| [robs46859/layer8](https://github.com/robs46859/layer8) | Core platform services and gateway implementation |
| [robs46859/Arkham](https://github.com/robs46859/Arkham) | Adversarial testing framework and policy engine |
| [robs46859/SugarDaddy](https://github.com/robs46859/SugarDaddy) | Avatar rendering pipeline and animation systems |

This repository (`layer8-operator`) is the deployment-ready integration that brings those components together as a customer-facing product.

---

## Deployment

The project is structured for these deployment targets:

- **Frontend** → [Vercel](https://vercel.com) (Next.js native)
- **API** → [Railway](https://railway.app) or [Render](https://render.com) (Dockerfile ready)
- **Database** → [Neon](https://neon.tech) or [Supabase](https://supabase.com) (Postgres)
- **Cache** → [Upstash Redis](https://upstash.com)
- **Vector DB** → [Pinecone](https://pinecone.io) (production) / Chroma (local)
- **Auth** → [Clerk](https://clerk.dev)
- **DNS** → Hostinger (`salti8.com`)

No deployment scripts are included yet. Add environment secrets to your CI/CD provider and deploy the `apps/web` and `apps/api` directories independently.

---

## Contributing

1. Create a feature branch: `git checkout -b feat/description`
2. Follow the existing structure — backend changes in `apps/api/src/`, frontend in `apps/web/src/`
3. The backend uses **async Python** with Pydantic v2 and type hints throughout
4. The frontend uses **React Server Components** where possible, client components for interactivity
5. Run `pnpm type-check` and `pnpm lint` before opening a PR
6. All PRs require review — this codebase governs itself like the avatar it hosts

---

## License

MIT

---

Built by Rob. Governed by Layer8.
