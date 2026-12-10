# API_SPECIFICATION — HireSense AI

> Implemented so far: `GET /api/v1/health` (2026-12-04). Everything else is PLANNED.
> Status legend: 📝 Planned · 🚧 In progress · ✅ Implemented (with the phase and test file). Update the status when an endpoint is built.

## 1. Conventions

- Base path: `/api/v1`. JSON in and out (multipart for uploads).
- Auth: `Authorization: Bearer <access_token>` on every endpoint except health and auth login/register/refresh.
- IDs are UUIDs. Timestamps are ISO-8601 UTC.
- Pagination (list endpoints): `?page=1&page_size=20` (max 100) → `{ "items": [...], "total": n, "page": 1, "page_size": 20 }`.
- Status codes: 200 OK · 201 Created · 202 Accepted (async processing) · 204 No Content · 400/422 validation · 401 unauthenticated · 403 forbidden · 404 not found · 409 conflict (e.g. duplicate resume) · 413 payload too large · 429 rate limited · 500.
- **Standard error body:**
  ```json
  { "error": { "code": "CANDIDATE_NOT_FOUND", "message": "Candidate not found", "details": null } }
  ```

## 2. Roles (RBAC)

| Role | Permissions |
|---|---|
| `admin` | everything, including user management |
| `recruiter` | manage their jobs, upload resumes, view and search candidates, run matching and RAG |
| `viewer` | read-only: candidates, jobs, matches, analytics |

## 3. Endpoints

### Health
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| ✅ | GET | `/health` | none | 2 | `{status: "ok"|"degraded", version, database: "ok"|"unavailable"}`; 503 when the DB is down (2026-12-08). A Redis check comes in Phase 4. Code: `app/modules/health/router.py`; tests: `tests/test_health.py` |

### Auth
| Status | Method | Path | Auth | Phase | Request → Response |
|---|---|---|---|---|---|
| ✅ | POST | `/auth/register` | none (open in dev, TD-026) | 3 | `{email, password (8–128), full_name}` → 201 `UserRead` (role always `recruiter`); 409 `EMAIL_ALREADY_REGISTERED`; 422 |
| ✅ | POST | `/auth/login` | none | 3 | `{email, password}` → `{access_token, refresh_token, token_type: "bearer"}`; 401 `INVALID_CREDENTIALS` (same for unknown email and wrong password); 403 `USER_INACTIVE` |
| ✅ | POST | `/auth/refresh` | refresh token (in body) | 3 | `{refresh_token}` → `{access_token, token_type}`; 401 `INVALID_TOKEN` (also for an access token) |
| ✅ | GET | `/auth/me` | any role | 3 | → `UserRead` (never includes the password hash); 401 `NOT_AUTHENTICATED` / `INVALID_TOKEN`; 403 `USER_INACTIVE` |

_✅ Auth (2026-12-10, Phase 3 Step 3): `Authorization: Bearer <access_token>`; tokens per TD-025. Code: `app/modules/auth/`, `app/core/security.py`; tests: `tests/test_auth_api.py`, `tests/test_security.py`._

### Users (admin)
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| ✅ | GET | `/users` | admin | 3 | `?page=1&page_size=20` (max 100) → `{items: UserRead[], total, page, page_size}` |
| ✅ | PATCH | `/users/{user_id}` | admin | 3 | `{role?, is_active?}` (null rejected) → `UserRead`; 404 `USER_NOT_FOUND`; 409 `CANNOT_CHANGE_OWN_ACCOUNT` |

_✅ Users admin (2026-12-10, Phase 3 Step 4). First admin: `uv run python -m scripts.create_admin`. Code: `app/modules/users/`; tests: `tests/test_users_api.py`._

### Job descriptions
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| ✅ | POST | `/job-descriptions` | recruiter, admin | 2 (memory) / 3 (DB) | `JobCreate` → 201 `JobRead` (`created_by` = caller) |
| ✅ | GET | `/job-descriptions` | any | 2/3 | filters: status, q |
| ✅ | GET | `/job-descriptions/{job_id}` | any | 2/3 | |
| ✅ | PATCH | `/job-descriptions/{job_id}` | owner recruiter, admin | 2/3 | `JobUpdate`; 403 `FORBIDDEN` for others |
| ✅ | DELETE | `/job-descriptions/{job_id}` | owner recruiter, admin | 2/3 | 204; 403 `FORBIDDEN` for others |

