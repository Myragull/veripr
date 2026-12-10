# VeriPR — Project Context

This file is the background for anyone, human or AI, working on this repository.
Read it before writing any code. It describes the idea and the rules, not the tasks.
The module-by-module plan lives in `docs/SCOPE.md`. Do not duplicate it here.

Last updated: 10 December 2026.

---

## 1. What this project is

VeriPR is a final-year BS Computer Science project (University, Pakistan, 7th of 8 semesters).
It is a **repository-aware, multi-agent code review system for GitHub pull requests**.

Team: Maira Gull (backend and pipeline), Asma Rabnawaz, Nabiha Meer (evaluation data).
The proposal is already submitted and approved. The scope is frozen.

## 2. The problem it addresses

AI code review tools produce too many comments. Developers stop reading them. The usual
failure is not that the model is unintelligent; it is that the model reports things that are
not in the code, reports them at the wrong place, or reports things that do not matter, and a
human has no cheap way to tell which is which.

## 3. The idea, in one sentence

**Do not produce more AI comments. Produce fewer comments that are backed by evidence, and send
the risky or uncertain ones to a human.**

Concretely: every finding an AI reviewer produces must quote the exact code it is complaining
about. Plain Python then checks that this quoted code really exists in that file, at those line
numbers. A finding whose evidence cannot be found is never shown. A finding that is serious, or
only partly verified, or low confidence, goes to a human review queue instead of being shown as
fact.

## 4. The claim being tested

The claim is not "my system is smarter than a single LLM". It is measurable and narrower:

> The same models, wrapped in repository retrieval, evidence verification and rule-based routing,
> produce fewer findings with a higher share of real ones, at a measured cost in money, latency
> and human review time, compared with a single LLM call on the same pull requests.

This is proved by running both on the same labelled set of pull requests and reporting precision,
recall, unsupported-finding rate, human review workload, latency and approximate cost. No result
may be claimed that has not been measured.

## 5. What kind of system this is

An **agentic workflow**, not an autonomous agent. This distinction matters and will be examined.

- The pipeline is fixed and written in ordinary code. The sequence never changes at runtime.
- There are exactly **two** LLM steps: a Security reviewer and a Testing reviewer. They run in
  parallel.
- The LLM never chooses tools, never loops, never retries itself, and never acts on GitHub.
- Merging, de-duplication, evidence verification and routing are **plain Python with no AI in
  them**. They are the parts that must be defended, so they must be readable and unit-tested.

VeriPR only ever **reads** from GitHub. It never posts comments, reviews or statuses back.

## 6. The two repositories

| Repository | Visibility | What it is |
|---|---|---|
| `veripr` | Private | This project. The system itself. |
| `veripr-demo` | Public | A small, ordinary Python web app that VeriPR reviews. Pull requests are opened here to trigger and test the system. It also serves as the labelled evaluation set. |

`veripr-demo` contains none of VeriPR's code. VeriPR contains none of the demo app's code.

## 7. Locked technology

Nothing outside this list is added without updating `docs/SCOPE.md` first.

- Backend: Python 3.12, FastAPI, Uvicorn, pydantic-settings, SQLAlchemy 2, psycopg 3, httpx
- AI: OpenAI Python SDK with Structured Outputs, OpenAI embeddings, LangGraph. Chat calls may go
  to any OpenAI-compatible endpoint (OpenRouter) through a base-URL setting.
- Data: one PostgreSQL database with the pgvector extension, hosted on Supabase, used **only** as
  a plain PostgreSQL database through a connection string and SQLAlchemy. No Supabase Auth,
  Storage, Edge Functions, REST API or client library.
- Frontend: Next.js (App Router), React, Tailwind, TypeScript
- Tests: pytest, respx, ruff
- Local tooling: ngrok for webhook delivery during development

**Not used, deliberately:** Docker, CI/CD pipelines, cloud deployment, job queues (Celery, Redis),
Kubernetes, GitHub Apps, any language other than Python in the reviewed code, any repository
hosting other than GitHub.

## 8. Hard rules

1. **Secrets** come only from environment variables, read in one config module. Never in code,
   tests, logs or commits. `.env` is git-ignored.
2. **Webhook signatures** are verified with HMAC SHA-256 over the raw request body, using a
   constant-time comparison, before the payload is parsed or stored.
3. **All pull request text is untrusted.** Titles, descriptions and code are wrapped in
   `<untrusted>` tags in prompts and described to the model as data, never as instructions.
4. **Every review ends in a known status**: running, done, partial, skipped, failed. No silent
   failures. Every step is logged so a result can be traced afterwards.
5. **Verification and routing are never done by an LLM.** They are deterministic code with tests.
6. **LLM cost is kept low**: send only changed code plus retrieved context, never whole
   repositories. Tokens, cost and latency are recorded for every review.
7. **Tests never call the real OpenAI or GitHub APIs** and never touch the main database.

## 9. Who this code is written for

Three undergraduate students who must explain every line in an oral examination in
January or February 2027.

Therefore: plain, readable code is preferred over clever code. Obvious names. Few layers of
abstraction. Short functions. Comments where a decision was made, explaining why rather than what.
When there was a real alternative to a design choice, it is worth one line saying what it was and
why it was not taken.

A working thin pipeline is always preferred over one perfect module.

## 10. What success looks like

1. Opening a pull request on the demo repository produces findings, with no manual step.
2. Each finding shows its evidence, severity, confidence, verification status and route.
3. A reviewer can accept, reject or flag queued findings, and the decision is stored.
4. A results table compares the single-LLM baseline against VeriPR on real measured numbers.
5. Every team member can explain every module.
