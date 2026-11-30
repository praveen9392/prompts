# Logging Reference

Contents: [Mental model](#mental-model) · [Rules LG-1 to LG-20](#rules) · [Levels](#levels) ·
[What to log](#what-to-log-and-what-not-to) · [Production configuration (structlog + stdlib)](#production-configuration-structlog--stdlib) ·
[Stdlib-only option](#stdlib-only-json-option) · [Request context](#request-context-fastapi) ·
[Redaction](#redaction) · [Tracing correlation](#correlation-with-tracing) · [Testing logs](#testing-logs) · [Anti-patterns](#anti-patterns)

## Mental model

Logs are a **product** for the person on call. Each line should answer: *what happened, to which
entity, in which request, and what did we do about it?* Logs record events. Metrics count and time
them (alert on those). Traces show the path of one request. Do not use logs as a metrics system.

## Rules

| ID | Rule |
|---|---|
| LG-1 | One logger per module: `logger = logging.getLogger(__name__)` (or `structlog.get_logger(__name__)`). Never log through the root logger or `logging.info(...)` directly. |
| LG-2 | Configure logging **once**, at the application entry point (`main`, ASGI startup, worker bootstrap). Libraries and library-style modules never call `basicConfig`, add handlers, or set levels. |
| LG-3 | In containers and on PaaS, log to stdout/stderr and let the platform collect. Write rotating files only when there is no collector, and then use `RotatingFileHandler`/`TimedRotatingFileHandler` with a size cap. |
| LG-4 | Production output is structured JSON, one object per line. Development may use a pretty console renderer. Switch by environment variable, not by code edits. |
| LG-5 | Use levels by audience and action required (see [Levels](#levels)). `ERROR` means a human or a pager may need to act. |
| LG-6 | Stable event name plus structured fields. Do not interpolate data into the message. With stdlib text logging use lazy `%s` args, never f-strings. |
| LG-7 | Log exceptions with their traceback: `logger.exception("event")` inside `except`, or `exc_info=exc`. Never `logger.error(str(e))`. |
| LG-8 | Log an error once, at the layer that handles it. No log-and-raise at every layer (see EX-3). |
| LG-9 | Carry correlation data (`request_id`, `trace_id`, `user_id`/`tenant_id`, `job_id`) with `contextvars` so every line in a request has it without passing it through function arguments. |
| LG-10 | Never log secrets or PII: passwords, tokens, API keys, auth headers, cookies, full card or ID numbers, raw prompts or documents that may hold personal data. Redact centrally and also do not pass them in. |
| LG-11 | Keep field names consistent across the codebase (`user_id`, `order_id`, `duration_ms`, `status_code`). Do not put high-cardinality or unbounded values in event names. |
| LG-12 | Control volume. No per-item INFO logs inside hot loops. Log summaries (`processed=10_000 failed=3`). Sample or rate-limit noisy events. DEBUG is off in production. |
| LG-13 | Log at boundaries and state changes: request start/finish (with duration and status), outbound calls (target, duration, outcome), job start/finish, retries, fallbacks, circuit state changes, config at startup (without secrets). |
| LG-14 | Truncate large values (bodies, prompts, query results). Log sizes and IDs, not blobs. |
| LG-15 | Do not let logging block the event loop. With heavy or network handlers, use `QueueHandler` + `QueueListener`. |
| LG-16 | Timestamps are UTC ISO-8601. Include level, logger name, and event in every record. |
| LG-17 | Quiet noisy third-party loggers explicitly (`urllib3`, `httpx`, `botocore`, `sqlalchemy.engine` at WARNING) unless you are debugging. |
| LG-18 | Logging must never crash the app. Do not do expensive or failing work in log arguments (no DB calls, no big serialization at INFO/DEBUG unless guarded by `isEnabledFor`). |
| LG-19 | Add `trace_id`/`span_id` to log records when tracing is enabled so logs and traces link. |
| LG-20 | Test the logging contract for important events (name, level, key fields), not exact text. |

## Levels

| Level | Meaning | Examples |
|---|---|---|
| `DEBUG` | Developer detail, off in production | cache keys, intermediate values, SQL in dev |
| `INFO` | Normal significant business or lifecycle events | request completed, job finished, user created, config loaded |
| `WARNING` | Something unexpected happened, but the system handled it. Watch the trend. | retry attempt, fallback used, deprecated call, 4xx rate anomaly, slow dependency |
| `ERROR` | An operation failed and was not recovered. May need action. | 5xx, failed job, dependency down after retries |
| `CRITICAL` | The process cannot continue or the whole service is impaired | cannot connect to the only DB at startup, corrupted state |

Rules of thumb:

- Expected client mistakes (400, 404, 422) are INFO or WARNING, not ERROR.
- If nobody should ever wake up for it, it is not ERROR.
- If it happens on every request, it is not WARNING; fix it or demote it.

## What to log and what not to

Log: request ID and route, status and duration, outbound call target and duration, record IDs,
counts, state transitions, retry attempts, decisions ("used fallback model"), startup version and
non-secret config, shutdown reason.

Do not log: secrets, tokens, `Authorization`/`Cookie` headers, passwords, full request/response
bodies by default, raw LLM prompts and completions that may hold user data (log token counts,
model name, latency, and an ID that lets you fetch the record from a controlled store), personal
data beyond what incident response needs (prefer an opaque `user_id` to an email address).

## Production configuration (structlog + stdlib)

Use structlog in front of stdlib `logging`. Your own code, FastAPI, uvicorn, SQLAlchemy, and every
other library then share one pipeline and one JSON format.

```python
# app/logging_config.py
import logging
import logging.config
import sys
from collections.abc import Mapping, MutableMapping
from typing import Any

import structlog

_SENSITIVE = frozenset({
    "password", "passwd", "secret", "token", "access_token", "refresh_token", "api_key",
    "apikey", "authorization", "cookie", "set-cookie", "client_secret", "private_key",
    "card_number", "cvv", "ssn",
})


def _redact(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {k: "[REDACTED]" if str(k).lower() in _SENSITIVE else _redact(v)
                for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_redact(v) for v in value]
    return value


def redact_sensitive(_: Any, __: str, event_dict: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    return _redact(event_dict)  # type: ignore[return-value]


def configure_logging(*, level: str = "INFO", json_logs: bool = True) -> None:
    """Call once at process start. Safe to call again (it replaces handlers)."""
    shared: list[structlog.typing.Processor] = [
        structlog.contextvars.merge_contextvars,       # request_id etc. from contextvars
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.ExtraAdder(),                 # picks up logging's extra={...}
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        redact_sensitive,
    ]

    structlog.configure(
        processors=[*shared, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    if json_logs:
        final: list[structlog.typing.Processor] = [
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.dict_tracebacks,      # structured, machine-parsable tracebacks
            structlog.processors.JSONRenderer(),
        ]
    else:
        final = [
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.dev.ConsoleRenderer(),
        ]

    formatter = structlog.stdlib.ProcessorFormatter(foreign_pre_chain=shared, processors=final)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())

    for noisy in ("urllib3", "httpx", "httpcore", "botocore", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    # Let uvicorn's loggers flow through the root handler instead of their own format.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        lg = logging.getLogger(name)
        lg.handlers.clear()
        lg.propagate = True
```

Entry point:

```python
settings = get_settings()
configure_logging(level=settings.log_level, json_logs=settings.environment != "local")
```

Usage in modules:

```python
import structlog

logger = structlog.get_logger(__name__)

logger.info("order_created", order_id=order.id, total_cents=order.total_cents, items=len(order.items))
logger.warning("fallback_used", primary="gpt-large", fallback="gpt-small", reason="timeout")

try:
    await gateway.charge(order)
except PaymentDeclined:
    logger.warning("payment_declined", order_id=order.id)          # expected, no traceback
except Exception:
    logger.exception("payment_failed", order_id=order.id)          # unexpected, with traceback
    raise
```

Notes:

- `uvicorn.access` logs every request. If you add your own request-completed log (below), disable
  uvicorn's access log (`--no-access-log`) to avoid duplicates.
- `cache_logger_on_first_use=True` is a production optimization. In tests, call
  `structlog.reset_defaults()` or configure tests separately.
- Structlog's `dict_tracebacks` needs no extra dependency. For rich local tracebacks use
  `ConsoleRenderer` (and `rich` if installed).

## Stdlib-only JSON option

If the project cannot take a dependency:

```python
import json
import logging
from datetime import UTC, datetime

_RESERVED = set(logging.makeLogRecord({}).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }
        payload.update({k: v for k, v in record.__dict__.items() if k not in _RESERVED})
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


logger.info("order_created", extra={"order_id": order.id})   # extra keys become JSON fields
```

Do not use `extra` keys that collide with `LogRecord` attributes (`name`, `args`, `message`,
`module`, `msg`, ...). Python raises `KeyError`. Stdlib logging has no `contextvars` support built
in, so add a `logging.Filter` that copies `request_id_var.get()` onto each record.

## Request context (FastAPI)

Pure ASGI middleware is the most robust; `BaseHTTPMiddleware` is simpler and fine for most apps.

```python
import re
import time
import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = structlog.get_logger("app.access")
_SAFE_ID = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        incoming = request.headers.get("x-request-id", "")
        request_id = incoming if _SAFE_ID.match(incoming) else uuid.uuid4().hex  # never trust raw input
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id, method=request.method, path=request.url.path
        )
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            logger.exception("request_crashed")
            raise
        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        response.headers["x-request-id"] = request_id
        logger.info("request_completed", status_code=response.status_code, duration_ms=duration_ms)
        return response
```

- Log `path` (the URL path) and not the full URL with the query string if it may contain tokens.
  Better still, log the route template (`/users/{user_id}`) to keep cardinality low.
- `contextvars` flow into tasks created by `asyncio.create_task` and into `asyncio.to_thread`
  (they copy the context), but **not** into `loop.run_in_executor`, `threading.Thread`, or
  separate processes. Pass context explicitly there, or wrap with `contextvars.copy_context().run`.
- For workers, bind `job_id`/`message_id` at the start of each unit of work and clear afterwards.

## Redaction

- Redact by key name centrally (see `redact_sensitive`) **and** do not pass secrets in the first
  place. Redaction is a safety net, not permission.
- Wrap secrets in Pydantic `SecretStr` so `repr()` and logs show `**********`.
- Mask identifiers when needed: `email_hash=sha256(email)[:12]`, last 4 digits of a card.
- Review log output in staging periodically for `password`, `token`, `secret`, `authorization`, and
  for PII patterns. Add a test that logs a dict with a secret key and asserts the output redacts it.

## Correlation with tracing

With OpenTelemetry, add the active trace context to each record so you can jump from a log line to
the trace:

```python
from opentelemetry import trace


def add_trace_context(_: Any, __: str, event_dict: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    ctx = trace.get_current_span().get_span_context()
    if ctx.is_valid:
        event_dict["trace_id"] = format(ctx.trace_id, "032x")
        event_dict["span_id"] = format(ctx.span_id, "016x")
    return event_dict
```

Put it in the shared processor list. Prefer propagating the W3C `traceparent` header across
services and use the same `trace_id` as the log correlation ID when one exists.

## Testing logs

```python
from structlog.testing import capture_logs


def test_payment_declined_is_logged_as_warning():
    with capture_logs() as logs:
        handle_declined_payment(order_id="o-1")
    assert logs == [{"event": "payment_declined", "order_id": "o-1", "log_level": "warning"}]
```

For stdlib loggers use pytest's `caplog` and assert on `record.levelname`, `record.name`, and
`record.getMessage()`. Assert on event names and key fields, not on exact prose.

## Anti-patterns

| Bad | Why | Do this instead |
|---|---|---|
| `print("here", x)` | No level, no structure, lost in containers | `logger.debug("checkpoint", x=x)` |
| `logger.info(f"user {uid} logged in")` | Not searchable, eager formatting, breaks grouping | `logger.info("user_logged_in", user_id=uid)` |
| `logger.error(e)` / `logger.error(str(e))` | Loses traceback and type | `logger.exception("op_failed")` |
| `logging.basicConfig()` inside a library | Hijacks the application's logging | Library only does `getLogger(__name__)` |
| Logging the request body "for debugging" | PII and secrets in your log store | Log sizes, IDs, and a redacted subset |
| INFO log inside a loop over millions of rows | Cost and noise | Log a summary and progress every N |
| ERROR for a 404 | Pages people for normal behavior | INFO/WARNING |
| Same exception logged in service, repo, and handler | Five alerts for one failure | Log once at the boundary |
| `logger.info("Starting...")` | Says nothing | `logger.info("worker_started", queue=name, version=__version__)` |
| Different field names for the same thing (`uid`, `userId`, `user`) | Impossible to query | One name per concept |
| Creating a logger inside a function per call | Wasteful, inconsistent | Module-level logger |
| Logging in `__del__` or signal handlers | Can deadlock | Set a flag and log from normal code |

## Good and bad code examples

```python
# Bad: print, f-string, no context, wrong level, lost traceback
print("starting")
logger.info(f"user {user.email} logged in with password {password}")
try:
    charge(order)
except Exception as e:
    logger.info("error: " + str(e))

# Good: stable event names, fields instead of interpolation, right level, traceback kept
logger.info("worker_started", queue=queue_name, version=__version__)
logger.info("user_logged_in", user_id=user.id)
try:
    charge(order)
except PaymentError:
    logger.exception("payment_failed", order_id=order.id)
    raise
```

```python
# Bad: module configures logging, creates a logger per call, noisy loop
import logging
logging.basicConfig(level=logging.DEBUG)

def handle(row):
    log = logging.getLogger()
    log.info("processing row %s", row)

# Good: library code only gets a module logger; the app entry point configures once
logger = logging.getLogger(__name__)

def handle_batch(rows: Sequence[Row]) -> None:
    failed = 0
    for row in rows:
        ...
    logger.info("batch_processed", total=len(rows), failed=failed)
```

```python
# Bad: log-and-raise at every layer produces three alerts for one failure
# repository.py
except DBError as e:
    logger.error("db failed: %s", e)
    raise
# service.py
except DBError as e:
    logger.error("service failed: %s", e)
    raise
# api.py
except DBError as e:
    logger.error("request failed: %s", e)

# Good: lower layers translate, only the boundary logs
# repository.py
except DBError as exc:
    raise ExternalServiceError("database unavailable") from exc
# api.py (boundary)
except AppError:
    logger.exception("request_failed", route=route, request_id=request_id)
```

```python
# Bad: secrets and personal data in logs, whole payloads
logger.debug("request %s", request.headers)
logger.info("prompt=%s completion=%s", prompt, completion)

# Good: IDs, sizes, and redacted subsets
logger.info("llm_call_finished", model=model, prompt_tokens=n_in, completion_tokens=n_out,
            latency_ms=latency_ms, request_id=request_id)
```

| Bad level choice | Good level choice |
|---|---|
| `logger.error` for a 404 or a validation failure | `logger.info` or `logger.warning` |
| `logger.info` for a retry attempt | `logger.warning` (watch the trend) |
| `logger.debug` for a failed job | `logger.error` with traceback |
| `logger.critical` for a single failed request | `logger.error`; reserve `critical` for "process cannot continue" |