_✅ Job descriptions (2026-12-10): stored in PostgreSQL, every endpoint needs a token (401), writes need recruiter/admin (403), and PATCH/DELETE need ownership unless admin (403). Remaining: pagination. Code: `app/modules/jobs/`; tests: `tests/test_jobs_api.py`, `tests/test_jobs_service.py`._

### Resumes
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | POST | `/resumes` | recruiter, admin | 4 | multipart `file` (PDF/DOCX, max ~5 MB) → 202 `{resume_id, status}`; 409 on a duplicate checksum |
| 📝 | POST | `/resumes/bulk` | recruiter, admin | 4 | multipart `files[]` (max ~50) → 202 `{batch_id, resumes:[{resume_id, filename, status}]}` |
| 📝 | GET | `/resumes/{resume_id}` | any | 4 | metadata + status + error_message |
| 📝 | GET | `/resumes/batches/{batch_id}` | any | 4 | batch progress counts |
| 📝 | GET | `/resumes` | any | 4 | filters: status, batch_id |
| 📝 | DELETE | `/resumes/{resume_id}` | recruiter, admin | 4 | deletes the file, the row and the chunks |

### Candidates
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | GET | `/candidates` | any | 4 | filters: skills, min/max experience, location, q; paginated |
| 📝 | GET | `/candidates/{candidate_id}` | any | 4 | profile + skills + experience + education + resumes |
| 📝 | PATCH | `/candidates/{candidate_id}` | recruiter, admin | 4 | correct parsed fields |
| 📝 | DELETE | `/candidates/{candidate_id}` | admin | 4 | cascades |
| 📝 | POST | `/candidates/compare` | any | 6 | `{candidate_ids:[2–5], job_id?}` → side-by-side skills, experience, scores, cited evidence |

### Search
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | POST | `/search/candidates` | any | 5 (semantic) / 6 (hybrid) | `{query, filters?, top_k?, mode: "semantic"\|"hybrid"}` → ranked candidates with `score` and `matched_chunks[]` |

### Matching
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | POST | `/job-descriptions/{job_id}/matches` | recruiter, admin | 6 | runs matching (sync for small sets, 202 for large ones) |
| 📝 | GET | `/job-descriptions/{job_id}/matches` | any | 6 | ranked list; each item has `overall_score`, the component scores and a summary explanation |
| 📝 | GET | `/job-descriptions/{job_id}/matches/{candidate_id}` | any | 6 | full explanation: matched/missing skills, evidence chunks |

_Responses include the disclaimer field `"decision_support_only": true`._

### RAG Q&A
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | POST | `/rag/ask` | any | 5 | `{question, candidate_ids?, job_id?, top_k?}` → `{answer, citations:[{chunk_id, resume_id, candidate_id, section, snippet}], retrieved_chunks:[...], model, latency_ms}`; when the context is insufficient, the answer says "not found in the provided resumes" |

### Analytics
| Status | Method | Path | Auth | Phase | Notes |
|---|---|---|---|---|---|
| 📝 | GET | `/analytics/overview` | any | 6 | counts: candidates, resumes by status, open jobs, matches |
| 📝 | GET | `/analytics/skills` | any | 6 | top skills in the pool; skill gaps against open jobs |
| 📝 | GET | `/analytics/pipeline` | any | 6 | upload/processing throughput and failure rates over time |

## 4. Non-functional requirements

- Upload limits (size, count, MIME) are configurable through settings.
- Rate limiting on auth and RAG endpoints (Phase 8).
- No PII in logs. LLM calls use synthetic data only during development.

## 5. Error codes (implemented 2026-12-08, `app/core/errors.py`)

| HTTP | `code` | When |
|---|---|---|
| 422 | `VALIDATION_ERROR` | The request body, path or query failed Pydantic validation. `details` = list of `{loc, msg, type}`; the input is never echoed |
| 404 / 405 / … | `NOT_FOUND`, `METHOD_NOT_ALLOWED`, … | Framework errors (unknown route, wrong method): the HTTP status name |
| 404 | `JOB_NOT_FOUND` | The job description id doesn't exist. `details.job_id` |
| 422 | `INVALID_JOB` | A PATCH would leave the job breaking a rule (e.g. min > max experience) |
| 500 | `INTERNAL_ERROR` | An unexpected bug. Generic message; the traceback is logged server-side only |

New domain errors subclass `AppError` (`app/core/exceptions.py`) with their own `status_code`, `code` and `message`; no handler changes are needed.
