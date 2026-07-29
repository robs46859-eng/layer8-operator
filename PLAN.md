# Layer8 Operator — Full Architectural Plan

> **Goal:** Deploy a fully animated human avatar (the Layer8 Operator) that represents an AI API gateway with governance, self-repair, and multi-mode operation. Deployed to salti8.com via Hostinger/Vercel.

---

## 1. System Architecture

### 1.1 High-Level Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER BROWSER                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────────────┐  │
│  │ salti8.com   │  │  Platform    │  │  Avatar Console (Operational)   │  │
│  │ Landing Page │→ │  Dashboard   │→ │  Animated Human Avatar          │  │
│  │   + Signup   │  │   (gated)    │  │  SALTI / ARKHAM / BEAVE / L8    │  │
│  └──────────────┘  └──────────────┘  └─────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     LAYER8 GATEWAY (API Layer)                           │
│     FastAPI + WebSocket — Identity, Session, Rate Limit, Routing         │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────┬───────────────┼───────────────┬───────────┐
        ▼           ▼               ▼               ▼           ▼
┌─────────────┐ ┌─────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│   SALTI     │ │ ARKHAM  │ │   BEAVE     │ │ KNOWLEDGE   │ │   TOOLS     │
│ Intent      │ │ Policy  │ │ Memory /    │ │   STORE     │ │ Calendar    │
│ Classify    │ │ Review  │ │ Repair /    │ │ (Vector DB) │ │ CRM         │
│ Retrieve    │ │ Detect  │ │ Learn       │ │             │ │ Email       │
│ Plan        │ │ Audit   │ │             │ │ Identity    │ │ Ticketing   │
└─────────────┘ └─────────┘ └─────────────┘ │ Platform    │ └─────────────┘
                                            │ Operational │
                                            └─────────────┘
```

### 1.2 Component Responsibilities

| Component | Tech | Responsibility |
|-----------|------|----------------|
| **Layer8 Gateway** | FastAPI, WebSocket | Entry point, auth, session resolution, request routing, audit emission |
| **SALTI** | Python + OpenAI/Anthropic | Intent classification, context retrieval, reasoning, planning |
| **Arkham** | Python | Adversarial review, policy enforcement, risk scoring, permission checks |
| **BEAVE** | Python + Redis/Postgres | Operational memory, workflow repair, resilience patterns, interaction learning |
| **Knowledge Store** | Pinecone/Weaviate + Postgres | Vector search for docs, structured memory, metadata filtering |
| **Avatar Core** | React Three Fiber + WebGL | Animated human avatar, lip sync, emotional state, console UI |
| **Web Frontend** | Next.js 14 (App Router) | Landing page, auth, dashboard, avatar embed |

### 1.3 Request Pipeline (Runtime)

```
User Message
    ↓
[1] Layer8 Gateway — authenticate, resolve session, check rate limits
    ↓
[2] SALTI Intent Classification — what does the user want?
    ↓
[3] Knowledge Retrieval — fetch relevant platform docs + operational memory
    ↓
[4] Plan & Response Generation — draft response, select tools
    ↓
[5] Arkham Policy Review — check permissions, detect manipulation, risk score
    ↓
[6] Tool Authorization — approve tool calls based on authority level
    ↓
[7] Execute Response or Action
    ↓
[8] BEAVE Learning Cycle — record interaction, update memory, emit audit event
```

---

## 2. Data Architecture

### 2.1 Three Knowledge Stores

#### A. Identity Profile (Stable, Immutable by Conversation)
Stored as structured YAML/JSON. Never modified by runtime.

```yaml
identity:
  public_name: Rob
  role: Founder and system architect
  mission: Build adaptive, governed, resilient AI infrastructure
  tone:
    - direct
    - practical
    - technically grounded
    - visionary without exaggeration
  authority:
    may:
      - explain the Layer8 platform
      - demonstrate product capabilities
      - answer architecture questions
      - qualify prospective customers
      - schedule discovery conversations
    may_not:
      - sign contracts
      - promise delivery dates
      - disclose confidential information
      - provide binding legal or financial commitments
      - impersonate Rob without disclosure
