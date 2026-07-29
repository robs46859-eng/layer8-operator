# Layer8 Platform — Architecture Specification
## Document ID: architecture-overview-v1.0
## Approved for avatar: true
## Confidentiality: public
## Version: 1.0
## Last updated: 2026-07-29

---

# Layer8 Architecture Overview

Layer8 is an AI API gateway with built-in governance, reasoning, and resilience.

## Core Components

### Layer8 Gateway
The entry point for all API traffic. Handles authentication, rate limiting, request routing, and session resolution. Built on FastAPI with async WebSocket support.

### SALTI (Situation Awareness & Language-based Task Intelligence)
Interprets user intent, retrieves relevant context, reasons about the best course of action, and generates plans. Uses LangChain + OpenAI/Anthropic models with structured output parsing.

### Arkham (Adversarial Review & Knowledge-based Harm Assessment Module)
Reviews all responses before they reach the user. Detects manipulation attempts, enforces policy boundaries, scores risk, and requires human review for sensitive topics. Named after the institution that studies what others fear to examine.

### BEAVE (Behavioral Evaluation & Adaptive Validation Engine)
Maintains operational memory across sessions, repairs broken workflows, adapts processes based on outcomes, and improves resilience over time. Records every meaningful interaction for learning.

## Request Pipeline

1. User sends message via Avatar interface
2. Layer8 Gateway resolves identity and session
3. SALTI classifies intent and retrieves knowledge
4. Response is planned and drafted
5. Arkham reviews for policy compliance and risk
6. Tool authorization checks authority level
7. Response or approved action is executed
8. BEAVE records interaction and updates learning cycle
9. Audit event is emitted

## Deployment Architecture

- Frontend: Next.js on Vercel
- API: FastAPI on Railway/Render
- Vector DB: Pinecone (prod) / Chroma (local)
- Structured DB: PostgreSQL
- Cache: Redis
- Auth: Clerk.dev

## Security Model

- Every request authenticated via Clerk JWT
- Rate limiting per user per endpoint
- Arkham policy review on every response
- Complete audit trail for all actions
- Authority levels restrict autonomous actions
- No confidential data in LLM prompts without approval
