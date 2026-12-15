# HireSense AI — Python & FastAPI cheat sheet

> Your revision topics, one line each. Glance at this before every session.
> Maintained by Claude from `LEARNING_LOG.md` → *Topics requiring revision*. Last updated: 2026-12-08.

## Python basics

**1. `d["key"]` vs `d.get("key")`**: `[]` **crashes** if the key is missing, `.get()` returns `None`.
```python
fields = {"name": "Asha"}
fields["email"]      # ❌ KeyError: 'email'       (JS: undefined, no crash)
fields.get("email")  # ✅ None
```

**2. `self`**: every method's first parameter; Python fills it in for you (JS `this` is automatic).
```python
class Source:
    def read_all(self): ...   # ✅
    def broken():  ...        # ❌ source.broken() → TypeError: takes 0 positional arguments but 1 was given
```

**3. `None`**: Python's only "nothing" (no `undefined`). A function without `return` returns `None`. `-> None` ≈ TS `: void`.

**4. Comparing `None` with a number crashes**: guard first.
```python
None > 2                                   # ❌ TypeError   (JS: null > 2 → false)
x is not None and x > 2                    # ✅
```

**5. Falsy values**: `None`, `""`, `0`, `[]`, `{}` are all false → `if not name:` catches missing *and* empty.

**6. `*args` / `**kwargs`**: one star = tuple of unnamed args, two stars = dict of named args.
```python
def f(*args, **kwargs): ...
f(1, 2, name="Asha")   # args = (1, 2)   kwargs = {"name": "Asha"}
```

**7. Keyword-only args**: everything after a bare `*` must be passed by name.
```python
def filter_resumes(resumes, *, min_experience=None): ...
filter_resumes(all, min_experience=3)   # ✅      filter_resumes(all, 3)  # ❌ TypeError
```

**8. `str.partition(":")`**: always returns 3 parts.
```python
"Skills: Go".partition(":")     # ('Skills', ':', ' Go')
"no colon".partition(":")       # ('no colon', '', '')
```

**9. `Protocol`**: TS `interface`. Matches by **shape** (has the right methods), no `implements`.

**10. `isinstance(x, Cls)`**: `x instanceof Cls`.

## Environment

**11. `.venv` vs `uv.lock`**: `.venv` = `node_modules` (never commit); `uv.lock` = `package-lock.json` (always commit). Delete `.venv` → `uv sync` rebuilds it from `uv.lock`.

## Async

**12. Calling without `await`**: you get a *coroutine* (a "not started" box); **nothing runs**.
```python
user = get_user()         # ❌ coroutine object, not a user   (JS: a Promise that already started)
user = await get_user()   # ✅ the actual user
```

**13. Blocking code inside `async def` freezes everyone.**
```python
time.sleep(1)                     # ❌ blocks the whole event loop
await asyncio.sleep(1)            # ✅ pauses only this task
await asyncio.to_thread(slow_fn)  # ✅ run blocking code in a thread
```
FastAPI rule: blocking library (no `await` possible) → plain `def` endpoint (FastAPI runs it in a thread).

**14. `asyncio.gather(a(), b())`** = `Promise.all([a(), b()])`.

## FastAPI

**15. Where parameters come from**: name in the path `{job_id}` → URL; Pydantic model → JSON body; simple type not in the path → `?query`.

**16. `Depends()`**: FastAPI calls the dependency function and **hands its result to your endpoint**.
```python
def create_job(data: JobCreate, service: JobServiceDep): ...   # FastAPI builds `service` for you
```

**17. `app.dependency_overrides[get_x] = lambda: fake`**: in tests, "whenever an endpoint asks for X, give it *this*" (like `jest.mock`, built in).

**18. Why services have no FastAPI imports**: so they work **without HTTP** (Celery workers, plain unit tests). The service raises `JobNotFoundError`; a central handler turns it into a 404.

**19. PATCH + `model_dump(exclude_unset=True)`**: only the fields the client **sent**. Without it, unsent fields become `None` and wipe data.

