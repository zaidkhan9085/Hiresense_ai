"""Async basics (Phase 1): waiting for many slow things at the same time.

Later, HireSense waits on slow I/O: the database, Redis, the Gemini API. Async lets one
process wait on many of those at once instead of one after another.

Run the demo:  uv run python -m backend.async_loading
"""

import asyncio
import time
from collections.abc import Awaitable, Callable

from backend.resume_parser import Resume, parse_resume
from backend.resume_source import RawResume

# A "fetcher" is any async function that takes a source id and returns a RawResume.
type Fetcher = Callable[[str], Awaitable[RawResume]]


async def parse_all_sequential(source_ids: list[str], fetch: Fetcher) -> list[Resume]:
    """Fetch one, wait, then the next. Total time is roughly the sum of all waits."""
    resumes: list[Resume] = []
    for source_id in source_ids:
        raw = await fetch(source_id)  # pause here until this one fetch finishes
        resumes.append(parse_resume(raw.text))
    return resumes


async def parse_all_concurrent(source_ids: list[str], fetch: Fetcher) -> list[Resume]:
    """Start every fetch, then wait for all. Total time is roughly the single longest wait."""
    raws = await asyncio.gather(*(fetch(source_id) for source_id in source_ids))  # = Promise.all
    return [parse_resume(raw.text) for raw in raws]  # gather keeps the input order


# --- Demo -------------------------------------------------------------------------------------

DEMO_DELAY_SECONDS = 0.5


async def _fake_fetch(source_id: str) -> RawResume:
    """Pretend to call a slow API. asyncio.sleep is non-blocking: other tasks run meanwhile."""
    await asyncio.sleep(DEMO_DELAY_SECONDS)
    return RawResume(source_id, f"Name: Candidate {source_id}")


async def _demo() -> None:
    ids = ["1", "2", "3", "4"]
    for label, parse_all in [
        ("sequential", parse_all_sequential),
        ("concurrent", parse_all_concurrent),
    ]:
        start = time.perf_counter()
        resumes = await parse_all(ids, _fake_fetch)
        print(f"{label}: {len(resumes)} resumes in {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":  # True only when run directly, not when imported
    asyncio.run(_demo())  # starts the event loop; Node starts one for you automatically
