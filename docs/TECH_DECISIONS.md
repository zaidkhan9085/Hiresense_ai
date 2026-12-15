# TECH_DECISIONS — HireSense AI

> Architectural decision log. **Never silently edit or delete a decision.** To change one, add a new entry and mark the old one `Superseded by TD-xxx`.
> Status values: **Accepted** (agreed and in force) · **Proposed** (Claude's recommendation, needs the developer's confirmation) · **Open** (to decide at the stated phase) · **Superseded**.
> A proposed change must include the reason, the alternatives, the trade-offs and the cost impact (₹ where relevant).

## Summary

| ID | Decision | Status | Phase |
|---|---|---|---|
| TD-001 | Python 3.12+ with FastAPI | Accepted | 1–2 |
| TD-002 | Pydantic v2 for validation and settings | Accepted | 2 |
| TD-003 | PostgreSQL + SQLAlchemy 2 + Alembic | Accepted | 3 |
| TD-004 | JWT (access + refresh) with RBAC | Accepted | 3 |
| TD-005 | pgvector instead of a dedicated vector DB | Accepted | 5 |
| TD-006 | Sentence Transformers for local embeddings | Accepted | 5 |
| TD-007 | Embedding model `all-MiniLM-L6-v2` (384-d) | Proposed | 5 |
| TD-008 | Direct RAG implementation; no LangChain/LlamaIndex initially | Accepted | 5 |
| TD-009 | Gemini API as the initial LLM, behind `LLMProvider` | Accepted | 5 |
| TD-010 | PyMuPDF + python-docx for extraction | Accepted (licence noted) | 4 |
| TD-011 | Celery + Redis for background processing | Accepted | 4 |
| TD-012 | Next.js + TypeScript + Tailwind frontend | Accepted | 7 |
| TD-013 | Docker, Docker Compose, GitHub Actions | Accepted | 8 |
| TD-014 | Monorepo with a feature-module backend layout (`backend/app/`) | Accepted | 2 |
| TD-015 | uv for Python install, venv and dependencies | Accepted | 1 |
| TD-016 | Ruff for linting and formatting | Accepted | 1 |
| TD-017 | Local PostgreSQL 18 via Homebrew on port 5433 | Accepted | 3 |
| TD-018 | Async SQLAlchemy + asyncpg | Accepted | 3 |
| TD-019 | Hosting: AWS vs VPS | Open | 8 |
| TD-020 | File storage: local disk vs S3-compatible | Open | 4 / 8 |
| TD-021 | Human-in-the-loop, explainable scoring; synthetic data only | Accepted | all |
| TD-022 | `httpx2` instead of `httpx` for the TestClient | Accepted | 2 |
| TD-023 | Error, config and logging conventions | Accepted | 2 |
| TD-024 | Password hashing: `pwdlib` + Argon2 | Accepted | 3 |
| TD-025 | JWT design: PyJWT, HS256, access 15 min + refresh 7 days | Accepted | 3 |
| TD-026 | Open self-registration as `recruiter` (dev); role never set by the client | Accepted (revisit Phase 8) | 3 |
| TD-027 | Rule-based resume parsing (regex + heading synonyms), no LLM, in Phase 4 | Accepted | 4 |

---

## Accepted

### TD-001 — Python 3.12+ with FastAPI
- **Reason:** The target roles need it. FastAPI offers type-hint–driven validation, automatic OpenAPI docs, async support and a gentle path from Express.
- **Alternatives:** Django + DRF (batteries included, heavier, less async-native); Flask (minimal, manual validation); staying on Node (does not meet the learning goal).
- **Trade-offs:** Fewer built-ins than Django (auth and admin are built by hand), which is valuable for learning.
- **Status:** Accepted.

### TD-002 — Pydantic v2
- **Reason:** It is FastAPI's native validation layer. v2 is Rust-backed and fast; `pydantic-settings` handles configuration.
- **Alternatives:** dataclasses plus manual validation; marshmallow.
- **Trade-offs:** Many tutorials still show v1 syntax, so stay alert to that.
- **Status:** Accepted.

