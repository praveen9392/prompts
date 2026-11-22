# Exception Handling Reference

Contents: [Mental model](#mental-model) · [Rules EX-1 to EX-20](#rules) · [Error hierarchy](#error-hierarchy) ·
[Translating at boundaries](#translating-at-boundaries) · [HTTP error responses](#http-error-responses-fastapi) ·
[Timeouts and retries](#timeouts-and-retries) · [Async and concurrency](#async-and-concurrency) ·
[Batch and partial failure](#batch-and-partial-failure) · [Anti-patterns](#anti-patterns) ·
[Good and bad code examples](#good-and-bad-code-examples)

## Mental model

An exception is a promise that "this operation could not do its job." Handle it only at a place that
can do something useful: retry, fall back, translate, report, or abort cleanly. Everywhere else,
let it propagate.

Ask in this order when you see `try`/`except`:

1. **Can I recover here in a way that is correct for the business?** Yes: handle the narrowest
   exception type, then continue.
2. **Do I add meaning by wrapping it?** (Layer boundary, extra context.) Yes: raise a new
   exception `from exc`.
3. **Am I at a process boundary** (HTTP handler, worker loop, CLI `main`, task entry point)? Yes:
   log once with traceback, convert to a response or exit code, keep the process healthy.
4. Otherwise: **do not catch it.**

## Rules

| ID | Rule |
|---|---|
| EX-1 | Never use bare `except:`. Never write `except Exception: pass`. If an exception is truly ignorable, use `contextlib.suppress(SpecificError)` and say why in a comment. |
| EX-2 | Catch the narrowest type. Keep the `try` body to the one or two lines that can raise it. Put success-path code in `else`, cleanup in `finally` or a context manager. |
| EX-3 | Log **or** raise, not both, at each layer. Log once, at the boundary that finally handles it. The only exception: when you swallow it, you must log it. |
| EX-4 | Preserve the cause: `raise DomainError("...") from exc`. Use `from None` only to deliberately hide noisy context you have already logged. |
| EX-5 | To re-raise the same exception, use bare `raise` (keeps the traceback), not `raise exc`. |
| EX-6 | Translate at layer boundaries. Repositories turn driver errors into domain errors. The API layer turns domain errors into HTTP responses. Do not leak `sqlalchemy`, `httpx`, or `boto3` exceptions across layers. |
| EX-7 | Use EAFP (try it, handle failure) where checking first is racy (files, locks, dict keys under concurrency). Use explicit checks (LBYL) for plain input validation. |
| EX-8 | Never swallow `KeyboardInterrupt`, `SystemExit`, or `asyncio.CancelledError` (these are `BaseException`). If you catch `CancelledError` to clean up, re-raise it. |
| EX-9 | Cleanup belongs in `with` blocks or `finally`. Never `return`, `break`, or `continue` inside `finally` (it silently discards exceptions, and Python 3.14 warns about it). |
| EX-10 | Messages are specific and actionable: what failed, with which identifier, why. Never include secrets or whole payloads. Attach structured data via attributes, not string concatenation. |
| EX-11 | Do not signal errors with `None`, `-1`, `False`, or empty strings. Return `Optional` only when "absent" is a normal outcome (a lookup that may miss). Otherwise raise. |
| EX-12 | Do not use `assert` for runtime validation (it is stripped with `python -O`). Use it for internal invariants and in tests. |
| EX-13 | Validate external input at the boundary with Pydantic or explicit checks and raise a validation error with field-level detail. Internal code then trusts its types. |
| EX-14 | Retry only transient, idempotent failures. Bound attempts and total time, use exponential backoff with jitter, and never retry validation or permission errors. |
| EX-15 | Every external call has a timeout (see RS-1 in `production.md`). A call without a timeout is an unhandled error waiting to happen. |
| EX-16 | A fallback is a business decision, not a coding trick. Use one only if the degraded result is acceptable, and always log it and count it in a metric. |
| EX-17 | Process boundaries (request handler, worker loop, task entry, CLI `main`) catch `Exception`, log with traceback once, and convert to a response, nack, or non-zero exit. Nothing below them does that. |
| EX-18 | Never expose internals to clients: 5xx responses carry a generic message and a request ID, never a traceback or SQL. |
| EX-19 | Background tasks must not fail silently: keep a reference, attach a done callback that logs, or run them in a `TaskGroup`. |
| EX-20 | Prefer built-in exceptions (`ValueError`, `KeyError`, `TypeError`, `FileNotFoundError`) when they describe the problem. Create custom ones for domain meaning and for programmatic handling. |

## Error hierarchy

Keep it small. Each class exists because some caller handles it differently.

```python
# app/errors.py
from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base for every error this application raises on purpose."""

    code: str = "app_error"      # stable and machine-readable; never rename after release
    retryable: bool = False

    def __init__(self, message: str, *, context: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.context = context or {}   # identifiers only; never secrets or whole payloads


class ValidationFailed(AppError):
    code = "validation_failed"

    def __init__(self, message: str, *, fields: dict[str, str] | None = None) -> None:
        super().__init__(message, context={"fields": fields or {}})
        self.fields = fields or {}


class NotFound(AppError):
    code = "not_found"


class Conflict(AppError):
    code = "conflict"


class PermissionDenied(AppError):
    code = "permission_denied"


class ExternalServiceError(AppError):
    """A dependency (DB, HTTP API, queue, LLM provider) failed."""

    code = "external_service_error"

    def __init__(self, message: str, *, retryable: bool = True,
                 context: dict[str, Any] | None = None) -> None:
        super().__init__(message, context=context)
        self.retryable = retryable     # transient (timeout, 503) vs permanent (bad request)


class ConfigurationError(AppError):
    """Raised at startup only. The process should refuse to start."""

    code = "configuration_error"
```

Guidelines:

- HTTP status codes do **not** live on domain exceptions. Map classes to statuses in the API layer.
- Name exceptions for the problem, not the layer: `NotFound`, not `RepositoryError`.
- Add a subclass only when a caller needs to treat it differently (for example `RateLimited` with
  `retry_after`).
- Python 3.11+: use `exc.add_note("while ingesting doc_id=...")` to attach context while the
  exception travels up, without wrapping it.

## Translating at boundaries

```python
class UserRepository:
    async def get(self, user_id: UUID) -> User:
        try:
            row = await self._session.get(UserRow, user_id)   # only the line that can fail
        except SQLAlchemyError as exc:
            raise ExternalServiceError(
                "user store unavailable", context={"user_id": str(user_id)}
            ) from exc
        if row is None:
            raise NotFound(f"user {user_id} not found")       # raised outside the try
        return row.to_domain()
```

The service layer lets `NotFound` and `ExternalServiceError` propagate. It only catches them when
it has a real decision to make (for example "no cached profile, build a default one").

## HTTP error responses (FastAPI)

Use RFC 9457 Problem Details (`application/problem+json`) so every client branches on one shape.
Register handlers once at app creation. They are the single place where errors are logged and
converted.

```python
# app/api/errors.py
import logging

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.errors import (AppError, Conflict, NotFound, PermissionDenied, ValidationFailed)

logger = structlog.get_logger(__name__)

_STATUS: dict[type[AppError], int] = {
    ValidationFailed: 422,
    NotFound: 404,
    Conflict: 409,
    PermissionDenied: 403,
}


def _status_for(exc: AppError) -> int:
    for cls in type(exc).__mro__:
        if cls in _STATUS:
            return _STATUS[cls]
    return 503 if exc.retryable else 500


def _request_id() -> str | None:
    return structlog.contextvars.get_contextvars().get("request_id")


def _problem(status: int, code: str, title: str, detail: str, **extra: object) -> JSONResponse:
    body = {"type": f"https://errors.example.com/{code}", "title": title,
            "status": status, "detail": detail, "code": code,
            "request_id": _request_id(), **extra}
    return JSONResponse(body, status_code=status, media_type="application/problem+json")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def on_app_error(request: Request, exc: AppError) -> JSONResponse:
        status = _status_for(exc)
        if status >= 500:
            logger.error("request_failed", code=exc.code, exc_info=exc, **exc.context)
            return _problem(status, exc.code, "Service error", "The service could not complete the request.")
        logger.info("request_rejected", code=exc.code, status=status)
        return _problem(status, exc.code, exc.code.replace("_", " ").title(), exc.message)

    @app.exception_handler(RequestValidationError)
    async def on_validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Strip "input" so we never echo back (or log) what the client sent.
        fields = [{"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
        return _problem(422, "validation_failed", "Validation failed", "Request is invalid.", errors=fields)

    @app.exception_handler(Exception)
    async def on_unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled_exception", exc_info=exc)
        return _problem(500, "internal_error", "Internal error", "Something went wrong.")
```

Notes:

- Starlette re-raises after your `Exception` handler has sent the 500 response, so the server may log
  it again. That is expected; do not "fix" it by swallowing.
- 4xx outcomes are the client's problem: log at INFO or WARNING without a traceback. 5xx are yours:
  log at ERROR with the traceback, and alert on the rate.
- Do not return `str(exc)` for 5xx responses.

## Timeouts and retries

```python
import asyncio
import logging

import httpx
from tenacity import (before_sleep_log, retry, retry_if_exception, stop_after_attempt,
                      stop_after_delay, wait_exponential_jitter)

from app.errors import ExternalServiceError

_stdlib_logger = logging.getLogger(__name__)
_TIMEOUT = httpx.Timeout(10.0, connect=3.0)


def _is_transient(exc: BaseException) -> bool:
    return isinstance(exc, ExternalServiceError) and exc.retryable


@retry(
    retry=retry_if_exception(_is_transient),
    stop=stop_after_attempt(4) | stop_after_delay(30),    # bound attempts AND total time
    wait=wait_exponential_jitter(initial=0.5, max=8),
    before_sleep=before_sleep_log(_stdlib_logger, logging.WARNING),
    reraise=True,                                          # surface the real error, not RetryError
)
async def fetch_profile(client: httpx.AsyncClient, user_id: str) -> dict:
    try:
        resp = await client.get(f"/users/{user_id}", timeout=_TIMEOUT)
        resp.raise_for_status()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 404:
            raise NotFound(f"profile {user_id} not found") from exc
        transient = status in {429, 500, 502, 503, 504}
        raise ExternalServiceError(
            f"profile service returned {status}", retryable=transient
        ) from exc
    except httpx.TransportError as exc:                    # timeouts, connection resets
        raise ExternalServiceError("profile service unreachable") from exc
    return resp.json()
```

Retry rules of thumb:

- Retry: timeouts, connection errors, 429 (honor `Retry-After`), 502/503/504.
- Do not retry: 4xx other than 429, validation errors, auth errors, programming errors.
- Non-idempotent operations (payments, emails) need an idempotency key before they may be retried.
- Retries multiply load during an outage. Add a circuit breaker (for example `pybreaker`, or a small
  in-house counter) for dependencies that fail in bulk, and expose its state as a metric.
- Python 3.11+: `async with asyncio.timeout(10):` enforces a deadline around a whole block.

## Async and concurrency

```python
# Several independent tasks; first failure cancels siblings (structured concurrency)
try:
    async with asyncio.TaskGroup() as tg:
        for doc in docs:
            tg.create_task(ingest(doc))
except* ExternalServiceError as group:
    logger.error("ingest_failed", failures=len(group.exceptions))
    raise
```

- `except*` handles an `ExceptionGroup` by type. A `try` cannot mix `except` and `except*`, and
  you cannot `return`, `break`, or `continue` inside an `except*` block.
- `TaskGroup` cancels the remaining tasks on the first failure. When you want to run everything and
  collect all outcomes, use `asyncio.gather(*coros, return_exceptions=True)` or have each task
  return a result object (see [Batch and partial failure](#batch-and-partial-failure)).
- If you catch `asyncio.CancelledError` to clean up, re-raise it afterwards.
- `asyncio.create_task` failures are silent until garbage collection ("Task exception was never
  retrieved"). Use this helper for fire-and-forget work:

```python
_background: set[asyncio.Task[None]] = set()


def spawn(coro: Coroutine[Any, Any, None], *, name: str) -> None:
    task = asyncio.create_task(coro, name=name)
    _background.add(task)                 # strong reference: tasks can be garbage-collected mid-flight
    task.add_done_callback(_on_done)


def _on_done(task: asyncio.Task[None]) -> None:
    _background.discard(task)
    if not task.cancelled() and (exc := task.exception()) is not None:
        logger.error("background_task_failed", task=task.get_name(), exc_info=exc)
```

## Batch and partial failure

One bad record must not kill a job of a million, and must not vanish silently either.

```python
@dataclass(frozen=True)
class Outcome:
    item_id: str
    error: AppError | None = None


async def process_all(items: list[Item]) -> list[Outcome]:
    async def one(item: Item) -> Outcome:
        try:
            await process(item)
            return Outcome(item.id)
        except AppError as exc:                       # expected failures: record and continue
            return Outcome(item.id, exc)
        # unexpected exceptions (bugs) are NOT caught here: they should surface loudly

    outcomes = await asyncio.gather(*(one(i) for i in items))
    failed = [o for o in outcomes if o.error]
    logger.info("batch_finished", total=len(outcomes), failed=len(failed))
    return outcomes
```

Send permanent failures to a dead-letter store with the error code and enough context to replay
them. Fail the whole job (non-zero exit) if the failure rate crosses a threshold you chose.

## Worker loop pattern

```python
while not shutdown.is_set():
    message = await queue.get()
    try:
        await handle(message)
    except PermanentError as exc:         # will never succeed: dead-letter it
        logger.warning("message_rejected", code=exc.code, message_id=message.id)
        await queue.dead_letter(message)
    except Exception:                     # unexpected: log with traceback and let the broker retry
        logger.exception("message_failed", message_id=message.id)
        await queue.nack(message)
    else:
        await queue.ack(message)
```

## Anti-patterns

| Bad | Why | Do this instead |
|---|---|---|
| `except Exception: pass` | Hides bugs and data loss | Handle a specific type, or let it propagate |
| `except Exception as e: return None` | Caller cannot tell failure from "no result" | Raise a domain error, or return `Optional` only for genuine absence |
| `except Exception as e: logger.error(str(e))` | Loses traceback and type | `logger.exception("event_name")` or `exc_info=exc` |
| `except X as e: logger.error(e); raise` at every layer | Same error logged five times | Log once at the boundary |
| `raise CustomError(str(e))` | Loses the original traceback | `raise CustomError("...") from e` |
| `raise e` | Resets the traceback origin | bare `raise` |
| Catching to "make the test pass" | Masks the real defect | Fix the cause |
| `try:` wrapping 40 lines | Catches errors you did not anticipate | Wrap only the line that raises |
| `while True: try: ... except: continue` | Infinite hot loop on a permanent error | Bounded retries with backoff |
| Using exceptions for normal loops (`StopIteration` games) | Obscure control flow | Normal control flow |
| `return` inside `finally` | Swallows the in-flight exception | Move it out of `finally` |
| `assert user.is_admin` as an auth check | Disappears under `-O` | `if not user.is_admin: raise PermissionDenied(...)` |
| `HTTPException` raised deep in domain code | Couples domain to the web layer | Raise a domain error and map it in the API layer |
| Returning `str(exc)` to clients on 5xx | Leaks internals | Generic message plus request ID |

## Good and bad code examples

```python
# Bad: swallowed error, caller cannot tell failure from "no result"
def get_price(sku):
    try:
        return requests.get(f"{URL}/{sku}").json()["price"]
    except Exception:
        return None

# Good: narrow catch, timeout, translation with cause, specific message
def get_price_cents(sku: str) -> int:
    try:
        response = client.get(f"/prices/{sku}", timeout=5.0)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise NotFound(f"price for sku {sku} not found") from exc
        raise ExternalServiceError(f"pricing service returned {exc.response.status_code}") from exc
    except httpx.TransportError as exc:
        raise ExternalServiceError("pricing service unreachable", retryable=True) from exc
    return int(response.json()["price_cents"])
```

```python
# Bad: log and raise at every layer, string conversion drops the traceback
def save(order):
    try:
        db.insert(order)
    except Exception as e:
        logger.error(str(e))
        raise Exception(str(e))

# Good: translate once, keep the cause, let the boundary log it
def save(order: Order) -> None:
    try:
        db.insert(order)
    except IntegrityError as exc:
        raise Conflict(f"order {order.id} already exists") from exc
```

```python
# Bad: try body is huge, so unrelated bugs get caught
try:
    user = load_user(uid)
    total = compute_total(user)
    send_receipt(user, total)
except KeyError:
    ...

# Good: tiny try body, success path in else
try:
    user = load_user(uid)
except KeyError as exc:
    raise NotFound(f"user {uid} not found") from exc
else:
    send_receipt(user, compute_total(user))
```

```python
# Bad: assert as validation, raising a web exception from domain code, leaking internals
assert user.is_admin
raise HTTPException(500, detail=str(exc))

# Good: explicit domain error, mapped to HTTP in the API layer only
if not user.is_admin:
    raise PermissionDenied("admin role required")
# api/errors.py maps PermissionDenied -> 403 problem response; unknown errors -> generic 500 + request_id
```

```python
# Bad: retry forever, retry everything, no backoff
while True:
    try:
        return call()
    except Exception:
        continue

# Good: bounded attempts, only transient errors, backoff with jitter
for attempt in range(1, MAX_ATTEMPTS + 1):
    try:
        return call()
    except TransientError as exc:
        if attempt == MAX_ATTEMPTS:
            raise
        sleep_seconds = min(2 ** attempt, 30) * random.uniform(0.5, 1.0)
        logger.warning("call_retry", attempt=attempt, sleep_seconds=sleep_seconds)
        time.sleep(sleep_seconds)
```

```python
# Bad: ignorable error hidden without a reason
try:
    os.remove(tmp_path)
except Exception:
    pass

# Good: narrow type, and the reason is written down
# The file may already be gone if cleanup ran twice; that is fine.
with contextlib.suppress(FileNotFoundError):
    tmp_path.unlink()
```
