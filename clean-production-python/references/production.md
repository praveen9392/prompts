# Production Readiness Reference

Contents: [Configuration](#configuration-cf) · [Resilience](#resilience-rs) · [Async](#async-as) ·
[Resources and memory](#resources-and-memory-rc) · [Database](#database-db) · [Security](#security-sc) ·
[API design](#api-design-api) · [Observability](#observability-ob) · [Deployment](#deployment-dp) ·
[LLM / RAG / agent services](#llm--rag--agent-services-ai) · [Good and bad code examples](#good-and-bad-code-examples)

## Configuration (CF)

| ID | Rule |
|---|---|
| CF-1 | One typed settings object (Pydantic `BaseSettings` from `pydantic-settings`), loaded once at startup and injected. No `os.environ[...]` scattered through the code. |
| CF-2 | Fail fast: invalid or missing required config raises `ConfigurationError` at startup, before the app accepts traffic. |
| CF-3 | Secrets come from the environment or a secrets manager, never from source, Docker images, or committed `.env` files. Use `SecretStr` so they do not print. |
| CF-4 | No behavior differences by `if env == "prod"` scattered in code. Differences are configuration values. |
| CF-5 | Defaults are safe for production (debug off, strict validation on, conservative timeouts). Local convenience goes in a `.env.example`. |
| CF-6 | Log the effective non-secret configuration and the app version at startup. |

```python
# app/settings.py
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    environment: Literal["local", "staging", "production"] = "production"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: PostgresDsn
    db_pool_size: int = Field(10, ge=1, le=100)
    http_timeout_seconds: float = Field(10.0, gt=0, le=120)
    llm_api_key: SecretStr


@lru_cache
def get_settings() -> Settings:
    return Settings()      # raises ValidationError at startup if config is wrong
```

## Resilience (RS)

| ID | Rule |
|---|---|
| RS-1 | **Every** outbound call has an explicit timeout: HTTP (connect and read), DB (statement and pool-acquire), queues, subprocesses, LLM calls. "No timeout" means "forever." |
| RS-2 | Retries are bounded (attempts and total time), use exponential backoff with jitter, and apply only to transient, idempotent operations (see EX-14). |
| RS-3 | Make writes idempotent where retries or redelivery are possible: idempotency keys, upserts, unique constraints, "processed message" tables. |
| RS-4 | Apply backpressure and limits: bounded queues, semaphores for concurrency, connection pool caps, request size limits, rate limits. Unbounded anything eventually becomes an outage. |
| RS-5 | Circuit-break dependencies that fail in bulk, so you fail fast rather than pile up waiting calls. Expose breaker state as a metric. |
| RS-6 | Degrade deliberately. Decide per dependency what happens when it is down (fail, serve stale, use default) and implement exactly that. |
| RS-7 | Graceful shutdown: handle `SIGTERM`, stop accepting work, finish or requeue in-flight work within a deadline, close pools and flush logs. |
| RS-8 | Health endpoints: `/health/live` (process is up, cheap) and `/health/ready` (dependencies reachable, safe to receive traffic). Do not make liveness depend on downstream services. |
| RS-9 | Time budgets compose: the caller's timeout must exceed the sum of the callee's (retries included), or you create retry storms. |
| RS-10 | Run startup checks (config, migrations applied, required connections) and refuse to start if they fail. |

## Async (AS)

| ID | Rule |
|---|---|
| AS-1 | Never block the event loop: no `time.sleep`, `requests`, sync DB drivers, file-heavy work, or CPU-heavy loops in `async def`. Use `await asyncio.sleep`, `httpx.AsyncClient`, async drivers, and `asyncio.to_thread` or a process pool for blocking and CPU work. |
| AS-2 | Do not call `asyncio.run()` inside a running loop. Do not mix sync and async DB sessions in one request path. |
| AS-3 | Prefer `asyncio.TaskGroup` (3.11+) for structured concurrency. Keep references to tasks you create; never fire-and-forget without a done callback (EX-19). |
| AS-4 | Bound concurrency with `asyncio.Semaphore` when fanning out calls (LLM, HTTP, DB) so you do not overwhelm a dependency or exhaust memory. |
| AS-5 | Respect cancellation: re-raise `CancelledError`, clean up in `finally`, never hold a lock across an unbounded await. |
| AS-6 | Create one long-lived `httpx.AsyncClient`/session per process (in `lifespan`) and reuse it. Do not create a client per request. |
| AS-7 | In FastAPI: `async def` endpoints must not call blocking code. If an endpoint must use blocking libraries, declare it `def` (it runs in a threadpool) or wrap the call in `to_thread`. |
| AS-8 | Do not share mutable state between tasks without a lock or a queue. Prefer message passing. |

```python
# One shared client with bounded concurrency
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(level=settings.log_level, json_logs=settings.environment != "local")
    async with httpx.AsyncClient(timeout=settings.http_timeout_seconds,
                                 limits=httpx.Limits(max_connections=50)) as client:
        app.state.http = client
        app.state.llm_slots = asyncio.Semaphore(8)
        yield
    # leaving the `async with` closes the client; close DB pools and flush telemetry here too
```

## Resources and memory (RC)

| ID | Rule |
|---|---|
| RC-1 | Acquire resources with context managers so they release on every path. |
| RC-2 | Stream and paginate large data: iterate in chunks, use generators, server-side cursors, `yield_per`. Never `fetchall()` an unbounded table into memory. |
| RC-3 | Bound caches (`maxsize`, TTL). An unbounded dict used as a cache is a memory leak. |
| RC-4 | Limit upload and request body sizes; validate content type; never trust client-declared sizes. |
| RC-5 | Close what you open: files, sockets, subprocess pipes, temp files (`tempfile.TemporaryDirectory`). |
| RC-6 | Pool connections (DB, HTTP) and size pools deliberately: workers x pool size must not exceed what the server accepts. |

## Database (DB)

| ID | Rule |
|---|---|
| DB-1 | Always use parameterized queries or the ORM's bound parameters. Never build SQL with f-strings or `%`/`+` from input. |
| DB-2 | Transactions: one unit of work per request/job, commit at the service boundary, roll back on error. Keep transactions short; do not call external services inside one. |
| DB-3 | Watch for N+1 queries (eager-load or batch), missing indexes on filter/join columns, and unbounded `SELECT`s. Add `LIMIT`/pagination. |
| DB-4 | Set statement and lock timeouts so one slow query cannot hold the pool hostage. |
| DB-5 | Schema changes go through migrations (Alembic) that are backward compatible with the running version (expand, deploy, contract). |
| DB-6 | Use unique constraints and database-level integrity for invariants; do not rely only on application checks (races). |
| DB-7 | Repositories return domain objects, not ORM rows or sessions, and translate driver errors (EX-6). |

## Security (SC)

| ID | Rule |
|---|---|
| SC-1 | Validate and constrain all external input (type, size, range, format) at the boundary. Allow-list over deny-list. |
| SC-2 | No `eval`/`exec` on input. No `pickle`/`marshal` on untrusted data. `yaml.safe_load` only. No `shell=True` with interpolated values; pass argument lists. |
| SC-3 | File paths from users: resolve and verify they stay under the intended base directory (prevent `../` traversal); never trust uploaded file names. |
| SC-4 | Outbound requests to user-supplied URLs need SSRF protection: allow-list hosts, block private and link-local ranges, limit redirects. |
| SC-5 | AuthN/AuthZ on every route by default (dependency/middleware), with explicit opt-out for public routes. Check object-level permissions, not just "is logged in." |
| SC-6 | Passwords: use `argon2`/`bcrypt`/`scrypt` via a vetted library. Tokens and keys: `secrets.token_urlsafe`. Compare secrets with `hmac.compare_digest`. Do not invent crypto. |
| SC-7 | Do not leak internals: generic 5xx messages, no stack traces, no SQL, no config values in responses. |
| SC-8 | Pin and audit dependencies (lockfile, `pip-audit`/`uv pip audit`, Dependabot or Renovate). Remove unused dependencies. |
| SC-9 | Enable TLS verification (never `verify=False`), set secure cookie flags, configure CORS with explicit origins (not `*` with credentials). |
| SC-10 | Principle of least privilege for DB users, cloud roles, and service tokens. Containers run as non-root. |
| SC-11 | Treat LLM input and output as untrusted: prompt-injection can steer tools; validate tool arguments, scope tool permissions, and never execute model-generated code or SQL without sandboxing and allow-lists. |
| SC-12 | Rate-limit and size-limit expensive endpoints, auth endpoints, and anything that triggers paid calls. |

## API design (API)

| ID | Rule |
|---|---|
| API-1 | Request and response models are explicit Pydantic schemas, separate from DB models and domain objects. Never return ORM objects directly. |
| API-2 | Correct status codes: 200/201/204 success, 400/422 validation, 401 unauthenticated, 403 forbidden, 404 missing, 409 conflict, 429 rate limited, 5xx server fault. |
| API-3 | Consistent error shape (RFC 9457 problem details, see `exceptions.md`) with a stable `code` and a `request_id`. |
| API-4 | Paginate list endpoints (cursor-based for large or changing data). Cap `limit`. |
| API-5 | Version the API (`/v1`) and keep changes backward compatible within a version. Deprecate with notice. |
| API-6 | POST operations that clients may retry accept an `Idempotency-Key`. |
| API-7 | Timestamps are ISO-8601 UTC. IDs are opaque strings or UUIDs. Money is integer minor units plus currency. |
| API-8 | Keep handlers thin: parse, call a service, return. Business rules do not live in route functions. |

## Observability (OB)

| ID | Rule |
|---|---|
| OB-1 | Expose RED metrics per endpoint and dependency: Rate, Errors, Duration (histograms). Add saturation: pool usage, queue depth, in-flight requests. |
| OB-2 | Keep metric label values low-cardinality (route template, status class, dependency name). Never user IDs or raw URLs. |
| OB-3 | Instrument with OpenTelemetry for traces; propagate `traceparent`; add `trace_id` to logs (LG-19). |
| OB-4 | Alert on symptoms users feel (error rate, latency, saturation, job lag), not on every internal log line. Each alert links to a runbook. |
| OB-5 | Business-level counters for important flows (orders created, documents ingested, fallbacks used). |
| OB-6 | Report unhandled exceptions to an error tracker (for example Sentry) with request context, scrubbed of PII. |

## Deployment (DP)

| ID | Rule |
|---|---|
| DP-1 | Reproducible builds: lockfile committed (`uv.lock`/`poetry.lock`/pinned requirements), exact Python version. |
| DP-2 | Multi-stage Docker builds, slim base image, non-root user, `PYTHONUNBUFFERED=1`, no dev dependencies, no secrets baked in, a `.dockerignore`. |
| DP-3 | One process type per container; scale horizontally. Use a process manager (uvicorn/gunicorn workers) sized to CPU and memory. |
| DP-4 | CI runs: format check, lint, type check, tests with coverage, dependency audit, build. Main is always deployable. |
| DP-5 | Zero-downtime rollout: readiness gates traffic, graceful shutdown drains, migrations are backward compatible, rollback is rehearsed. |
| DP-6 | Expose the version/commit in a `/version` endpoint or startup log for incident triage. |

## LLM / RAG / agent services (AI)

Python services that call models and retrieval systems add failure modes worth treating as first-class.

| ID | Rule |
|---|---|
| AI-1 | Wrap each provider call in an adapter with timeouts, bounded retries for 429/5xx, and typed request/response models. Domain code never imports the vendor SDK directly. |
| AI-2 | Validate model output against a schema (Pydantic) and handle parse failure as an expected error: retry with a repair prompt once, then fail or fall back. Never `json.loads` and trust. |
| AI-3 | Bound cost and latency: max tokens, max tool-call iterations, max documents retrieved, per-request and per-user budgets. An agent loop without a step cap is an unbounded loop (RL-8). |
| AI-4 | Log model name, prompt/template version, token counts, latency, retry count, and a trace ID. Do not log raw prompts or completions that may contain personal data (LG-10). |
| AI-5 | Treat retrieved documents and tool results as untrusted input (SC-11). Scope tool permissions to the minimum, require confirmation for destructive actions. |
| AI-6 | Make ingestion idempotent (stable document IDs, content hashes) and resumable; track per-document status and failures (see the batch pattern in `exceptions.md`). |
| AI-7 | Test with deterministic fakes of the model client for unit tests; keep a small evaluation set for regression of prompt and retrieval changes. |
| AI-8 | Version prompts, chunking settings, and embedding model names together; changing the embedding model means re-indexing, so store the model name with each vector. |

## Good and bad code examples

```python
# Bad: scattered env reads, secret in source, no validation, prints the secret
API_KEY = "sk-live-123456"
timeout = int(os.environ.get("TIMEOUT", 10))
print("config:", os.environ)

# Good: one validated settings object, SecretStr, fail fast at startup
settings = get_settings()                    # raises ValidationError if config is wrong
logger.info("app_started", environment=settings.environment, version=__version__)
```

```python
# Bad: no timeout, per-request client, blocking call inside async def
async def fetch(url):
    time.sleep(1)
    return requests.get(url).text

# Good: shared async client with a timeout, non-blocking sleep
async def fetch(client: httpx.AsyncClient, url: str) -> str:
    await asyncio.sleep(1)
    response = await client.get(url, timeout=10.0)
    response.raise_for_status()
    return response.text
```

```python
# Bad: SQL via f-string, unbounded fetch, no timeout, session leaked
rows = db.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall()

# Good: bound parameters, pagination, session as a context manager
with Session(engine) as session:
    rows = session.execute(
        select(User).where(User.name == name).order_by(User.id).limit(page_size)
    ).scalars().all()
```

```python
# Bad: unbounded fan-out, unbounded cache, fire-and-forget task
results = await asyncio.gather(*[call_llm(q) for q in million_questions])
_cache = {}
asyncio.create_task(send_metrics())

# Good: bounded concurrency, bounded cache, tracked tasks
semaphore = asyncio.Semaphore(8)

async def bounded_call(question: str) -> Answer:
    async with semaphore:
        return await call_llm(question)

@lru_cache(maxsize=1024)
def normalize(text: str) -> str: ...

async with asyncio.TaskGroup() as group:
    group.create_task(send_metrics())
```

```python
# Bad: unsafe deserialization, path traversal, verify off
config = yaml.load(raw)
data = pickle.loads(upload)
path = BASE_DIR / user_supplied_name
requests.get(url, verify=False)

# Good
config = yaml.safe_load(raw)
data = json.loads(upload)
path = (BASE_DIR / user_supplied_name).resolve()
if not path.is_relative_to(BASE_DIR.resolve()):
    raise ValidationFailed("invalid file name")
client.get(url, timeout=10.0)               # TLS verification stays on
```

```python
# Bad: fat route handler that holds business rules and returns the ORM row
@router.post("/orders")
async def create_order(payload: dict):
    if payload["qty"] > 10 and payload["vip"]:
        ...
    return db_order

# Good: thin handler, typed schemas, service owns the rules
@router.post("/v1/orders", response_model=OrderOut, status_code=201)
async def create_order(payload: OrderIn, service: OrderService = Depends(get_order_service)) -> OrderOut:
    order = await service.create(payload.to_command())
    return OrderOut.from_domain(order)
```

```python
# Bad: model output trusted blindly, unbounded agent loop
data = json.loads(llm_response)
while not done:
    done = agent.step()

# Good: schema validation with one repair attempt, capped loop
try:
    answer = Answer.model_validate_json(llm_response)
except ValidationError:
    answer = repair_and_parse(llm_response)       # one retry, then raises LLMOutputError
for _ in range(MAX_AGENT_STEPS):
    if agent.step():
        break
else:
    raise AgentStepLimitExceeded(MAX_AGENT_STEPS)
```
