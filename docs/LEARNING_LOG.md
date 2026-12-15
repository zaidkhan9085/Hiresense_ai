# LEARNING_LOG — HireSense AI

> Maintained under the `learning-mentor` skill. **Record only evidence-based progress.** Claude explaining a concept moves it to Level 1 at most; higher levels require the developer's own demonstrated work.

## Evidence scale

| Level | Meaning | Evidence required |
|---|---|---|
| 0 | Not started | — |
| 1 | Introduced | Explanation given |
| 2 | Understands | Correctly explains or predicts code that Claude wrote (✅ answers) |
| 3 | Independent | Implemented or modified it without help (optional in the current learning mode) |
| 4 | Interview-ready | Explains trade-offs; passed the understanding checks and the phase quiz |

## Baseline (self-reported, 2026-11-25)

- **Strong:** JavaScript, TypeScript, React, Next.js, Node.js, Express, PostgreSQL (SQL).
- **Some:** general backend development.
- **Learning:** Python, FastAPI, GenAI, RAG.
- No Python, FastAPI or RAG competencies have been assessed yet.

---

## 1. Competency tracker

### Python
| Concept | Level | Evidence / date |
|---|---|---|
| Environment: venv, pip/uv, pyproject.toml | 2 | 2026-11-25: ran uv init/run/add --dev with guidance; explained .venv vs uv.lock correctly |
| Core types, truthiness, `None` | 2 | 2026-11-25: explained falsy None/"" correctly (Q2 ✅); `-> None` partial |
| Lists/dicts/sets/tuples, comprehensions | 1 | 2026-11-26: wrote a near-correct comprehension from JS (Q3 🟡) |
| Functions: args, kwargs, keyword-only, defaults pitfalls | 2 | 2026-11-26: keyword-only ✅; *args/**kwargs 🔴 → 2026-12-04 quiz: tuple/dict ✅ |
| Modules, packages, imports | 0 | — |
| Exceptions: try/except/else/finally, custom exceptions | 2 | 2026-11-26: predicted collect-and-continue behaviour correctly and tested it with bad.txt (Q3 ✅) |
| Classes, OOP, dataclasses, dunder methods | 1 | 2026-11-26: introduced; `self` question 🔴 |
| Type hints, `Protocol`, generics basics | 1 | 2026-11-26: Protocol introduced; Q2 🟡 |
| Iterators, generators, `yield` | 0 | — |
| Decorators | 0 | — |
| Context managers (`with`) | 0 | — |
| File I/O with `pathlib` | 0 | — |
| `async`/`await`, asyncio basics | 1 | 2026-12-04: timing ✅, coroutine ✅ (copied wording); blocking trap 🔴 |
| Logging | 0 | — |
| Pytest: fixtures, parametrize, mocking | 0 | — |

### FastAPI and backend
| Concept | Level | Evidence / date |
|---|---|---|
| Routing, path/query/body params | 0 | — |
| Pydantic v2 models, validators | 0 | — |
| Dependency injection (`Depends`, `yield` deps) | 0 | — |
| Settings with pydantic-settings | 0 | — |
| Exception handlers, error format | 0 | — |
| SQLAlchemy 2 models, sessions, queries | 0 | — |
| Relationships, N+1, eager loading | 0 | — |
| Alembic migrations | 0 | — |
| Password hashing, JWT, RBAC | 0 | — |
| File uploads | 0 | — |
| Celery + Redis tasks | 0 | — |
| API testing (TestClient), DB test isolation | 0 | — |

### AI and RAG
| Concept | Level | Evidence / date |
|---|---|---|
| Text extraction (PDF/DOCX), cleaning | 0 | — |
| Chunking strategies | 0 | — |
| Embeddings and vector similarity | 0 | — |
| pgvector, HNSW indexes | 0 | — |
| Metadata filtering, hybrid search, RRF | 0 | — |
| Reranking (cross-encoder) | 0 | — |
| Context construction, prompting | 0 | — |
| Citations and hallucination mitigation | 0 | — |
| RAG evaluation (Recall@k, MRR, faithfulness) | 0 | — |

### Infrastructure
| Concept | Level | Evidence / date |
|---|---|---|
| Docker, Docker Compose | 0 | — |
| GitHub Actions CI | 0 | — |
| Deployment (AWS/VPS) | 0 | — |

---

## 2. Concepts I can independently implement

_None recorded yet. A concept appears here only at Level 3 or above, with evidence._

## 3. Topics requiring revision

> One-line answers for all of these: [`CHEATSHEET.md`](CHEATSHEET.md).

- `None` and return-type hints (Python has one `None`; functions without `return` return `None`)
- What `.venv` contains and how `uv.lock` rebuilds it
- `dict[key]` (KeyError) vs `dict.get(key)` (None)
- `str.partition()` always returns a 3-tuple; tuple unpacking
- `self` is passed automatically as the first argument of methods (TypeError if it is missing)
- Structural typing: `Protocol` vs TS `interface` vs Java `implements`
- `*args` is a tuple and `**kwargs` is a dict
- Comparing `None` with a number raises TypeError (JS returns false); guard with `is not None`
- Blocking vs non-blocking: why `time.sleep` (or any blocking call) inside `async def` freezes every task
- FastAPI `/docs`: the auto-generated interactive API docs (re-ask)
- `Depends` chain and `dependency_overrides` in tests
- Why the service layer has no FastAPI imports (reuse without HTTP, plain unit tests)
- Why migrations: versioned in Git, same schema everywhere, reversible
- Model changed without a migration → DB lacks the column → runtime SQL error (500); caught by `test_models_match_migrations` (`alembic check`)
- Request auth flow: header → `HTTPBearer` → `decode_token` (signature, expiry, type) → load user from DB → `is_active` → endpoint

## 4. Practical exercises

| Date | Phase | Exercise | Difficulty | Status | Notes |
|---|---|---|---|---|---|
| 2026-11-25 | 1 | Ex 1: `parse_resume()` → `Resume` dataclass (9 tests in `backend/tests/test_resume_parser.py`) | easy–medium | implemented by Claude | Learning mode changed: Claude writes, the developer answers questions. Questions pending |

Status values: assigned · attempted · completed · reviewed.

## 5. Interview questions

| Date | Topic | Question | Assessment (✅/🟡/🔴) | Follow-up |
|---|---|---|---|---|
| 2026-11-25 | Environment | Why commit `uv.lock` but not `.venv/`? | ✅ | — |
| 2026-11-25 | Environment | What happens if `.venv/` is deleted and `uv run` is run? | 🟡 | Missing: uv rebuilds `.venv` from `uv.lock` |
| 2026-11-25 | Types | What does `-> None` mean? | 🟡 | `None` is not `undefined`; it is like TS `: void`; hints are not enforced at runtime |

---

## 6. Session entries

### 2026-11-25 — Phase 0 — Setup
- **Topics studied:** None. This session created the instruction system and docs only.
- **Concepts introduced:** None.
- **Exercises:** None.
- **Next learning focus (Phase 1):** Python environment (venv/pyproject compared with node_modules/package.json), core types and truthiness, comprehensions, functions and their pitfalls.

### 2026-11-25 — Phase 1 — Environment and tooling
- **Topics studied:** uv, `.venv`, `pyproject.toml`, `uv.lock`, `[project.scripts]`, dev dependencies.
- **Understanding check:** Q1 ✅, Q2 🟡, Q3 🟡 (see the interview table).
- **Exercise assigned:** Ex 1, `parse_resume()`.

### 2026-11-25 — Learning mode changed
- The developer chose to learn by reading Claude's code and answering questions (limited time). Claude implemented Ex 1 and explained it. The evidence scale Level 2 is now "Understands" (correct explanations/predictions).
- **Concepts introduced (Level 1):** dicts and `.get()`, `str.partition/strip/lower/split/splitlines`, sets, dataclasses + `default_factory`, falsy values, `try/except` + `raise ... from`, private-by-convention `_functions`.
- **Questions asked:** Q1 `d[k]` vs `d.get(k)` 🟡 (missed KeyError); Q2 why `if not name` covers None and "" ✅; Q3 `str.partition()` output 🔴.

### 2026-11-26 — Phase 1 — Classes, Protocol, pathlib
- **Concepts introduced (Level 1):** `class`, `__init__`, `self`; `typing.Protocol` (structural interface, like a TS `interface`); `@dataclass(frozen=True)`; `pathlib.Path` (`/`, `glob`, `read_text`, `is_dir`, `parents`); the pytest `tmp_path` fixture; collect-errors-and-continue batch processing.
- **Questions asked:** Q1 method without `self` → 🔴 (answered FileNotFoundError; actual: TypeError "takes 0 positional arguments but 1 was given"). Q2 why InMemoryResumeSource fits the Protocol → 🟡 ("because of interface"; missing: structural typing, matching method shape, no `implements`, checked only by type checkers). Q3 bad file in the batch → ✅ (no crash, error recorded). The developer tested it with an empty `bad.txt`.

### 2026-11-26 — Phase 1 — Functions in depth + comprehensions
- **Concepts introduced (Level 1):** keyword-only args (bare `*`), `*args`, `**kwargs`, `**dict` unpacking, list/set comprehensions, generator expressions (including nested `for ... for ...`), `collections.Counter`, `Iterable` type hints, `set.issubset`, extracting a shared helper for reuse.
- **Questions asked:** Q1 bare `*` → ✅. Q2 `*args`/`**kwargs` values → 🔴 (didn't know; answer: `args=(1, 2)` tuple, `kwargs={'name': 'Asha'}` dict). Q3 JS filter/map → comprehension → 🟡 (right structure; missing `[]`, typo `r*`, `>=` vs `>`; did not guard `None` — `None > 2` raises TypeError in Python, unlike JS).

### 2026-11-30 — Phase 1 — Intro to async/await
- **Concepts introduced (Level 1):** `async def`/`await`, coroutine objects (calling without `await` doesn't run the function), `asyncio.gather` (≈ `Promise.all`), `asyncio.run` (starting the event loop explicitly), the blocking-call trap (`time.sleep` vs `asyncio.sleep`), `asyncio.to_thread`, `if __name__ == "__main__"`, the `type` alias statement (3.12).
- **Questions asked:** Q1 coroutine without `await` → ✅ (correct, but repeated the explanation's wording, so re-check in the phase quiz in their own words). Q2 why `time.sleep` broke concurrency → 🔴 (described what sleep does; missing: `time.sleep` blocks the whole event loop/thread so no other task can run, while `await asyncio.sleep` hands control back). Q3 4 × 1s calls: sequential ≈ 4s, concurrent ≈ 1s → ✅.

### 2026-12-04 — Phase 1 review quiz
| # | Topic | Result | Correct answer (for revision) |
|---|---|---|---|
| 1 | `get_user()` vs `await get_user()` | 🔴 | Without `await` you get a coroutine object and nothing runs. `await` runs it and gives back the user. |
| 2 | Blocking 3s PDF call in an `async def` endpoint, 10 users | 🔴 | It blocks the event loop, so requests are served one after another (the last waits ~30s). Fix: `def` endpoint (FastAPI runs it in a threadpool), `asyncio.to_thread`, or a Celery worker. Adding `await` alone doesn't help: the library isn't awaitable. |
| 3 | `d["email"]` vs `d.get("email")` | 🔴 (forgot) | `KeyError` vs `None` |
| 4 | `*args` / `**kwargs` | ✅ | `args=("a", "b")`, `kwargs={"limit": 5}` |
| 5 | Method without `self` | 🔴 (forgot) | `TypeError: read_all() takes 0 positional arguments but 1 was given`, because Python passes the object automatically |

**Score: 1/5.** Answers given right after an explanation were mostly correct; recall days later was weak. This is normal, and it shows these topics need spaced repetition. Recall warm-ups were added to the `learning-mentor` skill (2 questions at each session start).

### 2026-12-04 — Phase 2 — FastAPI basics
- **Concepts introduced (Level 1):** FastAPI app vs Express app, `APIRouter` + `include_router(prefix=...)`, route decorators (`@router.get`), returning objects instead of `res.json()`, Pydantic `BaseModel` response models, `Literal`, uvicorn (ASGI server) and `--reload`, automatic `/docs` (OpenAPI), `TestClient`, application vs package layout.
- **Warm-up:** skipped (the Phase 1 quiz was given minutes earlier). Starts next session.
- **Questions asked:** Q1 return instead of `res.json()` → ✅ (copied wording). Q2 where `/api/v1` comes from → ✅ (own words). Q3 where to see and test all endpoints → 🟡 (question unclear to the developer; answer: `/docs`, auto-generated, nothing to write). Re-ask Q3 in a warm-up.

### 2026-12-04 — Phase 2 — Step 3: CRUD, Pydantic validation
- **Warm-up asked:** (1) `d["k"]` vs `d.get("k")`; (2) the error when a method lacks `self`. **Not answered** (skipped), so they carry over to the next warm-up.
- **Concepts introduced (Level 1):** request body / path / query parameters, status codes (201/204/404/422), Pydantic `Field` constraints, `ConfigDict(str_strip_whitespace=True)`, `StrEnum`, `model_validator`, `model_dump(exclude_unset=True)` for PATCH, `model_validate`, layered design (router → service → repository), domain exceptions → `HTTPException`, `monkeypatch` + `autouse` fixtures, `def` vs `async def` endpoints (threadpool).
- **Questions asked:** Q1 how FastAPI picks path vs body → ✅ (own words). Q2 why `exclude_unset=True` → 🟡 (purpose right; missing: unsent fields would become None and wipe or invalidate data). Q3 why the service raises domain errors, not HTTP 404 → 🟡 ("clean code"; missing: the service must work without HTTP, e.g. from Celery workers).

### 2026-12-04 — Phase 2 — Step 4: Depends
- **Warm-up asked (carried over):** (1) `d["k"]` vs `d.get("k")`; (2) the error when a method lacks `self`. **Skipped again** (second time); carried over.
- **Concepts introduced (Level 1):** `Depends()`, dependency chains, `Annotated[T, Depends(fn)]` aliases, `app.dependency_overrides` for tests, `yield` fixtures (setup/teardown), testing the service without HTTP.
- **Questions asked:** Q1 who calls `get_job_service` → 🟡 (FastAPI via `JobServiceDep`; missed the repository dependency first). Q2 what `dependency_overrides` does → 🔴. Q3 why service tests need no HTTP → 🔴.
- **Observation:** "why" questions are getting harder and warm-ups were skipped twice; Steps 3–4 introduced many concepts at once. The developer was offered a pace change (A slower / B one-sentence summaries / C same). Choice pending.

### 2026-12-08 — Phase 2 — Step 5: errors, settings, logging
- **Pace changed to B** ("slightly faster"): a whole step per session, with an "In one sentence:" summary for each idea.
- **Warm-up asked (carried over, third time):** skipped again, so it was folded into the Phase 2 quiz.
- **Concepts introduced (Level 1):** exception handlers (`add_exception_handler`), a custom exception hierarchy (class attributes on `AppError`), `pydantic-settings` `BaseSettings` + env prefix + `.env`, `@lru_cache`, `logging.getLogger(__name__)` + `logger.exception`, HTTP middleware (`@app.middleware("http")`, `call_next`), the pytest `caplog` and `monkeypatch.setenv` fixtures.
- **Questions asked:** Q1 why try/except left the router → ✅ (own words). Q2 why a generic 500 message → ✅ (added: security, no leaked internals). Q3 middleware in one sentence → ✅ (refined: runs before and after the endpoint). Best set so far; pace B appears to help.
- Also explained: `isinstance` ≈ `instanceof` / a TS type guard.

### 2026-12-08 — Phase 2 review quiz
| # | Topic | Result | Correct answer (for revision) |
|---|---|---|---|
| 1 | `d["k"]` vs `d.get("k")` | skipped (4th time) | `KeyError` vs `None` |
| 2 | Method without `self` | skipped (4th time) | `TypeError: ... takes 0 positional arguments but 1 was given` |
| 3 | Blocking PDF library: `async def` or `def`? | 🟡 | `def` is right. Missing the why: FastAPI runs `def` endpoints in a threadpool, so the blocking call doesn't freeze the event loop for other users |
| 4 | `Depends()` in one sentence | 🟡 | FastAPI calls the dependency function and passes its result (e.g. the service) into the endpoint. (The developer answered with its effect: "removed the global service") |
| 5 | Why `exclude_unset=True` in PATCH | 🔴 (forgot) | So only the sent fields change; otherwise unsent fields become `None` and wipe data |

**Phase 2 summary:** questions right after an explanation were mostly ✅ (Step 5: 3/3), but recall at quiz time was weak (0 ✅, 2 🟡). Q1/Q2 have been skipped 4 times. Offered: a one-page cheat sheet of the revision topics.

### 2026-12-08 — Phase 3 — Step 1: database setup
- **Decisions explained:** where PostgreSQL runs (TD-017), sync vs async (TD-018; the developer chose async).
- **Concepts introduced (Level 1):** ORM model vs Pydantic schema, `DeclarativeBase`, `Mapped[...]` + `mapped_column`, nullable via `| None`, `server_default` vs `default`, CHECK constraints, naming conventions, `AsyncEngine` / `AsyncSession` / `async_sessionmaker`, `async with`, `yield` dependency for the DB session, Alembic (`revision --autogenerate`, `upgrade`, `downgrade`, `check`), reading generated migrations, a separate test database, `@pytest.mark.anyio`, `IntegrityError`, the 503 health status.
- **Questions asked:** Q1 model vs schema → ✅. Q2 why migrations → 🟡 (said: easier, fewer syntax errors; missing: versioned in Git, identical schema on every machine/test/prod, downgrade, history). Q3 why a separate test DB → ✅.
- **Cheat sheet:** requested for the end of the session → `docs/CHEATSHEET.md`.

### 2026-12-08 — Phase 3 — Step 2: jobs on PostgreSQL
- **Warm-up asked:** (1) `d["k"]` vs `d.get("k")` (cheat sheet #1); (2) blocking code inside `async def` (#13). Skipped again (4th time) → carried into the Phase 3 quiz.
- **Concepts introduced (Level 1):** async repository with `AsyncSession` (`get`, `scalars(select(...))`, `where`, `ilike`, `order_by`, `delete`), add/commit/refresh, service-owned commit (unit of work), ORM → Pydantic with `from_attributes=True`, `setattr` for partial updates, test isolation with TRUNCATE fixtures, why a sync `def` stays sync when it does no I/O (the IDE warning on `async def add`).
- **Answers (2026-12-10):** Q1 (state after `add`, before `commit`) ✅ nothing in the DB yet, only staged in memory. Q2 (why `refresh`) ⚠️ mixed up with commit ("decide when to save"); correct: refresh re-reads DB-set values (`created_at`, `updated_at`, server defaults); without it `updated_at` would be stale after PATCH. Q3 (no `clean_db`) ✅ idea right (leftover rows leak between tests); no concrete test named (e.g. a list test expecting exactly 2 jobs would see extra rows).
- **Revisit:** commit vs refresh (cheat sheet #25); warm-up recall #1 and #13.

### 2026-12-10 — Phase 3 — Step 3: users + JWT login
- **Preference:** "In one sentence:" lines now in Hinglish.
- **Decisions by the developer:** pwdlib + Argon2; PyJWT.
- **Concepts introduced (Level 1):** password hashing vs encryption, salt, Argon2 (slow on purpose), `asyncio.to_thread` for CPU-bound work in async code, dummy-hash timing defence, user-enumeration-safe error messages, JWT structure (header.payload.signature, claims `sub`/`exp`/`type`), access vs refresh tokens, `SecretStr`, `EmailStr`, `HTTPBearer`, `get_current_user` dependency, response model filtering (`UserRead` hides the hash), 409 on UNIQUE race via `IntegrityError`.
- **Answers (2026-12-10):** Q1 (hash vs encrypt) ✅ one-way idea right; missing: encrypted passwords can be decrypted by anyone who also steals the key (usually on the same server). Q2 (same 401 message) ⚠️ restated *what* (either could be wrong) but not *why*: prevent user enumeration (attacker learns which emails have accounts). Q3 (stolen access token) ✅ usable until expiry (≤15 min); missing: a JWT can't be cancelled because the server doesn't store it, so a short life limits the damage.
- **Revisit:** user enumeration; why JWTs can't be revoked without extra storage (Redis `jti`, TD-025).

### 2026-12-10 — Phase 3 — Step 4: RBAC
- **Concepts introduced (Level 1):** 401 vs 403, dependency factory + closure (`require_roles`), router-level dependencies, FastAPI caching a dependency once per request, role check (dependency) vs ownership check (service), `ForeignKey(ondelete="RESTRICT")`, migrations on tables with existing rows (NOT NULL needs a value), pagination with `offset`/`limit` + `COUNT(*)`, `getpass` for secrets in CLI scripts, `python -m scripts.x`.
- **Answers (2026-12-10):** Q1 (viewer DELETE) ✅ 403; missing *which code*: the `RecruiterOrAdmin` dependency (`require_roles`) stops it before the endpoint/service runs. Q2 (ownership in service) ✅ the job must be loaded from the DB first. Q3 (`created_by` from token) ⚠️ vague ("nobody creates jobs on own"); the point: a client could otherwise create a job in someone else's name (impersonation) and the audit trail/ownership rights would be wrong.
- **Revisit:** "never trust client-sent identity" (cheat sheet #30 area); naming the code that enforces a rule.

### 2026-12-14 — Phase 3 review quiz
Phase 3 deliverables verified first: PR #14 merged (a90bb04); `uv run pytest -q` → 118 passed; ruff clean; `alembic current` = head `7eb8f5e2fb3f`; `alembic check` → no new operations.

| # | Topic | Result | Correct answer (for revision) |
|---|---|---|---|
| 1 | `d["k"]` vs `d.get("k")` | skipped (5th time) | `KeyError` vs `None` |
| 2 | `time.sleep` inside `async def` | skipped (5th time) | Freezes the event loop for every user; fix with `await asyncio.sleep`, plain `def` (threadpool), or `asyncio.to_thread` |
| 3 | Model changed, no migration | 🔴 (forgot) | The DB table lacks the column → queries fail at runtime (500). `test_models_match_migrations` (`alembic check`) catches it |
| 4 | `add` / `commit` / `refresh` | ✅ | add = stage, commit = INSERT/UPDATE saved, refresh = re-read DB-set values. Improved since Step 2 (commit vs refresh was mixed up) |
| 5 | What happens before the endpoint with a Bearer token | 🟡 vague | `get_current_user`: `HTTPBearer` reads header → `decode_token` checks signature, expiry, `type=access` → load user by `sub` → `is_active` → endpoint (401/403 otherwise). All logged-in users see all jobs (no per-user filtering on reads) |
| 6 | Deactivated user with a still-valid token | ✅ | Blocked: every request reloads the user and checks `is_active` → 403 `USER_INACTIVE` |

**Phase 3 summary:** 2 ✅, 1 🟡, 1 🔴, 2 skipped. Concepts revisited during a step stick (Q4 improved after the Step 2 correction); flows spanning several files (Q5) and tooling safety nets (Q3) are weak. W1/W2 skipped 5 times → asked again at the start of Phase 4 Step 1.

### 2026-12-14 — Phase 4 — Step 1: synthetic dataset + extraction
- **Warm-up (6th time, answered 2026-12-15):** W1 ✅ `KeyError: 'email'` vs `None`: first time answered, correct. W2 not answered separately; its idea appeared in Q2 (heavy work blocks the loop) → 🟡. Missing: every other user's request waits the full 2 s because one thread runs the loop.
- **Concepts introduced (Level 1):** `with` context managers for files/documents, dispatch by file extension (`Path.suffix.lower()`), PDF text layer vs scanned images (no OCR), `get_text(sort=True)` reading order, DOCX = zip of XML (why a broken file raises `BadZipFile`), paragraphs vs tables (`iter_inner_content`), Unicode NFKC normalisation (ligatures), `re.sub` for blank lines, limits as protection (max pages), HTTP 415, error class hierarchy (`NoTextFoundError` ⊂ `ExtractionError` ⊂ `AppError`), `tmp_path` fixture, `pytest.mark.parametrize(ids=...)`, filtering upstream warnings narrowly, dependency weight + licence review (AGPL).
- **Answers (2026-12-15):** Q1 scanned PDF ✅ (`NoTextFoundError`, no text layer). Q2 plain `def` ✅ (heavy sync work would block the event loop; Celery workers later). Q3 20-page limit 🟡 ("irregular space accumulation"): the point is protecting the worker's CPU, memory and time from huge or malicious files (a resume is 1–3 pages), i.e. a cheap denial-of-service guard.
- **Revisit:** limits as a security control (pages, file size, file count).

### 2026-12-15 — Phase 4 — Step 2: parsing
- **Concepts introduced (Level 1):** regex basics (`re.compile`, groups `(?P<name>...)`, `search` vs `match` vs `fullmatch`, `re.sub`, flags), lookup tables (synonym dict → reverse dict comprehension), `@dataclass` + `field(default_factory=list)` (Phase 1 recall), `@property`, `dict.setdefault`, injecting `today` for testable time, interval merging (overlapping jobs), warnings instead of exceptions for partial data, privacy by not storing header lines, `next(...)` over a generator.
- **Questions asked:** 3 on Step 2.
- **Answers (2026-12-15):** Q1 hyphen join 🟡 ("dates are needed to judge experience"): right reason; the mechanism is that the join only happens when both sides are letters, so `pipe-\nlines` joins but `2019-\n2021` stays a range. Q2 Vikram 9.0 🔴 ("rounding"): not rounding. 2018–2021 (48 months) + 2021–Dec 2026 (72 months) = 120 = 10.0 if added blindly, but both include 2021; merging the overlap gives one range Jan 2018–Dec 2026 = 108 months = 9.0. Q3 injected `today` ✅: the test always sees the same "now", so results don't change next year.
- **Revisit:** interval merging (overlapping ranges) — ask again in the Phase 4 quiz.
