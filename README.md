# Layer8 Operator

Layer8 Operator is an AI-native operations platform that augments DevOps, SRE, and platform teams with an autonomous, auditable, and secure console. It blends real-time 3D visualization, stateful operational memory, and policy-driven automation to reduce mean-time-to-resolution and eliminate runbook toil.

---

## Architecture

```
+-----------------------------------------------------------+
|                        Clients                             |
|  +-----------+  +-----------+  +-----------+              |
|  |  Web UI   |  |  Slack    |  |  CLI      |              |
|  | (Next.js) |  | Bot       |  | (future)  |              |
|  +-----+-----+  +-----+-----+  +-----+-----+              |
|        |              |              |                     |
+--------|--------------|--------------|---------------------+
         |              |              |
         v              v              v
+-----------------------------------------------------------+
|                    API Gateway / WSS                       |
|              FastAPI + Socket.IO + Clerk                   |
+-----------------------------------------------------------+
|         Intent Engine          |      Policy Layer        |
|  (classification + routing)    |  (risk + authority ACL)  |
+--------------------------------+--------------------------+
|                   Core Services                            |
|  +----------+  +----------+  +----------+  +-----------+  |
|  | Chat     |  | Audit    |  | Memory   |  | Action    |  |
|  | Service  |  | Logger   |  | Service  |  | Executor  |  |
|  +----------+  +----------+  +----------+  +-----------+  |
+-----------------------------------------------------------+
|  +-----------+  +-----------+  +----------+               |
|  | Postgres  |  | Redis     |  | ChromaDB |               |
|  | (state)   |  | (cache)   |  | (vector) |               |
|  +-----------+  +-----------+  +----------+               |
+-----------------------------------------------------------+
```

---

## Getting Started

### Prerequisites

- Node.js 20+
- pnpm 9+
- Python 3.11+
- Docker & Docker Compose

### 1. Infrastructure

Spin up Postgres, Redis, and ChromaDB:

```bash
cd infrastructure
docker compose up -d
```

### 2. Environment

Copy the example environment file and customize:

```bash
cp .env.example .env
# Edit .env with real credentials
```

### 3. Install & Run

```bash
# Install monorepo dependencies
pnpm install

# Start all apps in dev mode
pnpm dev
```

The web app will be available at `http://localhost:3000` and the API at `http://localhost:3001`.

---

## Tech Stack

| Layer        | Technology                        |
|--------------|-----------------------------------|
| Web UI       | Next.js 14, React 18, Tailwind CSS, Three.js |
| API          | Python, FastAPI, Socket.IO        |
| Auth         | Clerk                             |
| AI/LLM       | OpenAI GPT-4o, LiteLLM Proxy      |
| Database     | PostgreSQL 15                     |
| Cache        | Redis 7                           |
| Vector Store | ChromaDB                          |
| Search       | Pinecone                          |
| Monorepo     | pnpm workspaces, Turborepo        |
| Infra        | Docker Compose                    |

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Commit your changes: `git commit -am 'feat: add new feature'`
4. Push to the branch: `git push origin feat/my-feature`
5. Open a Pull Request against `main`

Please run `pnpm run type-check` and `pnpm run lint` before submitting PRs.

---

## License

MIT License. See [LICENSE](LICENSE) for details.