**20. `/docs`**: interactive API docs, generated automatically from routes + Pydantic models. Open `http://127.0.0.1:8000/docs`.

**21. Middleware**: code that runs **before and after** every request (`await call_next(request)` = Express `next()`).

## Database (Phase 3)

**22. Model vs schema**: `models.py` = what the **database** stores (SQLAlchemy); `schemas.py` = what the **API** accepts/returns (Pydantic).

**23. Migrations**: never change tables by hand. Why: the migration files live in Git, so **every machine gets the identical schema**, changes can be **undone**, and there is a **history**.
```bash
uv run alembic revision --autogenerate -m "add x"   # write a migration (then READ it)
uv run alembic upgrade head                         # apply
uv run alembic downgrade -1                         # undo the last one
```

**24. One `AsyncSession` per request**, opened and closed by the `get_db_session` dependency (`async with` = open now, close automatically).

**25. Saving with a session**: `add` stages, `commit` saves, `refresh` reloads what the database set.
```python
session.add(job)              # staged in memory, no SQL yet (so it's a plain def)
await session.commit()        # INSERT/UPDATE sent and saved (like a transaction COMMIT)
await session.refresh(job)    # re-read created_at / updated_at that PostgreSQL filled in
```

**26. `async def` or `def`?** Does the function `await` something (DB, HTTP)? → `async def`. Nothing to await (or a blocking library)? → plain `def`.

**27. Password hashing**: never store the password, only a slow salted hash.
```python
hashed = hash_password("my-pass")          # "$argon2id$..." (different every call: random salt)
verify_password("my-pass", hashed)         # True / False; you never "decrypt" a hash
await asyncio.to_thread(hash_password, p)  # slow CPU work → run off the event loop (#13)
```

**28. JWT access vs refresh**: access = short-lived pass for every request; refresh = long-lived, only to get a new access token.
```python
token = create_token(user.id, "access")    # header.payload.signature, signed with JWT_SECRET
user_id = decode_token(token, "access")    # checks signature + expiry + type, else 401
# request header: Authorization: Bearer <access_token>
```

**29. 401 vs 403**: 401 = "who are you?" (no/invalid token). 403 = "I know you, but no" (wrong role or not the owner).

**30. Role check with a dependency factory** (like Express `requireRole("admin")` middleware):
```python
def require_roles(*allowed):
    async def check_role(user: CurrentUser) -> User:   # inner function remembers `allowed`
        if user.role not in allowed:
            raise ForbiddenError()                     # 403
        return user
    return check_role

AdminUser = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
router = APIRouter(dependencies=[Depends(get_current_user)])   # protects EVERY route in it
```
Role = dependency (who may call this endpoint). Ownership = service (is THIS job yours?).

**31. `with` = open, use, always close** (like `try { ... } finally { file.close() }` in JS):
```python
with pymupdf.open(path) as document:      # closed automatically, even if an error happens
    text = "\n".join(page.get_text("text", sort=True) for page in document)
```

**32. PDF has text, or only a picture of text?** `extract_text` returns "" for scanned PDFs (no text layer) → `NoTextFoundError`. Reading text from images needs OCR (not supported).

**33. Exception hierarchy:** `except ExtractionError` also catches `NoTextFoundError` and `UnsupportedFileTypeError` (subclasses), like `instanceof` with class inheritance in JS.

**34. Regex in 4 lines** (same idea as JS `/.../`):
```python
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")   # compile once, reuse
m = EMAIL_RE.search(text)          # first match anywhere (None if not found); .match = only at start
m.group(0)                         # the matched text;  (?P<title>...) + m["title"] = named group
re.sub(r"\n{3,}", "\n\n", text)    # replace (like text.replace(/\n{3,}/g, "\n\n"))
```

**35. Make time testable:** pass `today` in (`parse_profile(text, today=date(2026, 12, 15))`) instead of calling `date.today()` deep inside: tests stay correct next year.

**36. Overlapping jobs:** sort the date ranges, merge the ones that overlap, then add up, so a year in two jobs counts once.