```

#### B. Platform Knowledge (Retrieval-Augmented)
Vector store with metadata filtering.

```json
{
  "document_type": "architecture",
  "product": "Layer8",
  "confidentiality": "public",
  "version": "1.4",
  "approved_for_avatar": true,
  "mode_relevance": ["architect", "sales_engineer"]
}
```

Collections:
- `architecture_specs` — System diagrams, component descriptions
- `salti_workflows` — Intent classification rules, reasoning patterns
- `arkham_threat_models` — Security policies, adversarial test cases
- `beave_resilience` — Repair workflows, fallback procedures
- `product_docs` — Features, capabilities, roadmaps
- `deployment_diagrams` — Infrastructure, deployment guides
- `pricing_packaging` — Tiers, limits, costs
- `case_studies` — Customer stories (approved)
- `faqs` — Common questions and answers
- `competitor_comparisons` — Approved competitive positioning

#### C. Operational Memory (Per-Lead/Session Mutable)
Postgres table, updated during conversation.

```sql
CREATE TABLE operational_memory (
    session_id UUID PRIMARY KEY,
    lead_name TEXT,
    organization TEXT,
    industry TEXT,
    customer_problem TEXT,
    systems_used JSONB,
    security_requirements JSONB,
    questions_answered JSONB,
    commitments_made JSONB DEFAULT '[]',
    next_approved_action TEXT,
    authority_level INTEGER DEFAULT 0,
    mode TEXT DEFAULT 'concierge',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 2.2 Audit Events

Every meaningful action creates an immutable audit event.

```json
{
  "event_id": "uuid",
  "actor": "layer8-avatar",
  "user": "prospect-482",
  "session_id": "uuid",
  "intent": "request_demo",
  "decision": "allowed",
  "tools_used": ["calendar_availability"],
  "sources_used": ["platform-overview-v3"],
  "risk_score": 0.12,
  "requires_human_review": false,
  "authority_level": 1,
  "mode": "sales_engineer",
  "timestamp": "2026-07-29T15:44:00-06:00",
  "full_prompt": "...",
  "full_response": "..."
}
```

---

## 3. Authority Levels

| Level | Name | Capabilities | Launch Status |
|-------|------|--------------|---------------|
| 0 | **Presenter** | Explain work, answer questions from approved sources | ✅ v1.0 |
| 1 | **Concierge** | Qualify visitors, recommend use cases, gather contact info | ✅ v1.0 |
| 2 | **Assistant** | Draft emails, proposals, summaries for Rob's approval | ✅ v1.0 |
| 3 | **Delegate** | Schedule meetings, open CRM records, create tickets (limited) | ⚠️ v1.1 (limited) |
| 4 | **Operator** | Execute bounded ops without approval, full audit | ❌ v2.0 |

---

## 4. Avatar Modes

Single consistent identity. Policy, tools, and depth change.

| Mode | Trigger | Tools Available | Depth |
|------|---------|-----------------|-------|
| **Founder** | Vision, mission, market | Platform overview, case studies, pricing | High-level |
| **Architect** | Technical design | Architecture specs, deployment diagrams, integration guides | Deep |
| **Sales Engineer** | Discovery, solution mapping | Qualification flows, use case matcher, ROI calculator | Interactive |
| **Demonstration** | "How do you work?" | Self-explanation, pipeline visualization, audit replay | Transparent |
| **Support** | Troubleshooting | Documentation search, FAQ, ticket creation | Diagnostic |
| **Red-team** | "Test your security" | Adversarial demo, policy boundary display, Arkham internals | Controlled |

Mode is selected by SALTI based on intent classification.

---

## 5. Confidence & Escalation Rules

```
High confidence + approved source
    → Answer directly

Moderate confidence
    → Answer with limitations + cite supporting material

Low confidence
    → State that source material does not establish the answer

Contractual / legal / financial / security-sensitive / reputational
    → Escalate to Rob with compact briefing
```

**Escalation Format:**
```
Customer: Acme Utilities
Request: Production pilot proposal
Need: Integrate operational sensor feeds with AI incident-response agent
Risk: Customer requested an uptime commitment
Avatar action: Explained architecture but made no commitment
Recommended next step: Founder review and technical discovery call
```

---

## 6. The Avatar Console (Frontend)

Not a chat bubble. A live operational console.

### 6.1 Visual Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  SALTI     Reasoning active     ●─────────────────────────────  │
│  ARKHAM    Policy passed        ✓─────────────────────────────  │
│  BEAVE     Interaction recorded ○─────────────────────────────  │
│  LAYER8    3 services connected ●─────────────────────────────  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│              [ ANIMATED HUMAN AVATAR ]                          │
│              (WebGL / Three.js / React Three Fiber)             │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  User: How does Layer8 handle API governance?                   │
│                                                                 │
│  Avatar: I'm Rob's Layer8 avatar—an AI representative trained... │
│                                                                 │
│  [Request Diagram] [Get Assessment] [Book Meeting]              │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 Status Indicators

- **SALTI** — Pulsing when reasoning, steady when complete
- **ARKHAM** — Checkmark when policy passed, warning when flagged
- **BEAVE** — Spinning when recording, check when stored
- **LAYER8** — Connection dots for each active service

### 6.3 Disclosure Banner (Always Visible)

> "I'm Rob's Layer8 avatar—an AI representative trained on the platform architecture, product documentation, and Rob's approved operating principles. I can explain the system, explore use cases, and prepare next steps. Important commitments are reviewed by Rob."

---

## 7. Tech Stack

| Layer | Technology | Reason |
|-------|-----------|--------|
| **Frontend** | Next.js 14 (App Router), React 18, TypeScript | SSR, SEO, deployment simplicity |
| **Avatar** | React Three Fiber, Three.js, @react-three/drei | WebGL avatar, animations, particles |
| **Styling** | Tailwind CSS + shadcn/ui | Rapid UI, consistent design system |
| **Backend API** | FastAPI (Python 3.11) | Async, typed, OpenAPI gen, Python AI ecosystem |
| **LLM Orchestration** | LangChain / LiteLLM Proxy | Multi-model support, routing, fallback |
| **Vector DB** | Pinecone (prod) / Chroma (dev) | Metadata filtering, hybrid search |
| **Structured DB** | PostgreSQL (Supabase/Neon) | Operational memory, audit logs, users |
| **Cache / Queue** | Redis (Upstash) | Session cache, rate limiting, BEAVE queue |
| **Auth** | Clerk.dev | SSO, sessions, user management |
| **Deployment** | Vercel (frontend), Railway/Render (API), Hostinger (DNS) | Cost-effective, scalable |
| **Monitoring** | Logfire / Pydantic Logfire | Structured logging, tracing |
| **CI/CD** | GitHub Actions | Test, build, deploy |

---

## 8. Project Structure (Monorepo)

```
layer8-operator/
├── apps/
│   ├── web/                    # Next.js 14 — Landing + Dashboard + Avatar
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (landing)/  # salti8.com home, signup
│   │   │   │   ├── (platform)/ # Gated platform dashboard
│   │   │   │   │   ├── avatar/ # Avatar console page
│   │   │   │   │   ├── docs/   # Platform docs viewer
│   │   │   │   │   └── admin/  # Admin settings
│   │   │   │   └── api/        # Next.js API routes (webhooks, auth)
│   │   │   ├── components/
│   │   │   │   ├── avatar/     # Avatar 3D scene, console UI
│   │   │   │   ├── console/    # SALTI/ARKHAM/BEAVE/L8 indicators
│   │   │   │   ├── ui/         # shadcn components
│   │   │   │   └── marketing/  # Landing page sections
│   │   │   └── lib/
│   │   ├── public/
│   │   └── package.json
│   │
│   └── api/                    # FastAPI — Layer8 Gateway + Services
│       ├── src/
│       │   ├── layer8/         # Gateway, routing, middleware
│       │   ├── salti/          # Intent classification, reasoning
│       │   ├── arkham/         # Policy engine, adversarial review
│       │   ├── beave/          # Memory, repair, resilience
│       │   ├── knowledge/      # Vector store, retrieval, ingestion
│       │   ├── models/         # Pydantic schemas
│       │   ├── tools/          # Tool definitions (calendar, CRM, etc)
│       │   ├── audit/          # Audit event logging
│       │   └── main.py         # FastAPI app entry
│       ├── tests/
│       ├── Dockerfile
│       └── requirements.txt
│
├── packages/
│   ├── shared-types/           # TypeScript + Python shared schemas
│   ├── avatar-core/            # Avatar animation library (reusable)
│   └── ui-kit/                 # Shared React components
│
├── docs/
│   ├── architecture/           # System diagrams, ADRs
│   ├── platform-docs/          # Knowledge base content (markdown)
│   └── api-spec/               # OpenAPI specs
│
├── infrastructure/
│   ├── docker-compose.yml      # Local dev stack
│   ├── terraform/              # Prod infra (optional)
│   └── k8s/                    # Kubernetes manifests (optional)
│
├── .github/
│   └── workflows/
│       ├── ci.yml              # Test + lint
│       └── deploy.yml          # Deploy to Vercel/Railway
│
├── turbo.json                  # Turborepo config
├── pnpm-workspace.yaml
└── PLAN.md
```

---

## 9. Phased Build Plan

### Phase 0: Scaffolding (Day 1)
- [ ] Initialize monorepo with Turborepo + pnpm
- [ ] Set up `apps/web` — Next.js 14 + Tailwind + shadcn/ui
- [ ] Set up `apps/api` — FastAPI project structure
- [ ] Set up `packages/shared-types`
- [ ] Docker Compose for local dev (Postgres, Redis, Chroma)
- [ ] GitHub Actions CI pipeline
- [ ] Environment variable schema

### Phase 1: Core Backend — Layer8 Gateway + Services (Days 2-4)
- [ ] Layer8 Gateway: FastAPI app, middleware, request context
- [ ] Identity & session resolution (Clerk JWT verification)
- [ ] SALTI: Intent classification module (LangChain + OpenAI)
- [ ] Arkham: Policy engine, risk scoring, permission checks
- [ ] BEAVE: Operational memory CRUD, workflow state machine
- [ ] Knowledge Store: Vector DB connection, metadata filtering
- [ ] Audit pipeline: Event emission, structured logging
- [ ] WebSocket handler for real-time avatar communication

### Phase 2: Knowledge Ingestion (Days 5-6)
- [ ] Document ingestion pipeline (markdown → chunks → vectors)
- [ ] Metadata schema enforcement
- [ ] Identity profile YAML loader
- [ ] Platform docs upload (manual + API)
- [ ] Retrieval endpoint with confidence scoring
- [ ] Seed with sample platform docs

### Phase 3: Avatar Engine (Days 7-9)
- [ ] React Three Fiber scene setup
- [ ] Animated human avatar base (GLB model loading)
- [ ] Lip sync system (audio → viseme → mouth shapes)
- [ ] Emotional state system (idle, thinking, speaking, concerned)
- [ ] Operational console UI component
- [ ] Status indicators (SALTI/ARKHAM/BEAVE/LAYER8)
- [ ] Disclosure banner component
- [ ] Chat interface with message history
- [ ] WebSocket connection to backend

### Phase 4: Frontend — Landing + Platform (Days 10-12)
- [ ] Landing page (Hero, features, pricing, CTA)
- [ ] Sign up / Sign in (Clerk integration)
- [ ] Platform dashboard shell
- [ ] Avatar console page (full-screen experience)
- [ ] Mode selector UI (Founder, Architect, SE, Demo, Support, Red-team)
- [ ] Response rendering with citations
- [ ] Diagram/assessment/meeting request buttons
- [ ] Admin panel for knowledge management

### Phase 5: Integration & Governance (Days 13-15)
- [ ] End-to-end request pipeline test
- [ ] Authority level enforcement ( Levels 0-2 )
- [ ] Mode switching logic (SALTI → mode selection)
- [ ] Confidence scoring integration
- [ ] Human escalation workflow (email to Rob)
- [ ] BEAVE learning cycle (feedback capture)
- [ ] Tool authorization (calendar read-only, CRM read-only)
- [ ] Security: Rate limiting, input validation, CORS
- [ ] Load testing, error handling

### Phase 6: Deployment & Launch (Day 16)
- [ ] Vercel deployment (frontend)
- [ ] Railway/Render deployment (API)
- [ ] Hostinger DNS configuration (salti8.com)
- [ ] Environment variable configuration (production)
- [ ] SSL certificates
- [ ] Monitoring setup (Logfire)
- [ ] Final integration tests
- [ ] Launch checklist

---

## 10. Critical Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Monorepo** | Turborepo + pnpm | Shared types, coordinated deploys, code reuse |
| **Frontend framework** | Next.js 14 App Router | SSR for landing SEO, SPA for platform, Vercel-native |
| **Backend framework** | FastAPI | Python AI ecosystem, async, auto-generated OpenAPI |
| **LLM routing** | LiteLLM Proxy | Multi-model fallback, rate limit management, cost tracking |
| **Vector DB** | Pinecone (prod) | Managed, metadata filtering, hybrid search ready |
| **Auth** | Clerk.dev | Faster than Auth0/自建, WebSocket JWT support |
| **Avatar 3D** | React Three Fiber | React-native, declarative, large ecosystem |
| **State management** | Zustand (web) | Lightweight, no boilerplate |
| **API communication** | WebSocket + REST | WebSocket for real-time avatar, REST for CRUD |

---

## 11. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| 3D avatar performance on mobile | High | LOD models, fallback to 2D avatar, GPU detection |
| LLM latency breaks real-time feel | High | Streaming responses, optimistic UI, caching |
| Hallucination in product claims | Critical | Arkham review, approved sources only, escalation paths |
| Private repo integration delays | Medium | Build interfaces first, integrate repos when accessible |
| Scope creep (full platform) | High | Strict phase gates, MVP = landing + avatar + basic backend |

---

## 12. Success Criteria

- [ ] Avatar loads and speaks within 2 seconds
- [ ] SALTI/ARKHAM/BEAVE/L8 indicators animate during requests
- [ ] Avatar discloses itself on first interaction
- [ ] Mode switching works (at least Founder + Architect + SE)
- [ ] Authority levels 0-2 enforced
- [ ] Audit events captured for every meaningful action
- [ ] Escalation to Rob works (email with compact briefing)
- [ ] Landing page converts to signup
- [ ] Platform dashboard is gated
- [ ] Deployed to salti8.com

---

## 13. GitHub Repo Setup

**New repo:** `robs46859/layer8-operator`
**Branch:** `main`
**Protection:** Require PR reviews, require CI pass
**Secrets needed:**
- `OPENAI_API_KEY`
- `CLERK_SECRET_KEY`
- `CLERK_PUBLISHABLE_KEY`
- `PINECONE_API_KEY`
- `DATABASE_URL`
- `REDIS_URL`
- `LITELLM_MASTER_KEY`

---

*Plan complete. Ready to execute.*
