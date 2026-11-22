---
name: clean-production-python
description: Write, review, and refactor Python so it is clean, readable, and safe to run in production. Covers exception handling (custom hierarchies, chaining, retries, timeouts, boundaries), structured logging (levels, context, redaction, tracing), naming, functions, typing, configuration, async, security, testing, and tooling (ruff, mypy, pytest). Use this skill whenever the user writes, edits, reviews, debugs, or refactors ANY Python code, especially FastAPI/backend services, LLM/RAG/agent pipelines, workers, CLIs, or data jobs, or asks about error handling, logging, code quality, "production-ready", "clean code", "best practices", or code review, even if they do not name this skill.
---

# Clean Production Python

Code that is easy to read, easy to change, and easy to debug at 3 AM. Every rule here exists
because its absence causes a real incident: a swallowed error, a log line nobody can search, a
call with no timeout, a secret in a log file.

## How to use this skill

1. **Read the project first.** Check `pyproject.toml`, ruff/mypy config, `CLAUDE.md`/`AGENTS.md`,
   and the existing logging setup and exception classes. Match them. Never add a second logging
   framework or a second error hierarchy next to an existing one.
2. **Do the task that was asked.** Stay in scope. If you see unrelated problems, list them in
   your report instead of silently rewriting them. Small adjacent cleanups are fine only for code
   you are already touching (rename a misleading variable, delete code your change made dead).
3. **Load the references you need** (table below). Do not load all of them for a small change.
4. **Self-review** against the checklist at the bottom before you answer.
5. **Run the audit script** on every file you changed: `python scripts/audit.py <paths>`. It is a
   fast, deterministic AST check. It complements ruff and mypy, it does not replace them.
6. **Report briefly**: what you changed, which rule IDs it satisfied, and anything you noticed but
   did not touch.

## Reference map

| Read this | When you are... |
|---|---|
| `references/exceptions.md` | raising, catching, wrapping, retrying, or converting errors; building API error responses; handling failures in async or batch code |
| `references/logging.md` | adding or changing logs, configuring logging, adding request or trace context, redacting data |
| `references/design.md` | naming things, shaping functions and classes, typing, comments, docstrings, Python gotchas |
| `references/production.md` | touching config, secrets, I/O, HTTP or DB calls, async code, resources, security, health checks, deployment |
| `references/testing.md` | writing or reviewing tests, testing error paths and logs |
| `references/tooling.md` | setting up or fixing ruff, mypy, pytest, pre-commit, CI |

## Priorities when rules conflict

1. Correctness and data safety
2. Security
3. Operability (can someone diagnose this from logs and metrics alone?)
4. Readability
5. Performance (only when measured)
6. Brevity and DRY

Duplication is cheaper than the wrong abstraction. Extract after the third real repetition, not
the second. Do not add layers, patterns, or config options nobody asked for (YAGNI).

## Red lines (always fix or flag, never ignore)

| ID | Rule |
|---|---|
| RL-1 | No bare `except:` and no silent `except Exception: pass`. Every caught exception is handled, translated, or logged with its traceback. |
| RL-2 | No secrets or PII in source, logs, exception messages, or URLs. |
| RL-3 | No `print()` for diagnostics in services, workers, or libraries. Use a logger. |
| RL-4 | No network, DB, queue, or subprocess call without an explicit timeout. |
| RL-5 | No SQL, shell, or file paths built from untrusted input by string formatting. No `eval`/`exec`, `pickle` on untrusted data, `yaml.load` without a safe loader, or `shell=True` with dynamic input. |
| RL-6 | No mutable default arguments. No naive datetimes in application logic (use timezone-aware UTC). |
| RL-7 | No blocking calls inside `async def` (`time.sleep`, `requests`, sync DB drivers, heavy CPU). |
| RL-8 | No unbounded retries, loops, queues, caches, or in-memory result sets. |
| RL-9 | Preserve the cause (`raise New(...) from exc`). Log an error once at the boundary, not at every layer. |
| RL-10 | Configuration comes from validated settings loaded once at startup, not scattered `os.environ` reads. |
| RL-11 | Public functions and class attributes have type hints. `Any` does not cross module boundaries. |
| RL-12 | Every new error path has a test. |

## Core principles (details live in the references)

**Structure**
- Keep a pure core and an imperative shell: business logic takes values and returns values; I/O
  (HTTP, DB, files, clock, randomness) is injected at the edges. This is what makes code testable.
