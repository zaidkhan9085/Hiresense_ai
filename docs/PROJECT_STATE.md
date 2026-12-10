# PROJECT_STATE — HireSense AI

> The living source of truth for project status. Read it at the start of every session and update it at the end (see the `session-handoff` skill).
> **The repository wins over this file.** If they disagree, verify, then fix this file.

**Last updated:** 2026-11-25 · **Current phase:** Phase 3 — PostgreSQL, SQLAlchemy, Alembic, JWT (Steps 1–4 done; Phase 3 quiz + review pending)

---

## 1. Objective

Build **HireSense AI**, an AI-powered recruitment intelligence platform (resume ingestion, candidate profiles, job descriptions, semantic search, explainable matching, RAG Q&A, comparison and analytics) **while** turning a JS/TS developer into a job-ready Python/FastAPI/GenAI engineer. The developer's learning matters more than finishing the app. The system helps humans decide; it never makes hiring decisions. Development uses synthetic data only.

## 2. Developer background

About 2.9 years of experience. Strong in JS/TS, React, Next.js, Node/Express and PostgreSQL. Learning Python, FastAPI and GenAI/RAG. About 2 hours per day over an 8-week plan. Learning progress is tracked in `LEARNING_LOG.md`.

## 3. Phase roadmap and deliverables

Estimates assume about 14 hours per week. Do not start a phase until the previous phase's deliverables are verified **and** the developer approves.

| Phase | Week | Focus | Status |
|---|---|---|---|
| 0 | — | Claude instruction system and docs | ✅ Done (approved 2026-11-25) |
| 1 | 1 | Python fundamentals and environment setup | ✅ Done (2026-12-04; quiz 1/5, revision ongoing) |
| 2 | 2 | FastAPI fundamentals | ✅ Done (2026-12-08; quiz weak, revision ongoing) |
| 3 | 3 | PostgreSQL, SQLAlchemy, Alembic, JWT auth | 🟡 In progress |
| 4 | 4 | Resume processing and background tasks (Redis/Celery) | ⚪ Not started |
| 5 | 5 | Embeddings, pgvector, semantic search, basic RAG | ⚪ Not started |
| 6 | 6 | Hybrid search, reranking, candidate matching, evaluation | ⚪ Not started |
| 7 | 7 | Next.js frontend integration and testing | ⚪ Not started |
| 8 | 8 | Docker, CI/CD, deployment, production readiness | ⚪ Not started |

### Deliverables per phase (the definition of done)

**Phase 0 — Instruction system**
- [x] `CLAUDE.md`
- [x] 5 skills: project-development, python-fastapi, rag-engineering, learning-mentor, session-handoff
- [x] docs: PROJECT_STATE, ARCHITECTURE, DATABASE_SCHEMA, API_SPECIFICATION, TECH_DECISIONS, LEARNING_LOG
- [x] README.md
- [x] Developer review and approval (2026-11-25)
- [ ] First commit of the instruction system (only when the developer asks)

**Phase 1 — Python fundamentals and environment**
- [x] Python 3.12+ installed. The package/venv tool is decided (TD-015: uv) and recorded. (2026-11-25: uv 0.13.10, CPython 3.12.16)
- [x] `backend/` created with `uv init` (`pyproject.toml`, `.python-version` = 3.12, `src/backend/` package) and a root `.gitignore` covering `.venv`, `.env`, `__pycache__`, uploads and data outputs. (The `.venv` is not created yet; `uv sync` / `uv run` will create it.)
- [ ] Fundamentals practised in project-relevant code: types, collections, comprehensions, functions, dataclasses, classes/OOP, exceptions, modules/packages, file I/O with `pathlib`, an intro to typing/`Protocol`, and an intro to `async`.
- [ ] A small pure-Python module (no web framework), such as a plain-text synthetic resume → `dataclass` parser, with pytest tests that the developer wrote with guidance.
- [x] The linter/formatter is decided (TD-016: Ruff). pytest 9.2.0 + Ruff 0.17.6 are dev dependencies; `.venv` and `uv.lock` were created by `uv run`.
- [ ] The phase quiz and an independent task are recorded in `LEARNING_LOG.md`.

**Phase 2 — FastAPI fundamentals**
- [x] The FastAPI app skeleton is set up following the module layout in `ARCHITECTURE.md`. Settings use `pydantic-settings` (2026-12-08).
- [x] `GET /api/v1/health` implemented (2026-12-04).
- [x] In-memory CRUD for job descriptions (routers, Pydantic v2 schemas, `Depends`, status codes, the standard error format), completed 2026-12-08.
- [x] Exception handlers, logging setup and API tests with `TestClient` (2026-12-08). The developer was pointed to `/docs`; whether they reviewed it is not confirmed.

**Phase 3 — Database and auth**
- [x] The PostgreSQL environment is decided (TD-017: Homebrew PG 18 on 5433). The sync/async driver is decided (TD-018: async + asyncpg). (2026-12-08)
- [x] SQLAlchemy 2 models and Alembic migrations for `users` and `job_descriptions` (2026-12-10; `candidates` moved to Phase 4 with resumes).
- [x] Register/login/refresh/me endpoints, password hashing, JWT and the `require_roles` RBAC. (2026-12-10)
- [x] Job description CRUD persisted. DB-backed tests are isolated. (2026-12-08/10)

