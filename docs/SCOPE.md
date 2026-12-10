# VeriPR — Project Scope (frozen 4 Dec 2026)

This file defines exactly what VeriPR will and will not do. It follows the submitted
proposal, the build guide and the system design doc. Anything not listed under
"In scope" is out of scope. A change to this file needs a written reason and the
whole team's agreement.

## 1. One-sentence goal

VeriPR reviews GitHub pull requests for security issues and testing gaps, shows only
findings whose evidence is proven to exist in the code, sends risky or uncertain
findings to a human, and is measured against a single-LLM baseline.

## 2. What kind of system it is

An agentic **workflow**: a fixed pipeline written in code, with two LLM steps
(Security Agent, Testing Agent) that run in parallel. Fixed code decides every step,
checks every finding and decides every route. The LLM never chooses tools, never
loops, and never acts on GitHub.

## 3. In scope

### Inputs we accept
- GitHub only. Public test repositories owned by the team.
- **Python repositories only** (`.py` files).
- PR events: `opened`, `synchronize`, `reopened`, `ready_for_review`. Drafts are skipped.
- At most **10 changed `.py` files** per PR, at most **500 changed lines** per file.
  Larger PRs are recorded as `skipped` with the reason.

### The 10 modules, limited to this
| # | Module | In scope | Limit |
|---|---|---|---|
| 1 | GitHub integration | Webhook, HMAC check, event filter, duplicate skip, fetch PR + files + file contents | Repo webhook + personal access token (no GitHub App) |
| 2 | Code retrieval | Clone, 40-line chunks (10 overlap), embed, store in pgvector, top-k search + matching test file rule | Whole-repo re-index on merge; top-k = 8; files over 2,000 lines skipped |
| 3 | Agents | Security Agent, Testing Agent, one baseline prompt | Exactly two agents |
| 4 | Orchestration | LangGraph: prepare → (security ‖ testing) → aggregate → verify → route | No agent loops, no tool calling |
| 5 | Aggregation + verification | De-duplicate; file, line and exact-evidence checks | Plain Python; ±2 line slack |
| 6 | Risk routing | Rule table: unsupported → filtered; high/critical, partial or confidence < 0.6 → human_review; else auto_surface | Rules only, no LLM |
| 7 | Human review | Queue + accept / reject / flag | One reviewer role, no accounts |
| 8 | Data + traceability | 4 tables: `webhook_deliveries`, `reviews`, `findings`, `code_chunks`; step log as JSON | One PostgreSQL with pgvector, hosted on Supabase (free plan), used only as a database |
| 9 | Dashboard | 3 pages: PR list, PR detail, review queue | No login, no charts beyond counts |
| 10 | Evaluation | Baseline vs VeriPR on a labelled set; precision, recall, unsupported rate, human workload, latency, cost; ablations if time | 30–40 planted-issue PRs + ~10 clean PRs; dev/test split |

### Engineering requirements (from the professor and the system design)
- Raw webhook payloads saved and inspectable.
- Unit tests for signature, webhook, verification, aggregation, routing, scoring.
- Tests and lint run locally: `pytest` and `ruff check`. No CI/CD pipeline (supervisor said it is not needed, 8 Dec 2026).
- Every review ends in a known status: `running`, `done`, `partial`, `skipped`, `failed`.
- LLM calls: timeout, 2 retries with backoff, tokens and cost logged per call.
- All PR text treated as untrusted data inside the prompts.
- Secrets only in `.env`. Every LLM and embeddings account has a spending limit.

## 4. Out of scope (goes to "Future Work" in the report)
- GitLab, Bitbucket, Azure DevOps; private or third-party repos.
- Languages other than Python.
- More agents (performance, style, documentation…).
- Posting comments or reviews back to GitHub. VeriPR only reads from GitHub.
- Tool-using or looping agents; LLM-as-judge; voting.
- Learning from reviewer decisions.
- User accounts, login, roles.
- Deployment to a cloud server. Backend and dashboard run locally (ngrok for webhooks);
  only the database is hosted (Supabase).
- Docker anywhere, and CI/CD pipelines (supervisor said they are not needed).
- Job queues (Celery, Redis), Kubernetes, microservices.
- Running the PR's own tests in a sandbox (unless the supervisor confirms he wants it).

## 5. Locked technology
Python 3.12 · FastAPI · Uvicorn · Pydantic / pydantic-settings · SQLAlchemy 2 · psycopg 3 ·
PostgreSQL + pgvector hosted on **Supabase** · httpx · OpenAI Python SDK (Structured Outputs + embeddings; chat calls may go to an OpenAI-compatible endpoint such as OpenRouter through `LLM_BASE_URL`) ·
LangGraph · pytest · respx · ruff · Node.js 24 LTS · Next.js + React + Tailwind (TypeScript) · ngrok.

Database rules:
- Supabase is used **only as a PostgreSQL database**, through the normal connection string
  (Session pooler, IPv4) and SQLAlchemy. No Supabase Auth, Storage, Edge Functions, REST API or
  `supabase` client library. Moving to any other PostgreSQL must need only a `.env` change.
- Tests never touch the main database. Locally they use a second, empty Supabase project
  (`TEST_DATABASE_URL`). No Docker is needed.
- Free-plan projects pause after a week of inactivity: open the project and run one review
  1–2 days before any demo or viva.

No other library or service is added without updating this file.

## 6. Definition of done for the whole project
1. Opening a PR on a test repo produces findings on the dashboard with no manual step.
2. Each finding shows evidence, severity, confidence, verification status and route.
3. A reviewer can accept, reject or flag queued findings, and the decision is stored.
4. `eval/score.py` prints the results table for baseline and VeriPR on the test split.
5. `pytest` and `ruff check` pass on the main branch.
6. Every team member can explain every module.
