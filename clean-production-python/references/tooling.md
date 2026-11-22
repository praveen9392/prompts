# Tooling Reference

Contents: [Principle](#principle) · [pyproject baseline](#pyproject-baseline) · [What each ruff group enforces](#what-the-ruff-groups-enforce) ·
[Type checking](#type-checking) · [Pre-commit and CI](#pre-commit-and-ci) · [Adopting on an existing codebase](#adopting-on-an-existing-codebase) · [Good and bad configuration examples](#good-and-bad-configuration-examples)

## Principle

Rules a machine can enforce should be enforced by a machine. Humans (and Claude) spend review time on
design, error handling, and naming, not on quotes and import order. Match the project's existing tool
choices; use this as the target when setting up or tightening.

**One command to install, one to check, one to test** (clean-code E1/E2):

```
uv sync --all-extras          # or: pip install -e ".[dev]"
ruff format --check . && ruff check . && mypy src && pytest
```

## pyproject baseline

```toml
[project]
requires-python = ">=3.11"

[tool.ruff]
line-length = 100
target-version = "py311"
src = ["src", "tests"]

[tool.ruff.lint]
select = [
  "E", "W", "F",     # pycodestyle, pyflakes
  "I",               # import order
  "N",               # PEP 8 naming
  "UP",              # modern syntax
  "B",               # bugbear: mutable defaults (B006), raise without from (B904), ...
  "BLE",             # blind except
  "TRY",             # try/except anti-patterns (tryceratops)
  "SIM",             # simplifications
  "C4",              # comprehensions
  "PTH",             # pathlib over os.path
  "DTZ",             # naive datetimes
  "T20",             # print / pprint left in code
  "LOG", "G",        # logging misuse and logging format strings
  "S",               # security (bandit rules)
  "ASYNC",           # blocking calls in async code
  "PERF",            # performance anti-patterns
  "RET",             # return consistency
  "ARG",             # unused arguments
  "ERA",             # commented-out code
  "RUF",             # ruff-specific
  "PL",              # pylint subset (complexity, too many args)
  "FAST",            # FastAPI-specific checks
]
ignore = [
  "TRY003",          # long messages in exception constructors: too noisy with descriptive messages
  "PLR2004",         # magic value comparison: use judgment (NM / TY-8 cover real cases)
]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "ARG", "PLR2004", "PLR0913"]    # asserts, fixtures, many params are normal in tests
"scripts/**" = ["T20"]                                 # CLI scripts may print

[tool.ruff.lint.pylint]
max-args = 5
max-branches = 12
max-statements = 50

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.mypy]
python_version = "3.11"
strict = true
warn_unreachable = true
plugins = ["pydantic.mypy"]

[tool.coverage.run]
branch = true
source = ["app"]

[tool.coverage.report]
fail_under = 85
show_missing = true
```

Rule names change between ruff releases. If a selected code is rejected, check
`ruff rule <CODE>` / the ruff docs and adjust. Prefer selecting whole groups and ignoring specific
noisy rules over listing individual codes.

## What the ruff groups enforce

| Group | Catches (maps to this skill) |
|---|---|
| `BLE`, `TRY`, `B904` | blind `except`, `raise` without `from`, `return` in `try` bodies, verbose `raise` (EX-1, EX-4, EX-5) |
| `LOG`, `G` | wrong logger usage, f-strings and `.format` in log calls, `exc_info` misuse (LG-6, LG-7) |
| `T20` | stray `print` (RL-3) |
| `DTZ` | `datetime.now()` / `utcnow()` without timezone (RL-6, PY-7) |
| `S` | `eval`, `exec`, `pickle`, `yaml.load`, `shell=True`, hard-coded passwords, weak hashes, `requests` without timeout (S113) (RL-5, RL-4, SC-2) |
| `ASYNC` | blocking calls inside `async def` (RL-7, AS-1) |
| `B006`, `B008` | mutable default arguments, function calls in defaults (PY-1) |
| `PTH` | `os.path` string juggling (PY-6) |
| `ERA` | commented-out code (CM-2) |
| `PL`, `C90` | too many arguments / branches / statements, complexity (FN-2, FN-3) |
| `FAST` | FastAPI route and dependency mistakes |
| `I`, `UP`, `N` | import order, outdated syntax, naming (NM-9, CL-8, TY-2) |

`scripts/audit.py` in this skill covers a few semantic checks ruff does not do directly (log-and-raise
shapes, `logger.error(str(e))`, function size and nesting, `requests` calls without timeout in older
ruff versions). Run it on changed files in addition to ruff.

## Type checking

- Start with `mypy --strict` (or `pyright` in strict mode) for new code.
- Install stub packages for untyped dependencies (`types-requests`, etc.) or add per-module overrides:

```toml
[[tool.mypy.overrides]]
module = ["some_untyped_lib.*"]
ignore_missing_imports = true
```

- Every `# type: ignore` carries an error code and a reason (TY-7). Enable `warn_unused_ignores`.
- Pydantic: enable `pydantic.mypy` plugin so model fields type-check.

## Pre-commit and CI

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0        # pin to the current release you use; update periodically
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0       # pin to the current release you use
    hooks:
      - id: mypy
        additional_dependencies: [pydantic]
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.2       # secret scanning
    hooks:
      - id: gitleaks
```

(The `rev` values above are placeholders: use the latest release tags when you set this up.)

CI pipeline order (fail fast, cheapest first):

1. `ruff format --check .`
2. `ruff check .`
3. `mypy src`
4. `pytest -m "not integration"` with coverage floor
5. `pytest -m integration` (services via containers)
6. dependency audit (`pip-audit`), secret scan
7. build the image and run a smoke test of `/health/ready`

## Adopting on an existing codebase

Do not turn on everything and drown the team in 5,000 warnings.

1. Run formatter and import sorting alone first (one mechanical commit).
2. Enable high-value rules (`B`, `BLE`, `S`, `DTZ`, `ASYNC`, `T20`, `LOG`, `G`) and fix or baseline them.
   Use `ruff check --add-noqa` to baseline legacy violations with explicit `noqa` comments so new code is
   clean while old code is burned down gradually.
3. Ratchet type checking: strict for new modules, `ignore_errors = true` overrides for legacy modules that
   shrink over time.
4. Add a coverage floor at the current level and raise it when it improves.
5. Fix the red lines (RL-1 to RL-12) in code you touch; list the remaining ones in your report.

## Good and bad configuration examples

```toml
# Bad: everything silenced, so the linter proves nothing
[tool.ruff.lint]
ignore = ["E", "F", "B", "S", "BLE"]

[tool.mypy]
ignore_errors = true

# Good: strong defaults, a few documented exceptions
[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "UP", "B", "BLE", "S", "DTZ", "T20", "ASYNC"]
ignore = ["TRY003"]            # long messages in exception constructors are fine here

[tool.mypy]
strict = true
```

```python
# Bad: blanket suppressions with no reason
import os  # noqa
result = compute()  # type: ignore
except Exception:  # noqa: BLE001

# Good: specific code and a reason on the same line
result = compute()  # type: ignore[no-untyped-call]  # vendor stub missing, ticket ABC-12
except Exception:  # noqa: BLE001  # process boundary: logged once, converted to a nack
```

| Bad practice | Good practice |
|---|---|
| unpinned `rev: main` in pre-commit, no lockfile | pinned tags and a committed lockfile |
| formatting debates in review | `ruff format` in pre-commit and CI |
| coverage threshold of 100 percent, or none at all | branch coverage with a realistic floor that only goes up |
| "fix all warnings" in one giant commit | formatter-only commit first, then ratchet rules gradually |
| tests and linters run only on the developer's machine | the same commands run in CI, cheapest first |