### TD-003 — PostgreSQL + SQLAlchemy 2 + Alembic
- **Reason:** The developer already knows PostgreSQL. SQLAlchemy is the industry-standard Python ORM, and Alembic gives versioned migrations. Postgres also hosts pgvector (TD-005).
- **Alternatives:** SQLModel (simpler, less mature, hides SQLAlchemy concepts); Tortoise ORM; raw SQL with asyncpg.
- **Trade-offs:** SQLAlchemy has a steeper learning curve, but it is the skill interviewers expect.
- **Status:** Accepted.

### TD-004 — JWT (access + refresh) with RBAC
- **Reason:** Stateless API auth that suits a separate Next.js frontend. It is common in interviews.
- **Alternatives:** server sessions with cookies; an external IdP (Auth0, Cognito, Clerk).
- **Trade-offs:** Revocation is harder (needs short expiry or a denylist). The password-hashing library is chosen in Phase 3.
- **Status:** Accepted.

### TD-005 — pgvector instead of a dedicated vector DB
- **Reason:** One database to run, SQL joins between vectors and metadata, transactions, and no extra cost. It is ample for thousands to low millions of chunks.
- **Alternatives:** Qdrant, Weaviate, Pinecone (managed, paid), Chroma, FAISS (a library, not a DB).
- **Trade-offs:** Less specialised tuning than a dedicated vector DB, and filtered ANN search needs care. It can migrate later behind the retrieval interface.
- **Cost:** ₹0 extra (it runs inside Postgres).
- **Status:** Accepted.

### TD-006 — Sentence Transformers for local embeddings
- **Reason:** Free, runs offline on a CPU, keeps resume text local, and is educational (you see the vectors).
- **Alternatives:** Gemini/OpenAI/Voyage embedding APIs (better quality, cost per token, data leaves the machine).
- **Trade-offs:** CPU embedding is slower and pulls in PyTorch (a large install of roughly 1 GB+). It must run in workers, not request handlers.
- **Status:** Accepted.

### TD-008 — Direct RAG implementation first
- **Reason:** The learning goal is to understand chunking, retrieval, context building and citations without framework abstractions hiding them.
- **Alternatives:** LangChain, LlamaIndex, Haystack.
- **Trade-offs:** More code to write. Adopting a framework later requires a new TD entry with a concrete justification.
- **Status:** Accepted.

### TD-009 — Gemini API as the initial LLM, behind `LLMProvider`
- **Reason:** A low-cost, free-tier option for development.
- **Alternatives:** Claude, OpenAI, local models through Ollama (free, needs RAM/GPU, lower quality).
- **Trade-offs:** Free-tier quotas and rate limits can change. Free-tier data-usage terms must be checked, which is one reason only synthetic data is sent. The provider interface keeps switching cheap.
- **Cost:** Expected ₹0 during development on the free tier, but verify the quotas in Phase 5. Paid usage needs approval.
- **Status:** Accepted.

### TD-010 — PyMuPDF + python-docx
- **Reason:** PyMuPDF offers fast, accurate PDF text extraction with page information. python-docx is the standard for DOCX.
- **Alternatives:** pypdf (BSD licence, simpler, weaker layout handling); pdfplumber (MIT, good for tables, slower); unstructured (heavy).
- **Trade-offs:** **PyMuPDF is AGPL-3.0** (or a commercial licence). This is fine for a personal or open-source learning project. Review it before any closed-source or commercial use; switching to pypdf or pdfplumber would be the fallback.
- **Status:** Accepted, with the licence caveat.
- **Update 2026-12-14 (Phase 4 Step 1):** pinned `pymupdf>=1.28.2,<2`. PyMuPDF 2.x installs ~220 MB of extra packages (`onnxruntime`, `numpy`, `networkx`, `pymupdf-layout`, `pymupdf4llm`) for AI layout analysis that HireSense does not use; 1.28 has no dependencies and the same text extraction. Developer's choice (options: 1.28 pinned / 2.2 latest / switch to pypdf). Revisit if layout-aware extraction is ever needed.

### TD-011 — Celery + Redis
- **Reason:** Bulk resume parsing and embedding are CPU-heavy and must not block the API. Celery is the most widely asked-about Python task queue.
- **Alternatives:** FastAPI `BackgroundTasks` (in-process, no retries or durability); RQ (simpler); Dramatiq; Arq (async-native).
- **Trade-offs:** More moving parts. Celery is synchronous, which interacts with TD-018 (an async DB driver needs care inside workers).
- **Status:** Accepted.

