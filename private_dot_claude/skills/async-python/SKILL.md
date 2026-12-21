---
name: async-python
description: Async Python conventions and footguns, covering asyncio.TaskGroup over gather, event-loop-bound primitives, offloading blocking work to threads or processes, cancellation across the thread boundary, and dedicated executors. Use when writing or reviewing async def, await, asyncio.to_thread, run_in_executor, create_task, async generators, or diagnosing a stalled event loop, a "bound to a different event loop" error, or latency that only appears under load.
---

# Python async

## Concurrency

Use `asyncio.TaskGroup`, never `asyncio.gather`.
Do not share one session or connection object across concurrent branches.

Wrap fire-and-forget tasks in a helper that holds a strong reference, enforces a
timeout, and logs uncaught exceptions.
Use a raw `asyncio.create_task` only when the result is awaited or the caller manages
cancellation.

Close async generators backed by paginators.

## Event-loop-bound primitives

Never declare an `asyncio.Semaphore`, `Lock`, or `Event` at module level.
Build them inside the running loop.

A per-key map of locks (one per entity id) has the same trap.
Key the cache by `(name, id(running_loop))`, or rebuild it per loop.

## When to be async at all

Write new I/O code async-first. Keep pure helpers and transforms sync.

An `async def` with no `await` is a bug.
Make the body async or drop the `async`.
The exceptions are an async generator and an adapter conforming to an awaitable
signature.

Do not fake async: no `async def handler(...): await asyncio.to_thread(sync_body, ...)`,
and no `async def` wrapper over a sync query layer.

Never call `asyncio.run(...)` inside a sync handler.

## Offloading blocking work

Reserve `asyncio.to_thread` for sync HTTP libraries, CPU-bound math, file I/O, and
third-party SDKs with no async path.

Do not use asyncio's default executor.
Own a small dedicated pool with a chosen width.

Measure before assuming a thread is a real offload.
A process pool is warranted only when the hot work is pure Python.

Run GIL-holding libraries (fitz/PyMuPDF) in a `ProcessPoolExecutor` via
`run_in_executor`.
The pool must be module-level, one per process, and the callable must be a top-level
function, not a closure.

## Cancellation

`asyncio.CancelledError` does not propagate into a thread spawned by
`asyncio.to_thread`.
Bridge it with a `threading.Event` the sync worker polls at safe exit points, set in
`except asyncio.CancelledError:` before re-raising.

Always re-raise `CancelledError`.

A custom cancellation exception must derive from something `except Exception` will not
catch (`concurrent.futures.CancelledError` derives from `Exception`).

Make cancellation raise, never merely end the iterator, so a truncated Parquet file is
not registered as a complete cache entry.

## Reviewing and testing

Flag any blocking call inline in an `async def`.

Guard these greppable invariants in tests (pattern: `tests/test_async_invariants.py` in
the beacon repo): no thread workers, no `asyncio.gather`, no module-level primitives, no
borrowing the default executor.

Assert concurrency with a barrier that times out, not a wall-clock threshold.
Confirm a new guard fails when its invariant is broken.
