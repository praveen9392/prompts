# Testing Reference

Contents: [Principles](#principles) · [Rules TS-1 to TS-16](#rules) · [Structure](#structure) ·
[Testing errors](#testing-error-paths) · [Testing logs](#testing-logs) · [Async and FastAPI](#async-and-fastapi) ·
[Fakes vs mocks](#fakes-vs-mocks) · [Property-based and parametrized tests](#parametrized-and-property-based-tests) ·
[Good and bad test examples](#good-and-bad-test-examples)

## Principles

Tests are the safety net that makes refactoring and clean-up possible. Good tests are **fast,
deterministic, independent, readable, and focused on behavior** rather than implementation details.
Use `pytest`.

## Rules

| ID | Rule |
|---|---|
| TS-1 | Test behavior through the public interface. Do not assert on private functions or internal call sequences. |
| TS-2 | One behavior per test, named for it: `test_expired_token_is_rejected`, not `test_auth_2`. Several asserts on one outcome are fine. |
| TS-3 | Arrange, Act, Assert, visibly separated. |
| TS-4 | Cover the boundaries: empty, one, many, maximum, off-by-one, `None`, unicode, timezone edges, duplicates, very large values. |
| TS-5 | Every error path has a test: assert the exception type, `code`, and message with `pytest.raises(..., match=...)`. |
| TS-6 | Unit tests do no real I/O: no network, no real DB, no real clock, no sleeping, no randomness. Inject fakes and fixed values. |
| TS-7 | Fast: the unit suite runs in seconds. Slow tests are marked (`@pytest.mark.integration`) and run separately. |
| TS-8 | Deterministic: no order dependence, no shared mutable state between tests, seed or inject randomness, freeze or inject time. A flaky test is a bug: fix or quarantine it with a ticket, never ignore. |
| TS-9 | Use fixtures for setup, factories or builders for test data. Keep each test's data visible and minimal. |
| TS-10 | Prefer fakes (in-memory implementations of your `Protocol`s) over heavy mocking. Mock at the system boundary only (HTTP, clock, third-party SDK). |
| TS-11 | Parametrize to cover many inputs with one body: `@pytest.mark.parametrize`. |
| TS-12 | Add a regression test for every bug before fixing it. |
| TS-13 | Coverage is a diagnostic, not a goal: measure branch coverage, review uncovered lines, and enforce a floor in CI. High coverage with weak assertions is useless. |
| TS-14 | Integration tests exercise real adapters (DB via a container or a test schema, HTTP via a fake server) for the few paths where mocks would lie: queries, migrations, serialization. |
| TS-15 | Test code is production code: clear names, no copy-paste walls, no commented-out tests, no `skip` without a reason and ticket. |
| TS-16 | No logic in tests (no `if`/`for` deciding what to assert). Compute expected values by hand or from a simple independent oracle. |

## Structure

```
tests/
  unit/            # fast, pure, no I/O; mirrors src/ layout
  integration/     # real DB/HTTP fakes; marked and run separately
  conftest.py      # shared fixtures: settings, fake clock, fake repos, app client
```

```python
# pyproject.toml
[tool.pytest.ini_options]
addopts = "-ra --strict-markers --strict-config --cov=app --cov-branch --cov-fail-under=85"
markers = ["integration: touches real services (deselect with -m 'not integration')"]
asyncio_mode = "auto"      # with pytest-asyncio
filterwarnings = ["error"] # turn warnings into failures so deprecations do not rot
```

## Testing error paths

```python
import pytest

from app.errors import NotFound, ExternalServiceError


def test_get_user_raises_not_found_for_unknown_id(repo):
    with pytest.raises(NotFound, match="user .* not found") as info:
        repo.get_sync("missing-id")
    assert info.value.code == "not_found"


async def test_driver_failure_is_translated_and_keeps_cause(repo_with_broken_db):
    with pytest.raises(ExternalServiceError) as info:
        await repo_with_broken_db.get(USER_ID)
    assert isinstance(info.value.__cause__, SQLAlchemyError)   # EX-4: cause preserved
    assert info.value.retryable is True
```

Also test that the API layer converts errors correctly and never leaks internals:

```python
def test_unexpected_error_returns_generic_500_with_request_id(client, monkeypatch):
    monkeypatch.setattr("app.services.orders.create", boom)         # raises RuntimeError("secret detail")
    resp = client.post("/v1/orders", json=VALID_ORDER)
    assert resp.status_code == 500
    assert resp.headers["content-type"].startswith("application/problem+json")
    assert "secret detail" not in resp.text
    assert resp.json()["request_id"]
```

(Use `TestClient(app, raise_server_exceptions=False)` so the test sees the 500 response instead of
the re-raised exception.)

## Testing logs

```python
from structlog.testing import capture_logs


def test_fallback_is_logged_at_warning():
    with capture_logs() as logs:
        answer = ask(question, client=FailingPrimaryClient(), fallback=FakeClient())
    assert any(e["event"] == "fallback_used" and e["log_level"] == "warning" for e in logs)
```

For stdlib: `caplog.at_level(logging.WARNING)` and assert on `caplog.records`. Test that secrets do
not appear in logs for flows that handle credentials.

## Async and FastAPI

- Use `pytest-asyncio` (`asyncio_mode = "auto"`) or `anyio` for async tests.
- Use `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` for async
  API tests, or `TestClient` for simple sync ones.
- Override dependencies instead of patching: `app.dependency_overrides[get_repo] = lambda: FakeRepo()`.
- Test timeouts and cancellation with a fake that awaits `asyncio.sleep(...)` under `asyncio.timeout`.
- Do not use real sleeps. Inject a clock or patch `asyncio.sleep` for retry/backoff tests so they run instantly.

## Fakes vs mocks

```python
class FakeUserRepo:                       # implements the same Protocol as the real repository
    def __init__(self, users: dict[UUID, User] | None = None) -> None:
        self._users = users or {}

    async def get(self, user_id: UUID) -> User:
        try:
            return self._users[user_id]
        except KeyError as exc:
            raise NotFound(f"user {user_id} not found") from exc
```

A fake exercises real logic and survives refactors. A mock asserting `repo.get.assert_called_once_with(...)`
pins you to implementation. Use mocks to simulate failures at boundaries (`side_effect=httpx.ConnectTimeout`)
and for verifying a side effect that is itself the behavior (an email was sent).

Time: inject `now: Callable[[], datetime]` into code that needs it, or use `time-machine`/`freezegun`
at the edges. Randomness: inject a seeded `random.Random`.

## Parametrized and property-based tests

```python
@pytest.mark.parametrize(
    ("quantity", "expected_cents"),
    [(0, 0), (1, 500), (99, 49500), (100, 45000)],     # includes boundaries and a discount threshold
)
def test_line_total_applies_bulk_discount(quantity, expected_cents):
    assert line_total_cents(unit_price_cents=500, quantity=quantity) == expected_cents
```

Use `hypothesis` for parsers, serializers, money math, and anything with invariants ("decode(encode(x)) == x",
"result is sorted", "never negative"). It finds the inputs you did not think of.

## Good and bad test examples

```python
# Bad: vague name, many behaviors, logic in the test, real clock, no failure message
def test_1():
    for i in range(5):
        if i % 2 == 0:
            assert calc(i, datetime.now()) > 0
    assert True

# Good: one behavior, explicit data, expected value written by hand
def test_weekend_orders_get_ten_percent_discount():
    order = make_order(total_cents=1_000)

    total = discounted_total_cents(order, today=date(2025, 1, 4))   # a Saturday

    assert total == 900
```

```python
# Bad: asserts on implementation details and private functions
def test_service():
    service._validate = Mock()
    service.create(order)
    service._validate.assert_called_once()

# Good: asserts on the observable result, with a fake repository
def test_create_stores_order():
    repo = FakeOrderRepo()
    OrderService(repo).create(valid_order())
    assert repo.count() == 1
```

```python
# Bad: swallows the failure, so the test passes even if nothing is raised
def test_invalid_input():
    try:
        parse("bad")
    except Exception:
        pass

# Good: asserts the exact exception and the message
def test_parse_rejects_malformed_input():
    with pytest.raises(ValidationFailed, match="expected a number"):
        parse("bad")
```

```python
# Bad: one copy-pasted test per input
def test_discount_0(): assert discount(0) == 0
def test_discount_1(): assert discount(1) == 5
def test_discount_100(): assert discount(100) == 450

# Good: parametrized, boundaries visible
@pytest.mark.parametrize(("qty", "expected"), [(0, 0), (1, 5), (99, 495), (100, 450)])
def test_discount_applies_at_threshold(qty, expected):
    assert discount(qty) == expected
```

```python
# Bad: real sleep, real network, order dependence through a shared global
CACHE = {}

def test_fetch():
    time.sleep(2)
    CACHE["x"] = requests.get("https://example.com").text

# Good: fake client, no sleep, state created per test by a fixture
@pytest.fixture
def client() -> FakeHttpClient:
    return FakeHttpClient(responses={"/x": "ok"})

def test_fetch_returns_body(client):
    assert fetch("/x", client=client) == "ok"
```

| Bad test smell | Fix |
|---|---|
| `assert True`, no assertion, or `assert result` on a complex object | assert the specific field or value |
| name like `test_it_works`, `test_2` | `test_expired_token_is_rejected` |
| `@pytest.mark.skip` with no reason | add a reason and ticket, or delete the test |
| `time.sleep`, `datetime.now()`, `random` in the test | inject a fake clock or seed |
| commented-out tests | delete them |
| tests that only pass in a certain order | independent fixtures, no shared globals |
| every dependency mocked with `Mock()` | in-memory fakes for your own Protocols, mocks only at the system boundary |