### TD-012 — Next.js + TypeScript + Tailwind
- **Reason:** The developer's existing strength, and it fits the target role of a Python + React full-stack developer.
- **Status:** Accepted.

### TD-013 — Docker, Docker Compose, GitHub Actions
- **Reason:** Reproducible environments, a CI that is standard in the industry, and simple deployment on a single host.
- **Note:** Docker is **not currently installed** (verified 2026-11-25). See TD-017 for how Postgres runs before Phase 8.
- **Status:** Accepted.

### TD-021 — Human-in-the-loop, explainable results; synthetic data only
- **Reason:** Ethical and legal risk in automated hiring. Explainability is also a product strength.
- **Rules:** No autonomous decisions. Component scores and citations are always shown. No protected attributes. Synthetic resumes only in development.
- **Status:** Accepted.

---

## Proposed (needs the developer's confirmation)

### TD-007 — Embedding model `all-MiniLM-L6-v2` (384 dimensions)
- **Reason:** Small (~80 MB), fast on a CPU, well documented, and a good baseline.
- **Alternatives:** `BAAI/bge-small-en-v1.5` (384-d, often better retrieval quality); `all-mpnet-base-v2` (768-d, better quality, slower).
- **Trade-offs:** Lower quality than larger models. Changing models means re-embedding and possibly changing the vector dimension (a migration).
- **Plan:** Start with MiniLM, evaluate against bge-small on the golden set in Phase 5/6, and record the result.
- **Status:** Proposed.

### TD-014 — Monorepo with a feature-module backend layout
- **Reason:** Each feature (`modules/candidates/`) holds its own router, schemas, service, repository and models. This keeps related code together and scales better than global `routers/`, `models/` and `schemas/` folders. The `backend/` and `frontend/` folders sit in one repository.
- **Alternatives:** Layer-based layout (common in tutorials, simpler at first); separate repositories for the frontend and backend.
- **Trade-offs:** Slightly more structure on day one, so introduce it gradually in Phase 2.
- **Status:** Accepted 2026-12-04 (the developer chose option A). The code moved from `backend/src/backend/` (the uv package layout) to `backend/app/`. `pyproject.toml` no longer has `[build-system]` or `[project.scripts]`; the backend is an application, not an installable package. pytest finds `app` through `pythonpath = ["."]`. Imports: `from app.x import y`.

---

## Open (decide when the phase arrives)

_TD-015 was decided on 2026-11-25. It is kept below in its original position, with the status Accepted._

### TD-015 — uv for Python install, virtual environment and dependencies (Phase 1) — Accepted 2026-11-25
- **Decision:** `uv` (installed through Homebrew) manages the Python version (3.12), the project `.venv`, `pyproject.toml` dependencies and the `uv.lock` lockfile.
- **Reason:** One fast tool that covers the jobs of nvm + npm + package-lock. It is reproducible through the lockfile, and it is becoming common in the industry. The developer asked for the setup to be installed directly ("install whatever is needed").
- **Alternatives:** `pyenv` + `venv` + `pip` (classic, more steps); Homebrew `python@3.12` + `venv` + `pip`; Poetry.
- **Trade-offs:** uv is a newer tool, so some tutorials show `pip`/`venv` instead. The underlying concepts (venv, `site-packages`, `pyproject.toml`) are still taught explicitly in Phase 1, and `uv pip` / `python -m venv` equivalents are shown so that the knowledge transfers.
- **Verified:** `uv 0.13.10`; `uv python install 3.12` → CPython 3.12.16 at `~/.local/share/uv/python/`. The system Python 3.9.6 is left untouched.
- **Status:** Accepted.

### TD-016 — Ruff for linting and formatting (Phase 1) — Accepted 2026-11-25
- **Decision:** Ruff 0.17.6 as a dev dependency (`uv add --dev ruff`), configured in `backend/pyproject.toml` (line length 100, rules E/F/I/UP/B). Commands: `uv run ruff check .`, `uv run ruff format .`.
- **Reason:** One fast tool replaces Black + isort + flake8 (the Python equivalent of ESLint + Prettier). It is the current industry default.
- **Alternatives:** Black + isort + flake8; Pylint.
- **Trade-offs:** No type checking. mypy/pyright can be considered later as a separate decision.
- **Status:** Accepted.