**Phase 4 — Resume processing**
- [ ] A synthetic resume dataset (PDF and DOCX) in `data/synthetic/`.
- [ ] Single and bulk upload endpoints with validation (type, size, checksum de-duplication).
- [ ] PyMuPDF and python-docx extraction, cleaning, and section/field parsing → candidate profile.
- [ ] Redis and a Celery worker. Status tracking (`uploaded → processing → processed/failed`). Retries are safe.
- [ ] Tests for the extractors, the parser and the upload API.

**Phase 5 — RAG and semantic search**
- [ ] pgvector is enabled through a migration, and `resume_chunks` exists with embeddings.
- [ ] Section-aware chunking, Sentence Transformers embeddings in the worker, and the `EmbeddingProvider` interface.
- [ ] Semantic candidate search with metadata filters.
- [ ] RAG Q&A over resumes using `LLMProvider` (Gemini), with validated citations and a "not found" fallback.
- [ ] A golden evaluation set, with baseline Recall@k/MRR recorded below.

**Phase 6 — Advanced retrieval and matching**
- [ ] Hybrid search (full-text + vector, RRF) and an optional cross-encoder reranker, with before/after metrics.
- [ ] Explainable job↔candidate matching with stored component scores and explanations.
- [ ] A candidate comparison endpoint. Analytics endpoints.

**Phase 7 — Frontend**
- [ ] A Next.js + TS + Tailwind app: auth, upload (with status polling), candidates, jobs, search, matches, RAG Q&A with citations, comparison, and analytics.
- [ ] Frontend tests where valuable. The end-to-end flow is verified manually.

**Phase 8 — Production readiness**
- [ ] Dockerfiles and Docker Compose (api, worker, postgres+pgvector, redis, frontend).
- [ ] GitHub Actions CI (lint, tests). Deployment to AWS or a VPS (decision TD-019, with a ₹ cost estimate).
- [ ] Health checks, structured logging, rate limiting, security review, and a backup note.

## 4. Current milestone

**Phase 3 — PostgreSQL, SQLAlchemy, Alembic, JWT.** Steps 1–3 are done: PostgreSQL 18 + async SQLAlchemy + Alembic (12-08), jobs stored in PostgreSQL (12-08), and users + Argon2 password hashing + JWT register/login/refresh/me (12-10). Step 4 (12-10): RBAC with `require_roles`, job ownership, `created_by`, admin user endpoints, `create_admin` script. Next: Phase 3 quiz and review, then Phase 4 after the developer's approval.

Phase 3 plan: Step 1 DB setup ✅ · Step 2 jobs on PostgreSQL ✅ · Step 3 users + password hashing + JWT login ✅ · Step 4 roles (RBAC) protecting endpoints + `created_by` ✅.

## 5. Pending tasks