- One level of abstraction per function. Early returns over deep nesting (max about 3 levels).
- Prefer composition and small `Protocol` interfaces over inheritance hierarchies.
- Validate at the boundary (Pydantic), then trust types inside. Do not re-validate in every layer.

**Errors** (full detail in `exceptions.md`)
- Catch only what you can handle. Catch the narrowest type. Keep the `try` body tiny.
- One base `AppError`, a few meaningful subclasses, stable machine-readable `code` values.
- Translate at layer boundaries: repository errors become domain errors, domain errors become
  HTTP problem responses. Never leak internals or stack traces to clients.
- Retries only for transient, idempotent failures, with backoff, jitter, and a hard cap.

**Logging** (full detail in `logging.md`)
- One `logger = logging.getLogger(__name__)` (or structlog equivalent) per module.
- Configure logging exactly once, at the application entry point. Libraries never configure it.
- Structured (JSON) in production. Stable event names, data in fields, never inside the message.
- Request/trace IDs through `contextvars`. Redact secrets. Right level for the audience.

**Naming and style** (full detail in `design.md`)
- Names say what and why, not how. Length matches scope. Booleans read as questions
  (`is_active`, `has_access`). No `data`, `info`, `manager`, `helper`, `util` grab-bags.
- A function does one thing. More than about 4 parameters is a smell: group them in a dataclass or
  use keyword-only arguments. Boolean flag parameters usually mean two functions.
- Comments explain why, never what. Delete commented-out code. Docstrings for public APIs.
- Line comments use a single `#` followed by one space and a real sentence. Never banner or divider
  comments (`# ------ utility functions ------`, `#### helpers ####`, `# =====`), never labels like
  `# utility function`, never ALL-CAPS or `# end if` markers. Split the file instead of dividing it (CM-7 to CM-12).
- Apply SOLID with Python's tools: small `Protocol`s, injected dependencies, dicts of functions or `match`
  instead of long `if/elif` chains. Do not add abstractions without a second implementation or a test that needs one (SD-1 to SD-5).
- Every reference ends with concrete good and bad code examples; imitate the good ones, and when reviewing, quote the bad one you found.

## Writing mode: definition of done

- [ ] Follows existing project conventions (logging, errors, settings, layout)
- [ ] Types on all public signatures; `mypy`/`pyright` clean in the project's configuration
- [ ] No red-line violations (RL-1 to RL-12)
- [ ] External calls have timeouts; retries (if any) are bounded and only for transient errors
- [ ] Errors are raised with context and caught at a deliberate boundary
- [ ] Logs: right level, structured fields, no secrets, no log-and-raise duplication
- [ ] Tests cover the happy path, boundaries, and each new error path
- [ ] `python scripts/audit.py` reports no blockers; `ruff check` and `ruff format` are clean
- [ ] No dead code, no commented-out code, no stray debug prints, no TODOs without an owner or ticket
- [ ] Comments: single `#` plus a space, explain why, no banners or section dividers, no label-only comments
- [ ] Names follow NM-1 to NM-10 (intent, units, boolean questions, no shadowed builtins, no `utils.py` dumping ground)
- [ ] Classes and modules respect SD-1 to SD-5 (one responsibility, depend on small Protocols, wiring at the entry point)

## Review mode

When asked to review code, produce findings ordered by severity:

- **Blocker**: data loss, security hole, swallowed errors, missing timeouts, red-line violations
- **Major**: wrong layering, missing tests for error paths, unbounded growth, misleading logs
- **Minor**: naming, structure, small duplication
- **Nit**: taste. Mention only if there is nothing bigger, and skip anything a formatter or linter
  already enforces.

Format each finding as `[Severity] rule-ID file:line: what is wrong, why it matters, concrete fix`.
Show a corrected snippet for Blockers and Majors. Start with one or two things the code does well.
Do not rewrite the whole file unless asked.

## Reporting after a change

Keep it short. Example:

> Added `UserRepository.get` with `NotFound` / `ExternalServiceError` translation (EX-6), 5s
> timeout on the DB call (RS-1), and a `user_lookup_failed` log at the API boundary (LG-8).
> Tests cover not-found and DB-down paths. Not touched: `billing.py` swallows `Exception` at
> line 88; worth fixing separately.

## When these rules should bend

These are strong defaults, not laws. In a script, notebook, or throwaway prototype, relax
structure and logging, but never the security red lines. If you deliberately break a rule in
production code, leave a one-line comment saying why. Where the existing codebase has a
consistent convention that differs from this skill on a matter of style, follow the codebase and
mention the difference only if it causes real risk.