### TD-017 — Local PostgreSQL 18 via Homebrew on port 5433 (Phase 3) — Accepted 2026-12-08
- **Context:** Homebrew `postgresql@14` was already running on 5432 with **another project's databases** (`mastodon_*`). The Homebrew `pgvector` formula (needed in Phase 5) builds only for PostgreSQL 18/19. Docker was not installed.
- **Decision:** `brew install postgresql@18` (keg-only, not linked), `port = 5433`, run as a brew service. Role `hiresense`; DBs `hiresense` (dev) and `hiresense_test` (tests). PG14 is left untouched.
- **Alternatives:** Reuse PG14 (would need a manual pgvector build, shared server); Docker now (closest to production, big install, early Docker learning, Docker Desktop licensing for larger companies).
- **Trade-offs:** Two PostgreSQL servers on one Mac (watch the ports and use the full PG18 `psql` path). Local auth is `trust` (no password), acceptable for localhost dev only. Docker Compose still comes in Phase 8.
- **Cost:** ₹0.
- **Status:** Accepted.

### TD-018 — Async SQLAlchemy + asyncpg (Phase 3) — Accepted 2026-12-08
- **Decision:** `sqlalchemy[asyncio]` 2.x with the `asyncpg` driver; `AsyncSession` per request via `get_db_session`; DB-touching endpoints are `async def`. Alembic uses the async template. Tests use `NullPool` (each TestClient request runs in a fresh event loop).
- **Reason:** The developer chose async (modern, common in interviews, scales well under I/O).
- **Alternatives:** Sync SQLAlchemy + psycopg 3 with `def` endpoints (Claude's recommendation: simpler, easier to share with Celery).
- **Trade-offs:** More complexity: no lazy loading in async (relationships must be eager-loaded with `selectinload`), event-loop/pool pitfalls in tests, and **Celery workers (Phase 4) are synchronous**, so they will need `asyncio.run(...)` around async service calls or a separate sync session. Revisit at Phase 4 start.
- **Status:** Accepted.

### TD-019 — Hosting: AWS vs VPS (Phase 8)
- **Options:** A VPS (Hetzner, DigitalOcean, Hostinger and similar) running Docker Compose, roughly ₹500–₹2,000 per month; AWS (EC2/Lightsail, optionally RDS), more resume-relevant and can use the free tier, with costs varying. Sentence Transformers needs about 2 GB+ of RAM.
- **To decide:** In Phase 8, with current pricing in ₹.

### TD-020 — File storage (Phase 4 / 8)
- **Options:** Local disk behind a `FileStorage` interface (development); S3 or another S3-compatible store in production.

### TD-022 — `httpx2` instead of `httpx` for the FastAPI TestClient (Phase 2) — Accepted 2026-12-04
- **Reason:** Starlette 1.10 (under FastAPI 0.165.1) emits `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.`
- **Decision:** Dev dependency `httpx2` (2.18.0); `httpx` removed. Test-only; no runtime impact.
- **Alternatives:** Keep `httpx` and ignore the warning (it would break when support is removed).
- **Status:** Accepted.

### TD-023 — Error, config and logging conventions (Phase 2) — Accepted 2026-12-08
- **Decision:** (1) Domain errors subclass `AppError`, which carries `status_code`, `code` and `message`; central handlers produce `{"error": {code, message, details}}`, so routers have no try/except. (2) Validation errors return `loc`/`msg`/`type` only, never the input (PII safety). (3) Settings use `pydantic-settings` with the `HIRESENSE_` env prefix and `backend/.env` (gitignored; `.env.example` committed), invalid values fail at startup. (4) Standard `logging`; the request middleware logs method, path, status and duration, but **not** query strings or bodies.
- **Reason:** One predictable error shape for the Next.js frontend; less repetition; privacy by default.
- **Alternatives:** Per-router try/except → HTTPException (repetitive; the Step 3 approach); a mapping table from exception class to status in the handler (keeps HTTP numbers out of services, but every new error then needs a handler edit).
- **Trade-offs:** `AppError` holds an HTTP status number, a small piece of HTTP knowledge inside services. Accepted because it is a plain `int`, with no FastAPI import, so Celery workers can still use the services.
- **Status:** Accepted.

### TD-024 — Password hashing: `pwdlib[argon2]` (Phase 3) — Accepted 2026-12-10
- **Decision:** Hash passwords with `pwdlib` using `PasswordHash.recommended()` (Argon2id). Hashing/verifying runs in `asyncio.to_thread` because it is CPU-bound. Unknown-email logins verify against a dummy hash so timing doesn't reveal which emails exist.
- **Reason:** Argon2 is the current OWASP-recommended algorithm (memory-hard, costly on GPUs). `pwdlib` is maintained and used in the current FastAPI docs.
- **Alternatives:** `passlib` + bcrypt (unmaintained, breaks with newer `bcrypt`, 72-byte password limit); `bcrypt` directly; `argon2-cffi` directly (pwdlib wraps it and makes future algorithm upgrades easier).
- **Trade-offs:** One extra small dependency over `argon2-cffi`. Each login costs tens of ms of CPU, which is intended.
- **Status:** Accepted (developer's choice).

### TD-025 — JWT design (Phase 3) — Accepted 2026-12-10
- **Decision:** `PyJWT`, HS256 with `HIRESENSE_JWT_SECRET` (env only, `SecretStr`, min 32 chars). Access token 15 min, refresh token 7 days (both configurable). Claims: `sub` (user id), `type` (`access`|`refresh`), `iat`, `exp`, `jti`. Tokens of the wrong type are rejected. Every request reloads the user, so a disabled or deleted user is blocked even with a valid token. Bearer header via `HTTPBearer` (JSON login body, not the OAuth2 form).
- **Reason:** Implements TD-004. PyJWT is small, maintained and used by the FastAPI docs; HS256 is enough for one backend signing and checking its own tokens.
- **Alternatives:** `python-jose` (less maintained); RS256 key pairs (useful when other services verify tokens; not needed now); server-side sessions.
- **Trade-offs:** No revocation/rotation of refresh tokens yet (a stolen refresh token works until expiry). Possible later: store `jti` in Redis for logout/rotation. Revisit before deployment (Phase 8).
- **Status:** Accepted (developer's choice of library).

### TD-026 — Registration policy (Phase 3) — Accepted 2026-12-10, revisit Phase 8
- **Decision:** `POST /auth/register` is open and always creates a `recruiter`; the request has no `role` field (extra fields are ignored). Admins will change roles via the admin user endpoints (Step 4); the first admin is created by a small script (Step 4).
- **Reason:** Simple for local development and demos; a client can never make itself admin.
- **Alternatives:** admin-only registration / invitations (safer for real PII; more work); default `viewer`.
- **Trade-offs:** In production, open sign-up would let strangers become recruiters and see candidate data. Must be closed (admin-only or invite) before any real deployment.
- **Status:** Accepted for development.

### TD-027 — Rule-based resume parsing (Phase 4) — Accepted 2026-12-15
- **Decision:** `app/modules/resumes/parsing.py` turns extracted text into a `ParsedProfile` with plain rules: a heading-synonym table for sections, regexes for email/phone/location and job lines (`Title - Company (Period)`), month/year date parsing, and an experience estimate that merges overlapping job ranges. Problems become `warnings`, not crashes. Header lines other than name/contact are never stored (no protected attributes).
- **Reason:** Deterministic, free, fast, testable offline, and every field is explainable (TD-021). Teaches regex/text processing before GenAI.
- **Alternatives:** LLM extraction with Gemini (handles messy layouts; costs money per resume, needs synthetic-only data, can hallucinate, harder to test); spaCy NER (extra model, weaker on resume structure); commercial parsers (cost, data leaves the system).
- **Trade-offs:** Real resumes with unusual layouts will parse less well (unknown headings, other job-line formats). Mitigation: warnings + human review in the UI; an optional LLM-assisted fallback can be evaluated in Phase 5/6 behind the `LLMProvider` interface, recorded as a new TD.
- **Status:** Accepted.