1. Merge PR #14 (Phase 3 Step 4: RBAC).
2. Phase 3 quiz (includes the skipped warm-ups: cheat sheet #1 and #13) and Phase 3 review.
3. Phase 4 starts only after the developer approves (first decisions: TD-020 file storage; Celery sync/async with TD-018).

## 6. Blockers

- None.

## 7. Known issues

- **Workspace root:** the Git repository is `Hiresense_ai/`, inside the `zaid_fastapi/` folder. Start Claude Code **inside `Hiresense_ai/`**, so that `CLAUDE.md` and `.claude/skills/` load automatically.
- **Two PostgreSQL servers:** HireSense uses `postgresql@18` on **port 5433** (keg-only; its binaries are in `/opt/homebrew/opt/postgresql@18/bin/`). The default `psql` on PATH is **version 14 on 5432**, which belongs to another project (`mastodon_*` databases): never modify or stop it. Use `/opt/homebrew/opt/postgresql@18/bin/psql -p 5433 -U hiresense -d hiresense`.
- **Local DB auth is `trust`** (Homebrew default, localhost only, no password). Production must use a password in `HIRESENSE_DATABASE_URL` (Phase 8).
- **Open self-registration** creates recruiters (TD-026): fine for dev, must be closed before any real deployment (Phase 8). No refresh-token revocation yet (TD-025).
- Timing-based async tests (`test_async_loading.py`) could be flaky on slow CI (Phase 8).
- The MoneyTV reference skill mentioned in the Phase 0 brief was never provided.

## 8. Last verified state (2026-12-10)

| Check | Result |
|---|---|
| Git | `main` at PR #13 merge (bc9b0bb); working branch `feat/phase-3-rbac` (not committed yet) |
| Application code | `backend/app/`: FastAPI app, `core/` (config, errors, logging), `db/` (base, session), `modules/health`, `core/security.py`, `modules/jobs` (async API on PostgreSQL), `modules/users`, `modules/auth`, Phase 1 learning modules; `alembic/` with 3 migrations; `scripts/create_admin.py`. No `frontend/` |
| Tests | `uv run pytest -q` → 118 passed (needs PostgreSQL 18 running on 5433) |
| Python | uv 0.13.10; CPython 3.12.16 (uv-managed); system Python 3.9.6 untouched |
| Key packages | fastapi 0.165.1, uvicorn 0.55.0, pydantic 2.14.4, pydantic-settings 2.16.4, sqlalchemy 2.1.10, asyncpg 0.32.0, alembic 1.20.1, pwdlib 0.4.2 (+ argon2-cffi 25.1.0), pyjwt 2.15.1, email-validator 2.4.0; dev: pytest 9.2.0, ruff 0.17.6, httpx2 2.18.0 |
| Services (Homebrew) | `postgresql@18` 18.7 on 5433 (HireSense: role `hiresense`, DBs `hiresense`, `hiresense_test`); `postgresql@14` 14.24 on 5432 (other project, do not touch); `redis` 8.10.0 running |
| Absent | Docker, pgvector (Phase 5: `brew install pgvector`, which supports PG 18) |

## 9. Verification results (latest)

| Date | What | Command | Result |
|---|---|---|---|
| 2026-12-10 | Test suite (Step 4) | `uv run pytest -q` | 118 passed |
| 2026-12-10 | Lint/format (Step 4) | `ruff check .` / `ruff format --check .` | clean |
| 2026-12-10 | Migration `7eb8f5e2fb3f` round trip | `downgrade -1` → `upgrade head` → `alembic check` | OK; no new upgrade operations |
| 2026-12-10 | Real server RBAC | admin via script; admin PATCH role → viewer; recruiter POST job; viewer GET/POST; recruiter GET /users; no token; admin DELETE other's job | created; 200; 201 with created_by; 200/403; 403; 401; 204; dev DB cleaned (0 jobs, 0 users) |
| 2026-12-10 | Test suite | `uv run pytest -q` | 94 passed |
| 2026-12-10 | Lint/format | `ruff check .` / `ruff format --check .` | clean |
| 2026-12-10 | Migration round trip (dev DB) | `alembic upgrade head` → `downgrade -1` → `upgrade head` → `alembic check` | OK; no new upgrade operations |
| 2026-12-10 | Real server | register → login → `GET /auth/me` → `/auth/me` without token | 201 → token → 200 (no hash in body) → 401; test user deleted |
| 2026-12-08 | Test suite | `uv run pytest -q` | 68 passed |
| 2026-12-08 | Lint/format | `ruff check .` / `ruff format --check .` | clean |
| 2026-12-08 | Models vs migrations | `uv run alembic check` | No new upgrade operations detected |
| 2026-12-08 | Migration round trip (dev DB) | `alembic upgrade head` → `downgrade -1` → `upgrade head` | OK; table dropped and recreated; constraint names as expected |
| 2026-12-08 | Real server | `uvicorn app.main:app` → `GET /api/v1/health` | 200 `{"status":"ok","version":"0.1.0","database":"ok"}` |

Older results are in the session history below.

## 10. Next recommended task

**Phase 3 quiz + review:** ask 5–6 recall questions covering Phase 3 (SQLAlchemy/async session, migrations, hashing, JWT, RBAC) plus the skipped warm-ups; verify all Phase 3 deliverables by running the suite; get approval for Phase 4 (resume upload + parsing, Celery, file storage decision TD-020).

## 11. Important constraints

- Do not jump phases. Verify the previous phase's deliverables, then get approval.
- No dependency before its milestone. No silent technology changes (`TECH_DECISIONS.md`).
- Synthetic data only. No secrets in code. No real PII sent to external APIs.
- Explainable, human-in-the-loop results only. No autonomous hiring decisions.
- Never record unverified progress or test results.

---

## 12. Session history

### 2026-11-25 — Phase 0 — Instruction system created
- **Done:** Inspected the repository (empty Git repo, `main`, no commits). Created `CLAUDE.md`, `README.md`, 5 skills under `.claude/skills/`, and 6 docs under `docs/`.
- **Files changed:** CLAUDE.md, README.md, .claude/skills/{project-development,python-fastapi,rag-engineering,learning-mentor,session-handoff}/SKILL.md, docs/{PROJECT_STATE,ARCHITECTURE,DATABASE_SCHEMA,API_SPECIFICATION,TECH_DECISIONS,LEARNING_LOG}.md
- **Commands run / results:** `git status` → no commits, clean; `python3 --version` → 3.9.6; `which docker uv pyenv` → not found; `psql` found. Frontmatter check → 5/5 valid. Code-file `find` → none. No application code or packages.
- **Known issues:** Python 3.12 is missing. Claude Code must be started inside `Hiresense_ai/`.
- **Incomplete:** The developer's review and approval. Nothing has been committed.
- **Next step:** The developer reviews Phase 0. After approval, Phase 1, Step 1 (TD-015, the Python environment).

### 2026-11-25 — Phase 1 — Step 1: Python tooling installed
- **Done:** The developer approved Phase 0 and asked for the required tools to be installed. TD-015 was decided (uv). uv and Python 3.12 were installed.
- **Files changed:** docs/TECH_DECISIONS.md (TD-015), docs/PROJECT_STATE.md
- **Commands run / results:** `brew install uv` → uv 0.13.10; `uv python install 3.12` → CPython 3.12.16 installed; `uv python find 3.12` + `--version` → Python 3.12.16.
- **Known issues:** None.
- **Incomplete:** The `backend/` project is not created yet. Nothing is committed.
- **Next step:** Phase 1 Step 2: `uv init` the `backend/` project and add `.gitignore` (see §10).

### 2026-11-25 — Phase 1 — Step 2: backend project committed
- **Done:** The developer merged PR #1 (Phase 0). The developer created `backend/` with `uv init`. Claude added a root `.gitignore` and committed both on `feat/phase-1-backend-setup` (PR #2).
- **Files changed:** .gitignore, backend/{pyproject.toml,.python-version,README.md,src/backend/__init__.py}, docs/PROJECT_STATE.md
- **Commands run / results:** `git pull` on main → at merge commit 71cee70. No Python code was run.
- **Known issues:** The `src/backend` vs `app/` layout mismatch (see the Blockers note).
- **Next step:** Phase 1 Step 3: run `uv run backend` (creates `.venv`), learn venv/pyproject, decide on the linter (TD-016).

### 2026-11-25 — Phase 1 — Step 3: tooling + Exercise 1 set up
- **Done:** The developer ran `uv run backend` (created `.venv`, `uv.lock`) and `uv add --dev pytest ruff`. Claude added the Ruff/pytest config to `pyproject.toml`, the Exercise 1 skeleton `backend/src/backend/resume_parser.py` and `backend/tests/test_resume_parser.py`. TD-016 accepted.
- **Files changed:** backend/pyproject.toml, backend/uv.lock (new), backend/src/backend/resume_parser.py (new), backend/tests/test_resume_parser.py (new), docs/{PROJECT_STATE,TECH_DECISIONS,LEARNING_LOG}.md
- **Commands run / results:** `uv run backend` → "Hello from backend!" (Python 3.12.16); `uv run pytest -q` → 9 failed (expected: the skeleton raises NotImplementedError); `uv run ruff check .` → All checks passed; `ruff format --check` → 4 files already formatted.
- **Known issues:** None. Nothing committed yet.
- **Incomplete:** Exercise 1 is assigned to the developer.
- **Next step:** The developer implements `parse_resume()` until `uv run pytest -v` passes, then Claude reviews it (learning-mentor review).

### 2026-11-25 — Phase 1 — Exercise 1 implemented by Claude
- **Done:** The developer switched the learning mode (Claude writes code; the developer reads and answers questions). The `learning-mentor` skill was updated. Claude implemented `parse_resume()` with the helpers `_parse_fields`, `_parse_skills` and `_parse_experience`.
- **Files changed:** backend/src/backend/resume_parser.py, .claude/skills/learning-mentor/SKILL.md, docs/{LEARNING_LOG,PROJECT_STATE}.md
- **Commands run / results:** `uv run pytest -v` → 9 passed; `uv run ruff check .` → All checks passed; `ruff format --check` → 4 files already formatted.
- **Known issues:** None. Nothing committed since PR #2.
- **Next step:** The developer answers the questions on the parser → commit the Phase 1 work through a PR → next fundamentals topic: classes/OOP + `Protocol` (a `ResumeSource` that reads `.txt` files from `data/synthetic/` with `pathlib`).

### 2026-11-25 — Phase 1 — Exercise 1 questions answered, committed
- **Done:** The developer answered Q1 🟡, Q2 ✅, Q3 🔴 (logged). The Phase 1 work was committed on `feat/phase-1-tooling-parser` and a PR was opened.
- **Commands run / results:** `uv run pytest -q` → 9 passed (before the commit).
- **Next step:** The developer merges the PR → next topic: classes/OOP + `Protocol` + `pathlib` (`ResumeSource` reading synthetic `.txt` resumes).

### 2026-11-26 — Phase 1 — ResumeSource (classes, Protocol, pathlib)
- **Session start:** PR #3 was confirmed merged (522240d); `main` was pulled; the merged local branches were deleted; baseline `uv run pytest -q` → 9 passed.
- **Done:** Branch `feat/phase-1-resume-source`. Added `backend/src/backend/resume_source.py` (`RawResume`, the `ResumeSource` Protocol, `DirectoryResumeSource`, `InMemoryResumeSource`, `LoadResult`, `load_resumes()`), `backend/tests/test_resume_source.py` (5 tests), and 3 synthetic resumes plus a README in `data/synthetic/`.
- **Commands run / results:** `uv run pytest -v` → 14 passed; `uv run ruff check .` → All checks passed; `ruff format --check` → 6 files already formatted.
- **Known issues:** None. Not committed yet.
- **Next step:** The developer answers the 3 questions → commit + PR → next topic: functions in depth (`*args`/`**kwargs`, keyword-only args), comprehensions, and an intro to `async`.

### 2026-11-26 — Phase 1 — ResumeSource committed (PR #4)
- **Done:** The developer answered Q1 🔴, Q2 🟡, Q3 ✅ (logged). The developer removed their empty test file `data/synthetic/resumes/bad.txt` themselves before the commit. Committed on `feat/phase-1-resume-source` and opened PR #4. The tests were run after the commit (a script step was skipped), and this entry was added in a follow-up commit.
- **Commands run / results:** `uv run pytest -q` → 14 passed; `ruff check` → passed; `ruff format --check` → clean.
- **Next step:** The developer merges PR #4 → next topic: functions in depth (`*args`/`**kwargs`, keyword-only args) and comprehensions.

### 2026-11-26 — Phase 1 — Functions in depth + comprehensions
- **Session start:** PR #4 was confirmed merged (e711f3a); `main` was pulled; baseline → 14 passed.
- **Done:** Branch `feat/phase-1-functions-comprehensions`. Added `backend/src/backend/resume_filters.py` (`filter_resumes` with keyword-only args, `skill_counts` with `Counter`, `merge_skills(*skill_lists)`), `backend/tests/factories.py` (`make_resume(**overrides)`), and `backend/tests/test_resume_filters.py` (8 tests). Reuse refactor: the de-duplication logic was extracted from `_parse_skills` into `unique_case_insensitive()` in `resume_parser.py`, which is used by both modules.
- **Commands run / results:** `uv run pytest -q` → 22 passed; `ruff check` → passed; `ruff format --check` → 9 files already formatted.
- **Known issues:** None. Not committed yet.
- **Next step:** The developer answers the 3 questions → commit + PR → next topic: an intro to `async`/`await` (the last Phase 1 fundamentals topic), then the Phase 1 review quiz.

### 2026-11-30 — Phase 1 — Functions/comprehensions committed (PR #5)
- **Done:** The developer answered Q1 ✅, Q2 🔴, Q3 🟡 (logged). Committed on `feat/phase-1-functions-comprehensions` and opened PR #5.
- **Commands run / results:** `uv run pytest -q` → 22 passed; `ruff check` → passed; `ruff format --check` → 9 files already formatted (run 2026-11-30, before the commit).
- **Next step:** The developer merges PR #5 → last Phase 1 topic: an intro to `async`/`await` → the Phase 1 review quiz → Phase 2 (FastAPI) after approval.

### 2026-11-30 — Phase 1 — Intro to async/await
- **Session start:** PR #5 was confirmed merged (cf71ecc); `main` was pulled; baseline → 22 passed.
- **Done:** Branch `feat/phase-1-async-intro`. Added `backend/src/backend/async_loading.py` (`parse_all_sequential`, `parse_all_concurrent` with `asyncio.gather`, and a runnable demo) and `backend/tests/test_async_loading.py` (5 tests: coroutine objects, ordering, concurrency speed-up, the blocking `time.sleep` trap, and the `asyncio.to_thread` fix). Async tests use `asyncio.run()`, so no pytest-asyncio dependency was added.
- **Commands run / results:** `uv run pytest -q` → 27 passed (1.7s; the timing tests sleep); `ruff check` → passed after shortening one docstring (E501); `uv run python -m backend.async_loading` → sequential 2.01s, concurrent 0.50s.
- **Known issues:** The timing-based tests use generous margins, but could be flaky on a very slow CI machine. Revisit in Phase 8 CI.
- **Next step:** The developer answers the 3 questions → commit + PR → Phase 1 review quiz → Phase 2 after approval.

### 2026-12-04 — Phase 1 — Async intro committed (PR #6)
- **Done:** The developer answered Q1 ✅, Q2 🔴, Q3 ✅ (logged). Committed on `feat/phase-1-async-intro` and opened PR #6.
- **Commands run / results:** `uv run pytest -q` → 27 passed (1.60s); `ruff check` → passed; `ruff format --check` → 11 files already formatted (run 2026-12-04, before the commit).
- **Next step:** The developer merges PR #6 → Phase 1 review quiz (5 questions, including the blocking-call trap again) → verify the Phase 1 deliverables → Phase 2 (FastAPI) after approval.

### 2026-12-04 — Phase 1 review quiz
- **Done:** Phase 1 quiz given: 1/5 (details in LEARNING_LOG). A recall warm-up rule was added to the `learning-mentor` skill. These changes were added to PR #6.
- **Phase 1 deliverables check:** Python 3.12 + uv ✅; `backend/` + `.gitignore` ✅; fundamentals code with tests (parser, ResumeSource, filters, async) ✅, 27 passing; Ruff decided ✅; phase quiz recorded ✅ (weak recall). In the current learning mode an independent task is optional and was not done.
- **Decision pending:** The developer chooses between starting Phase 2 with revision woven in, or one short revision session first.
- **Next step:** The developer merges PR #6 and chooses the option above.

### 2026-12-04 — Phase 2 — Steps 1–2: layout, FastAPI, health endpoint
- **Done:** PR #6 merged (e6e29c9). Branch `feat/phase-2-fastapi-setup`. Moved `backend/src/backend/` → `backend/app/` (git mv; imports `backend.` → `app.`; the `hello` main() was removed; `__version__ = "0.1.0"`). `pyproject.toml`: removed `[build-system]`/`[project.scripts]`, set the description, added pytest `pythonpath`. Installed `fastapi` 0.165.1 and `uvicorn[standard]` 0.55.0 (runtime) and `httpx2` 2.18.0 (dev, TD-022; `httpx` removed). Added `app/main.py`, `app/modules/health/router.py`, `tests/test_health.py` (3 tests). Docs: TECH_DECISIONS (TD-014 accepted, TD-022), API_SPECIFICATION (health ✅), ARCHITECTURE, README run instructions.
- **Commands run / results:** `uv sync` → old `backend` package uninstalled; `uv run pytest -q` → 30 passed, no warnings (after the httpx2 swap; before it, 1 StarletteDeprecationWarning); `ruff check` → passed; `ruff format --check` → clean; real server: `uvicorn app.main:app --port 8765` → `GET /api/v1/health` 200 `{"status":"ok","version":"0.1.0"}`, `GET /docs` 200.
- **Known issues:** None. Not committed yet.
- **Next step:** The developer answers 3 questions → commit + PR → Step 3: job description CRUD with Pydantic schemas (in memory).

### 2026-12-04 — Phase 2 — Steps 1–2 committed (PR #7)
- **Done:** The developer answered Q1 ✅, Q2 ✅, Q3 🟡 (logged). Committed on `feat/phase-2-fastapi-setup` and opened PR #7.
- **Commands run / results:** `uv run pytest -q` → 30 passed; `ruff check` → passed; `ruff format --check` → clean (run before the commit).
- **Next step:** The developer merges PR #7 → warm-up (2 recall questions) → Step 3: job description CRUD with Pydantic schemas (in memory).

### 2026-12-04 — Phase 2 — Step 3: job description CRUD (in memory)
- **Session start:** PR #7 was confirmed merged (1b0fe96); `main` was pulled; `uv sync`; baseline → 30 passed. Warm-up questions were asked (answers pending).
- **Done:** Branch `feat/phase-2-job-crud`. Added `app/modules/jobs/`: `schemas.py` (JobCreate/JobUpdate/JobRead, the EmploymentType/JobStatus StrEnums, whitespace stripping, field limits, a `model_validator` for the experience range), `repository.py` (`InMemoryJobRepository`), `service.py` (`JobService`, `JobNotFoundError`, `InvalidJobError`; PATCH merges `exclude_unset` changes and re-validates), and `router.py` (5 endpoints; a module-level `_service` global, to be replaced in Step 4). The router is registered in `main.py`. `tests/test_jobs_api.py`: 18 tests, using a monkeypatch fixture to reset the global store.
- **Bug found by the tests and fixed:** a PATCH validation error returned 500 (`UUID is not JSON serializable`) because `ValidationError.errors()` includes the input. Fixed with `include_input=False`.
- **Commands run / results:** `uv run pytest -q` → 48 passed (1 failed before the fix); `ruff check` → passed; `ruff format --check` → 22 files already formatted; real server: POST 201 → GET list 1 job → PATCH location → DELETE 204 → GET 404.
- **Known issues:** In-memory data is lost on restart (expected until Phase 3). The global `_service` needs a test monkeypatch (fixed by Step 4).
- **Next step:** The developer answers the warm-up + 3 questions → commit + PR → Step 4: `Depends()`.

### 2026-12-04 — Phase 2 — Step 3 committed (PR #8)
- **Done:** The developer answered Q1 ✅, Q2 🟡, Q3 🟡 and skipped the warm-up (carried over). Committed on `feat/phase-2-job-crud` and opened PR #8.
- **Commands run / results:** `uv run pytest -q` → 48 passed; `ruff check` → passed; `ruff format --check` → clean (run before the commit).
- **Next step:** The developer merges PR #8 → warm-up (the carried-over questions) → Step 4: `Depends()` replaces the `_service` global and the test monkeypatch.

### 2026-12-04 — Phase 2 — Step 4: dependency injection
- **Session start:** PR #8 was confirmed merged (b76d59e); `main` was pulled; `uv sync`; baseline → 48 passed.
- **Done:** Branch `feat/phase-2-depends`. Added `app/modules/jobs/dependencies.py` (`get_job_repository` → one shared `InMemoryJobRepository`; `get_job_service` depends on it; the `JobServiceDep` `Annotated` alias). The router endpoints take `service: JobServiceDep`; the `_service` global was removed. API tests use `app.dependency_overrides` in a `yield` fixture (replacing the monkeypatch) plus a new test seeding the injected repository directly. New `tests/test_jobs_service.py` (4 tests, no HTTP).
- **Commands run / results:** `uv run pytest -q` → 53 passed; `ruff check` → passed; `ruff format --check` → 24 files already formatted; real server: 2× POST 201 → GET lists both (the shared store works through Depends).
- **Known issues:** None. Not committed yet.
- **Next step:** The developer answers the warm-up + 3 questions → commit + PR → Step 5: standard error body, `pydantic-settings` config, logging.

### 2026-12-04 — Phase 2 — Step 4 committed (PR #9)
- **Done:** The developer answered Q1 🟡, Q2 🔴, Q3 🔴 and skipped the warm-up again. A pace change was offered (choice pending). Committed on `feat/phase-2-depends` and opened PR #9.
- **Commands run / results:** `uv run pytest -q` → 53 passed; `ruff check` → passed; `ruff format --check` → clean (run before the commit).
- **Next step:** The developer merges PR #9 and picks a pace (A/B/C) → Step 5: error format, settings, logging (split into smaller sub-steps if A).

### 2026-12-08 — Phase 2 — Step 5: error format, settings, logging
- **Session start:** PR #9 was confirmed merged (38efdd6); `main` was pulled; `uv sync`; baseline → 53 passed. The developer chose pace B ("slightly faster"), recorded in the `learning-mentor` skill and in memory.
- **Done:** Branch `feat/phase-2-errors-settings-logging`. Added `pydantic-settings` 2.16.4. New `app/core/`: `config.py` (`Settings`, the `HIRESENSE_` env prefix, `.env`, `@lru_cache get_settings`), `exceptions.py` (`AppError` base with `status_code`/`code`/`message`/`details`), `errors.py` (handlers for AppError, RequestValidationError (no input echoed), Starlette HTTP errors, and unhandled exceptions → safe 500 + logged traceback), `logging.py` (`configure_logging`, a request-logging middleware that logs the path without the query string). `main.py` wires them in. `JobNotFoundError`/`InvalidJobError` now subclass `AppError`; the router lost all try/except. Added `backend/.env.example`. New tests: `tests/test_errors.py` (6), `tests/test_config_and_logging.py` (4); 2 job tests updated to the new error shape.
- **Fixed during the work:** a script assertion error (nothing written, rerun); the logging test was too broad (matched the test client's own log line) and was narrowed to the `app.requests` logger; the `test_app` variable was renamed to avoid a pytest collection warning; Ruff reformatted 2 files.
- **Commands run / results:** `uv run pytest -q` → 63 passed, no warnings; `ruff check` → passed; `ruff format --check` → 31 files already formatted; real server: unknown route → `NOT_FOUND`, unknown job → `JOB_NOT_FOUND` with `details.job_id`, empty title → 422 `VALIDATION_ERROR`; the server log shows one `app.requests` line per request.
- **Known issues:** None. Not committed yet.
- **Next step:** The developer answers the warm-up + 3 questions → commit + PR → Phase 2 review quiz → Phase 3 after approval.

### 2026-12-08 — Phase 2 — Step 5 committed (PR #10)
- **Done:** The developer answered Q1–Q3 all ✅. The warm-up was skipped and folded into the Phase 2 quiz. Committed on `feat/phase-2-errors-settings-logging` and opened PR #10. The Phase 2 quiz was given (answers pending).
- **Commands run / results:** `uv run pytest -q` → 63 passed; `ruff check` → passed; `ruff format --check` → clean (run before the commit).
- **Next step:** The developer merges PR #10 and answers the Phase 2 quiz → verify the Phase 2 deliverables → Phase 3 after approval (first decision: TD-017, local PostgreSQL via Homebrew vs Docker; TD-018, sync vs async SQLAlchemy).

### 2026-12-08 — Phase 2 review + Phase 3 environment findings
- **Phase 2:** PR #10 merged. All deliverables are done (63 tests). Quiz: 0 ✅, 2 🟡, 1 🔴, 2 skipped (LEARNING_LOG). Phase 2 is marked done; revision continues.
- **Environment found (read-only checks):** Homebrew `postgresql@14` 14.24 is **running** on the default port and holds **another project's databases** (`mastodon_development`, `mastodon_test`), so do not modify, upgrade or stop it. Homebrew `redis` 8.10.0 is running (useful in Phase 4). The Homebrew `pgvector` formula (1.0.0) builds only for `postgresql@18` and `@19`, so it cannot be used with PG14 without a manual source build. Docker is still not installed.
- **Pending decisions (developer):** TD-017 (where Phase 3's PostgreSQL runs) and TD-018 (sync vs async SQLAlchemy). Options were presented with recommendations.
- **Branch:** `feat/phase-3-database` (docs only so far, not committed).

### 2026-12-08 — Phase 3 — Step 1: database setup
- **Decisions (developer):** TD-017 = 1A (Homebrew PostgreSQL 18 on port 5433), TD-018 = 2B (async SQLAlchemy + asyncpg). Cheat sheet requested "at the end".
- **Installed:** `brew install postgresql@18` (with `HOMEBREW_NO_AUTO_UPDATE`, `NO_INSTALLED_DEPENDENTS_CHECK`, `NO_INSTALL_UPGRADE` to protect PG14); keg-only, not linked. Port set to 5433 in `/opt/homebrew/var/postgresql@18/postgresql.conf`; `brew services start postgresql@18`. Created role `hiresense` and DBs `hiresense`, `hiresense_test`. PG14 verified still running and unchanged. Python: `sqlalchemy[asyncio]` 2.1.10, `asyncpg` 0.32.0, `alembic` 1.20.1.
- **Code:** `app/core/config.py` (+ required `database_url`), `app/db/base.py` (`Base` with naming convention, `TimestampMixin`), `app/db/session.py` (async engine, NullPool in tests, `SessionFactory`, `get_db_session`, `DbSession`), `app/modules/jobs/models.py` (`JobDescription`, VARCHAR+CHECK enums, experience CHECK, status index). Alembic (async template): `alembic.ini` (dated file names, URL from settings), `alembic/env.py` (settings URL, `Base.metadata`, `disable_existing_loggers=False`), migration `87892ed192c0` create job_descriptions. `/health` is now `async def` with a `SELECT 1` check (503 + `degraded` if the DB is down). `backend/.env.example` (+ DB URL) and a local `backend/.env` (gitignored). Ruff: `known-third-party = ["alembic"]`.
- **Tests:** `tests/conftest.py` (forces `hiresense_test` + `environment=test` before imports; session-scoped `alembic upgrade head`; `anyio_backend`), `tests/test_database.py` (`alembic check`, DB defaults, CHECK constraint via IntegrityError), the health tests (DB ok + 503 when down), and a config test (missing `database_url` fails fast).
- **Commands run / results:** `alembic upgrade head` → `downgrade -1` → `upgrade head` on dev DB OK; `uv run pytest -q` → 68 passed; `ruff check`/`format --check` → clean (after splitting one long migration line); `alembic check` → no differences; real server `/health` → 200 with `database: ok`.
- **Known issues:** see §7 (two PG servers, trust auth).
- **Next step:** The developer answers the 3 questions → commit + PR → Step 2: jobs API on PostgreSQL.

### 2026-12-08 — Phase 3 — Step 1 committed (PR #11)
- **Done:** The developer answered Q1 ✅, Q2 🟡, Q3 ✅ (logged; the cheat sheet entry for migrations was expanded). Committed on `feat/phase-3-database` and opened PR #11.
- **Commands run / results:** `uv run pytest -q` → 68 passed; `ruff check`/`format --check` → clean; `alembic check` → no differences (run before the commit).
- **Next step:** The developer merges PR #11 → glance at CHEATSHEET.md → Step 2: jobs API on PostgreSQL.

### 2026-12-08 — Phase 3 — Step 2: jobs API on PostgreSQL
- **Session start:** PR #11 was confirmed merged (ed1177c); `main` was pulled; `uv sync`; `alembic upgrade head` (dev DB already at head); baseline → 68 passed. Warm-up asked (answers pending).
- **Done:** Branch `feat/phase-3-jobs-on-postgres`. `repository.py`: `InMemoryJobRepository` replaced by an async `SqlJobRepository(session)` (`add` (plain def: staging only), `get`, `list` with SQL filters (`status`, `title ILIKE`), ordered by `created_at, id`, `delete`, `commit_and_refresh`). `service.py`: all methods `async`; the service decides when to commit; PATCH validates the merged result before changing the row; ORM → `JobRead.model_validate` (`from_attributes=True` added to `JobRead`). `dependencies.py`: chain `get_db_session → get_job_repository → get_job_service`. `router.py`: all endpoints `async def` + `await`. Tests: `clean_db` fixture in `conftest.py` (TRUNCATE before/after), API tests on the real test DB (the in-memory override was removed), a new persistence test reading the table directly, and service tests rewritten as async DB tests (including "invalid update leaves row unchanged").
- **Commands run / results:** `uv run pytest -q` → 68 passed (first run after the change); `ruff check` → clean; `ruff format` → unchanged; no references to `InMemoryJobRepository` left; real server: create job → stop server → restart → `GET` 200 same job → `DELETE` 204 (dev DB left clean).
- **Known issues:** none new.
- **2026-12-10:** Q1 ✅, Q2 ⚠️ (commit vs refresh mixed up), Q3 ✅; warm-up skipped. Checks re-run, committed, PR #12 opened.
- **Next step:** PR #12 merge → Step 3: users + password hashing + JWT login.

### 2026-12-10 — Phase 3 — Step 3: users, password hashing, JWT login
- **Session start:** PR #12 confirmed merged (b0da8b8); `main` pulled; branch `feat/phase-3-users-auth`; baseline → 68 passed. Developer asked for Hinglish "In one sentence:" lines (recorded in the learning-mentor skill + memory). Developer chose `pwdlib[argon2]` (TD-024) and PyJWT (TD-025).
- **Done:** `uv add "pwdlib[argon2]" pyjwt email-validator`. Settings: `jwt_secret` (`SecretStr`, required, ≥32 chars), `jwt_algorithm`, `access_token_minutes` (15), `refresh_token_days` (7); `.env.example` + README updated. `app/core/security.py`: hash/verify (Argon2), `DUMMY_PASSWORD_HASH`, `create_token` / `decode_token` with `type` claim, `InvalidTokenError`. `modules/users/` (model `User`, `UserRole`, `UserRead`, `SqlUserRepository`). Migration `32f790d0b551` (users). `modules/auth/` (schemas, `AuthService` with hashing in `asyncio.to_thread`, `get_current_user` via `HTTPBearer`, `CurrentUser`, router: register/login/refresh/me). `alembic/env.py` imports the users model. `conftest.py`: test-only JWT secret, TRUNCATE also `users`. Tests: `test_security.py` (8), `test_auth_api.py` (18).
- **Commands run / results:** see §9 (94 passed; ruff clean; migration round trip + `alembic check` OK; real-server register/login/me check OK, test user removed).
- **Known issues:** local `backend/.env` has no `HIRESENSE_JWT_SECRET` yet (developer must add it; Claude did not write a secret into the file). Open registration (TD-026).
- **Answers:** Q1 ✅, Q2 ⚠️ (why = user enumeration), Q3 ✅. Checks re-run, committed, PR #13 opened.
- **Next step:** PR #13 merge → Step 4 RBAC.

### 2026-12-10 — Phase 3 — Step 4: roles (RBAC), job ownership, admin users
- **Session start:** PR #13 confirmed merged (bc9b0bb); `.env` has `HIRESENSE_JWT_SECRET` (checked for presence only, value not read); branch `feat/phase-3-rbac`; baseline → 94 passed.
- **Done:** `ForbiddenError` (403) in `core/exceptions.py`. `require_roles(*roles)` dependency factory + `AdminUser`, `RecruiterOrAdmin` aliases. Jobs: router-level `Depends(get_current_user)`; POST/PATCH/DELETE need recruiter/admin; `JobService._ensure_can_modify` (admin any, recruiter own); `created_by` set from the token; `JobRead.created_by`. Migration `7eb8f5e2fb3f` (NOT NULL FK RESTRICT + index; stops with a clear message if ownerless jobs exist). Users admin: `UserUpdate` (null rejected), `UserPage`, `SqlUserRepository.list_page`, `UserService` (404, 409 on own account), router `GET /users`, `PATCH /users/{id}`. `scripts/create_admin.py` (hidden password prompt; creates or promotes). Tests: `factories.insert_user` / `create_user_headers`; jobs API tests run as a recruiter by default + 6 RBAC tests; service tests take an actor + 3 ownership tests; DB tests (FK, RESTRICT); `test_users_api.py` (10); `test_create_admin_script.py` (3); `test_errors.py` and the logging test now send a token.
- **Commands run / results:** see §9 (118 passed; ruff clean; migration round trip + `alembic check` OK; real-server RBAC check OK, dev DB cleaned).
- **Known issues:** none new (TD-025/TD-026 follow-ups still open).
- **Answers:** Q1 ✅ (code not named), Q2 ✅, Q3 ⚠️ (impersonation). Checks re-run, committed, PR #14 opened.
- **Next step:** PR #14 merge → Phase 3 quiz + review → Phase 4 approval.
