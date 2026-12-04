"""Async tests run through asyncio.run(), so no extra pytest plugin is needed yet.

Each fake fetch waits DELAY seconds; 4 fetches make timing differences easy to see.
"""

import asyncio
import inspect
import time

from backend.async_loading import parse_all_concurrent, parse_all_sequential
from backend.resume_source import RawResume

DELAY = 0.1
IDS = ["a", "b", "c", "d"]  # sequential ≈ 0.4s, concurrent ≈ 0.1s


async def non_blocking_fetch(source_id: str) -> RawResume:
    await asyncio.sleep(DELAY)  # gives control back to the event loop while waiting
    return RawResume(source_id, f"Name: {source_id}")


async def blocking_fetch(source_id: str) -> RawResume:
    time.sleep(DELAY)  # WRONG inside async: freezes the whole event loop
    return RawResume(source_id, f"Name: {source_id}")


async def offloaded_blocking_fetch(source_id: str) -> RawResume:
    await asyncio.to_thread(time.sleep, DELAY)  # FIX: run blocking code in a worker thread
    return RawResume(source_id, f"Name: {source_id}")


def timed(coroutine) -> tuple[list, float]:
    start = time.perf_counter()
    result = asyncio.run(coroutine)
    return result, time.perf_counter() - start


def test_calling_async_function_without_await_does_not_run_it():
    coroutine = non_blocking_fetch("x")  # like calling a JS async fn: you get a "promise"
    assert inspect.iscoroutine(coroutine)
    coroutine.close()  # tidy up the never-awaited coroutine (avoids a warning)


def test_sequential_and_concurrent_give_same_results_in_same_order():
    sequential, _ = timed(parse_all_sequential(IDS, non_blocking_fetch))
    concurrent, _ = timed(parse_all_concurrent(IDS, non_blocking_fetch))
    assert [r.name for r in sequential] == [r.name for r in concurrent] == IDS


def test_concurrent_is_faster_than_sequential():
    _, sequential_time = timed(parse_all_sequential(IDS, non_blocking_fetch))
    _, concurrent_time = timed(parse_all_concurrent(IDS, non_blocking_fetch))
    assert sequential_time >= DELAY * len(IDS)
    assert concurrent_time < DELAY * 2


def test_blocking_call_inside_async_destroys_concurrency():
    _, elapsed = timed(parse_all_concurrent(IDS, blocking_fetch))
    assert elapsed >= DELAY * len(IDS)  # no faster than sequential


def test_to_thread_restores_concurrency_for_blocking_code():
    _, elapsed = timed(parse_all_concurrent(IDS, offloaded_blocking_fetch))
    assert elapsed < DELAY * 2
