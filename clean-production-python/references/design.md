# Design, Naming, and Style Reference

Contents: [Naming](#naming-nm) · [Functions](#functions-fn) · [Classes and modules](#classes-and-modules-cl) ·
[SOLID](#solid-principles-in-python-sd) · [Typing](#typing-ty) · [Comments and docstrings](#comments-and-docstrings-cm) · [Pythonic correctness](#pythonic-correctness-py) ·
[Clean Code rules adapted for Python](#clean-code-rules-adapted-for-python) · [Refactoring playbook](#refactoring-playbook)

Formatting (line length, quotes, import order, trailing commas) is the formatter's job. Run
`ruff format` and `ruff check --fix` and do not argue about it in review.

## Naming (NM)

| ID | Rule |
|---|---|
| NM-1 | Names reveal intent: `overdue_invoices`, not `lst2`. If a name needs a comment, rename it. |
| NM-2 | Name length matches scope. `i` in a 3-line loop is fine. A module-level constant or a public function needs a descriptive name. |
| NM-3 | Booleans read as yes/no questions: `is_active`, `has_permission`, `should_retry`, `can_edit`. No negations in names (`is_not_valid`). |
| NM-4 | Functions are verbs (`calculate_tax`, `fetch_user`), classes and variables are nouns (`TaxCalculator`, `user`). Use consistent verbs: pick `get`/`fetch`/`load` and `create`/`build` by meaning and stay consistent. |
| NM-5 | Do not encode types or scope: no `str_name`, `userList`, `m_count`. Type hints carry the type. |
| NM-6 | Avoid vague words: `data`, `info`, `item`, `obj`, `tmp`, `handle`, `process`, `manager`, `helper`, `utils`, `common`. A module called `utils.py` becomes a dumping ground; name modules by capability (`pricing.py`, `retry.py`). |
| NM-7 | Include units and formats where they are not obvious: `timeout_seconds`, `size_bytes`, `price_cents`, `created_at_utc`. |
| NM-8 | A name must describe side effects: `get_or_create_user`, `save_and_notify`, not `get_user` that also writes. Better: do not hide side effects. |
| NM-9 | PEP 8: `snake_case` functions/variables/modules, `PascalCase` classes, `UPPER_SNAKE` constants, `_leading_underscore` for private. Exceptions end in `Error`. |
| NM-10 | Do not shadow builtins (`id`, `type`, `list`, `dict`, `input`, `filter`, `max`). Use `user_id`, `kind`, `items`. |


### Naming: good and bad examples

```python
# Bad: vague, encoded, negated, shadows builtins
def proc(d, flag):
    lst = []
    for i in d:
        if not flag.is_not_valid:
            lst.append(i)
    return lst

str_name = "alice"          # type encoded in the name
userList = []               # camelCase, type encoded
id = 42                     # shadows builtin
timeout = 30                # seconds? milliseconds?
def get_user(uid):          # also creates the user when missing: the name lies
    ...

# Good: intent, units, yes/no booleans, no shadowing
def select_valid_orders(orders: Sequence[Order]) -> list[Order]:
    return [order for order in orders if order.is_valid]

name = "alice"
users: list[User] = []
user_id = 42
timeout_seconds = 30
def get_or_create_user(user_id: UUID) -> User:
    ...
```

| Bad | Good | Rule |
|---|---|---|
| `data`, `info`, `obj`, `tmp`, `res` | `invoice_rows`, `customer_profile`, `parsed_config` | NM-1, NM-6 |
| `is_not_active`, `no_access` | `is_active`, `has_access` (negate at the call site) | NM-3 |
| `timeout`, `size`, `price` | `timeout_seconds`, `size_bytes`, `price_cents` | NM-7 |
| `userList`, `strName`, `m_count` | `users`, `name`, `count` | NM-5, NM-9 |
| `calc()`, `do_stuff()`, `handle()` | `calculate_tax()`, `send_invoice()`, `retry_failed_jobs()` | NM-4, NM-6 |
| `UserManager`, `DataHelper`, `Processor` | `UserRepository`, `InvoiceRenderer`, `PaymentGateway` | NM-6 |
| `utils.py`, `helpers.py`, `common.py` | `pricing.py`, `retry.py`, `text_normalization.py` | NM-6, CL-12 |
| `class user_service`, `def GetUser()` | `class UserService`, `def get_user()` | NM-9 |
| `MAX = 5`, `x = 0.18` | `MAX_LOGIN_ATTEMPTS = 5`, `VAT_RATE = Decimal("0.18")` | TY-8 |
| `class ValidationErr(Exception)` | `class ValidationFailedError(Exception)` (ends in `Error`) | NM-9 |
| `def get(self)` that writes to the DB | `get_or_create(...)` or split into `get` and `create` | NM-8 |
| `list`, `type`, `id`, `input`, `filter` as variable names | `items`, `kind`, `user_id`, `raw_input`, `active_filter` | NM-10 |

Name consistency: pick one verb per concept and stay with it. `fetch_user`, `get_order`,
`retrieve_invoice`, and `load_customer` in one codebase for the same kind of read makes search and
review harder. Choose one, for example `get_*` for in-memory or cheap lookups and `fetch_*` for
remote calls, and document it in the project README.
## Functions (FN)

| ID | Rule |
|---|---|
| FN-1 | A function does one thing, at one level of abstraction. If you can describe it only with "and", split it. |
| FN-2 | Small is good, but cohesion matters more than line count. As a smell threshold: over about 40 lines, over about 4 levels of nesting, or cyclomatic complexity above about 10 deserves a second look. |
| FN-3 | Parameters: aim for 3 or fewer positional. More than about 4 is a smell. Group related values into a `dataclass`/Pydantic model, or make the rest keyword-only with `*`. Python's keyword arguments make 4 to 5 named parameters readable, so this is a guideline, not a law. |
| FN-4 | No boolean flag parameters that switch behavior (`render(page, True)`). Split into two functions, or use a keyword-only argument with a clear name when the flag is a minor modifier. |
| FN-5 | No output parameters. Return values; do not mutate arguments unless the function is clearly named and documented as a mutator (`list.sort`-style). |
| FN-6 | Separate commands from queries. A function either changes state or returns information, rarely both. |
| FN-7 | Use early returns / guard clauses to flatten nesting. Raise on invalid input at the top; keep the happy path at the left margin. |
| FN-8 | No hidden inputs: do not read globals, environment, the clock, or random state inside business logic. Inject them (`now: Callable[[], datetime]`, `settings`, `rng`). |
| FN-9 | Pure functions where possible (same input, same output, no I/O). Push I/O to the edges. |
| FN-10 | Delete dead functions and unused parameters. Version control remembers. |
| FN-11 | Do not return different types by situation (`str` or `list` or `None`). Return one type, or raise. |
| FN-12 | Prefer generators or iterators for large or lazy sequences; return concrete `list` when callers need `len` or multiple passes. |

```python
# Before: flags, nesting, hidden clock, mixed concerns
def process(order, send_email=False, test=False):
    if order:
        if order.items:
            total = 0
            for i in order.items:
                total += i.price * i.qty
            if datetime.now().hour > 17:
                total *= 1.1
            ...

# After: single purpose, injected clock, early returns, typed
def order_total_cents(order: Order, *, after_hours_surcharge: Decimal = Decimal("0")) -> int:
    if not order.items:
        raise ValidationFailed("order has no items")
    subtotal = sum(line.unit_price_cents * line.quantity for line in order.items)
    return round(subtotal * (1 + after_hours_surcharge))
```


### Functions: good and bad examples

```python
# Bad: boolean flag switches behavior
def render(page, as_pdf=False):
    if as_pdf:
        ...
    else:
        ...

# Good: two functions with honest names
def render_html(page: Page) -> str: ...
def render_pdf(page: Page) -> bytes: ...


# Bad: output parameter, mixed return types, hidden clock
def apply_discount(order, result):
    if datetime.now().weekday() == 5:
        result.append(order.total * 0.9)
        return None
    return "no discount"

# Good: returns one type, clock injected, no mutation of arguments
def discounted_total_cents(order: Order, *, today: date) -> int:
    if today.weekday() == SATURDAY:
        return order.total_cents * 90 // 100
    return order.total_cents


# Bad: arrow code, deep nesting
def can_ship(order, user):
    if order is not None:
        if order.is_paid:
            if user.is_active:
                if order.address:
                    return True
    return False

# Good: guard clauses, flat happy path
def can_ship(order: Order, user: User) -> bool:
    if not order.is_paid:
        return False
    if not user.is_active:
        return False
    return order.address is not None


# Bad: too many positional parameters
def create_user(name, email, age, country, is_admin, is_active, plan, referrer): ...

# Good: a value object plus keyword-only modifiers
@dataclass(frozen=True, slots=True)
class NewUser:
    name: str
    email: str
    age: int
    country: str
    plan: Plan = Plan.FREE

def create_user(new_user: NewUser, *, is_admin: bool = False) -> User: ...
```

A function that does "validate, then save, then email, then log" has four reasons to change.
Extract each step and let a thin orchestrating function call them in order.
## Classes and modules (CL)

| ID | Rule |
|---|---|
| CL-1 | Use plain functions and modules for stateless logic. A class with one method and no state should be a function. |
| CL-2 | Use `@dataclass(frozen=True, slots=True)` for immutable value objects; Pydantic models for data crossing a boundary (API, config, LLM output); plain classes for services with injected dependencies. |
| CL-3 | Inject dependencies through `__init__` (constructor injection). Depend on small `Protocol`s, not concrete classes. No service locators or hidden singletons. |
| CL-4 | Prefer composition over inheritance. Inherit for a real "is-a" relationship or to implement an interface; never just to reuse code. Keep hierarchies at most 2 levels deep. |
| CL-5 | Single responsibility: one reason to change. A class that talks to the DB, formats emails, and calls an API is three classes. |
| CL-6 | Hide internals: leading underscore for private; expose a small public surface; define `__all__` for package APIs. |
| CL-7 | Law of Demeter, applied sensibly: do not reach through object graphs (`order.customer.address.country.code`) in business logic. Fluent builders and query chains (`select().where().limit()`, `Path.parent.name`) are fine; they return the same kind of thing. |
| CL-8 | Imports: absolute imports; no wildcard imports; group stdlib, third-party, first-party (ruff `I`). Avoid import cycles by moving shared types down a layer, not by inline imports. |
| CL-9 | No import-time side effects (no network, no DB connect, no reading env, no starting threads at import). Build things in factory functions or `lifespan`. |
| CL-10 | Layering for services: `api` (transport) → `services` (use cases) → `domain` (rules, pure) → `adapters`/`repositories` (I/O). Dependencies point inward; domain never imports FastAPI, SQLAlchemy, or boto3. |
| CL-11 | Module-level mutable globals are a smell. If you need shared state, put it in an object that is created at startup and passed in. |
| CL-12 | Keep modules cohesive and under a few hundred lines. Split by capability, not by type (`models.py`, `helpers.py`). |

Suggested layout for a FastAPI service:

```
src/app/
  main.py              # create_app(), lifespan, wiring only
  settings.py          # pydantic-settings, get_settings()
  logging_config.py
  errors.py            # AppError hierarchy
  api/                 # routers, request/response schemas, error handlers, dependencies
  services/            # use cases; orchestrate domain + adapters
  domain/              # pure business rules and value objects
  adapters/            # DB repositories, HTTP clients, LLM clients, queue clients
tests/                 # mirrors src layout; unit/ and integration/ split
```


## SOLID principles in Python (SD)

SOLID is a set of heuristics for keeping code easy to change. In Python they are lighter than in
Java: duck typing, first-class functions, and `Protocol` often replace heavy class machinery.
Apply a principle when it removes a real pain, not as ceremony.

| ID | Principle | Python-flavored rule |
|---|---|---|
| SD-1 | **S**ingle Responsibility | A module, class, or function has one reason to change. Separate "what the business decides" from "how it is stored, sent, or displayed". |
| SD-2 | **O**pen/Closed | Add behavior by adding code (a new strategy, a new handler registered in a dict), not by editing a growing `if/elif` chain. Do not build extension points before a second case exists. |
| SD-3 | **L**iskov Substitution | A subclass or `Protocol` implementation must honor the parent contract: same argument meaning, same return type, no new exceptions the caller does not expect, no stronger preconditions. |
| SD-4 | **I**nterface Segregation | Depend on small `Protocol`s that describe only what the caller needs (`Reader`, `Clock`), not a fat `Repository` with 20 methods. |
| SD-5 | **D**ependency Inversion | High-level logic depends on abstractions it owns (a `Protocol`), and adapters (DB, HTTP, SDKs) implement them. Wire concrete classes at the entry point. |

### Single Responsibility

```python
# Bad: one class queries the DB, builds HTML, sends email, and logs
class InvoiceService:
    def send_monthly_invoice(self, customer_id):
        row = psycopg2.connect(DSN).cursor().execute("SELECT ...").fetchone()
        html = "<html>" + row[0] + "</html>"
        smtplib.SMTP("mail").sendmail("a@b.c", row[1], html)

# Good: each part changes for its own reason, the use case just orchestrates
class InvoiceService:
    def __init__(self, invoices: InvoiceRepository, renderer: InvoiceRenderer, mailer: Mailer) -> None:
        self._invoices = invoices
        self._renderer = renderer
        self._mailer = mailer

    def send_monthly_invoice(self, customer_id: UUID) -> None:
        invoice = self._invoices.latest_for(customer_id)
        self._mailer.send(to=invoice.customer_email, body=self._renderer.render(invoice))
```

### Open/Closed

```python
# Bad: every new payment method edits this function
def fee_cents(method: str, amount_cents: int) -> int:
    if method == "card":
        return amount_cents * 29 // 1000 + 30
    elif method == "bank":
        return 50
    elif method == "wallet":
        return amount_cents * 15 // 1000
    raise ValueError(method)

# Good: new methods are new entries, existing code is untouched
FEE_RULES: Mapping[PaymentMethod, Callable[[int], int]] = {
    PaymentMethod.CARD: lambda amount: amount * 29 // 1000 + 30,
    PaymentMethod.BANK: lambda amount: 50,
    PaymentMethod.WALLET: lambda amount: amount * 15 // 1000,
}

def fee_cents(method: PaymentMethod, amount_cents: int) -> int:
    return FEE_RULES[method](amount_cents)
```

Use a class hierarchy only when each case also carries its own state or several methods.
A dict of functions or a `match` statement is usually enough.

### Liskov Substitution

```python
# Bad: subclass breaks the contract (callers expect save() to persist)
class ReadOnlyRepository(UserRepository):
    def save(self, user: User) -> None:
        raise NotImplementedError("read only")

# Good: do not force a "read-write" interface on a read-only thing
class UserReader(Protocol):
    def get(self, user_id: UUID) -> User: ...

class UserWriter(Protocol):
    def save(self, user: User) -> None: ...
```

Warning signs: `isinstance` checks on a base type to special-case a subclass, overridden methods
that raise `NotImplementedError`, or a subclass that ignores an argument the base honors.

### Interface Segregation

```python
# Bad: a report generator only reads, but depends on everything
class Storage(Protocol):
    def read(self, key: str) -> bytes: ...
    def write(self, key: str, data: bytes) -> None: ...
    def delete(self, key: str) -> None: ...
    def list_keys(self, prefix: str) -> list[str]: ...

def build_report(storage: Storage) -> Report: ...

# Good: depend on the one capability you use (fakes in tests become trivial)
class BlobReader(Protocol):
    def read(self, key: str) -> bytes: ...

def build_report(source: BlobReader) -> Report: ...
```

### Dependency Inversion

```python
# Bad: domain logic imports and constructs the vendor SDK
import boto3

def archive_invoice(invoice: Invoice) -> None:
    boto3.client("s3").put_object(Bucket="invoices", Key=invoice.id, Body=invoice.pdf)

# Good: domain owns the Protocol; the adapter implements it; main() wires them
class InvoiceArchive(Protocol):
    def put(self, invoice_id: str, content: bytes) -> None: ...

def archive_invoice(invoice: Invoice, archive: InvoiceArchive) -> None:
    archive.put(invoice.id, invoice.pdf)

class S3InvoiceArchive:                       # lives in adapters/
    def __init__(self, client: S3Client, bucket: str) -> None:
        self._client, self._bucket = client, bucket

    def put(self, invoice_id: str, content: bytes) -> None:
        self._client.put_object(Bucket=self._bucket, Key=invoice_id, Body=content)
```

Over-application is also a smell: one-method interfaces for classes that will only ever have one
implementation and no test double, factories that build one thing, and abstract base classes
nobody subclasses. If there is no second implementation and no test that needs a fake, wait.

## Typing (TY)

| ID | Rule |
|---|---|
| TY-1 | All public functions, methods, and module-level variables are annotated. Private helpers should be too; it is cheap. |
| TY-2 | Use modern syntax (Python 3.10+): `list[str]`, `dict[str, int]`, `X | None`, `type` aliases. Import `Callable`, `Iterable`, `Mapping`, `Sequence` from `collections.abc`. |
| TY-3 | Accept general types, return specific ones: parameters as `Sequence`/`Mapping`/`Iterable`, returns as `list`/`dict`. |
| TY-4 | Avoid `Any`. If unavoidable, confine it to one adapter and convert to a real type immediately. Prefer `object`, generics, or `TypedDict` over `Any`. |
| TY-5 | Use `Protocol` for structural interfaces, `Literal` and `StrEnum` for closed sets of values, `NewType` for IDs that must not be mixed, `Final` for constants, `TypedDict`/Pydantic for structured dicts. |
| TY-6 | `Optional` is a design decision. Prefer non-optional parameters and return values; make "may be absent" explicit and handle it at the call site. |
| TY-7 | No `# type: ignore` without a specific error code and a reason (`# type: ignore[arg-type]  # lib stub is wrong`). |
| TY-8 | Magic strings and numbers become `Enum`/`StrEnum`/named constants: `Status.ACTIVE`, `MAX_RETRIES = 4`. |
| TY-9 | Run the type checker in CI and keep it green. `mypy --strict` for new projects; ratchet gradually for old code. |


### Typing: good and bad examples

```python
# Bad: untyped, Any leaks everywhere, magic strings, Optional ambiguity
def load(path, mode="fast"):
    data: Any = json.load(open(path))
    if mode == "fast" or mode == "FAST":
        return data.get("items")

# Good: precise types, closed set of values, explicit absence
class Mode(StrEnum):
    FAST = "fast"
    FULL = "full"

class Catalog(BaseModel):
    items: list[Item]

def load_catalog(path: Path, *, mode: Mode = Mode.FAST) -> Catalog:
    return Catalog.model_validate_json(path.read_text(encoding="utf-8"))
```

```python
# Bad: old syntax, bare ignore, concrete parameter types
from typing import List, Dict, Optional
def total(prices: List[int]) -> Optional[Dict[str, int]]: ...
x = compute()  # type: ignore

# Good: modern syntax, general parameters, specific returns, justified ignore
def total(prices: Sequence[int]) -> dict[str, int]: ...
x = compute()  # type: ignore[no-untyped-call]  # vendor stub is missing, ticket ABC-12
```

```python
# Bad: IDs are interchangeable strings, easy to swap by mistake
def transfer(from_id: str, to_id: str) -> None: ...

# Good: distinct types make a swapped call fail in mypy
UserId = NewType("UserId", str)
AccountId = NewType("AccountId", str)
def transfer(source: AccountId, target: AccountId) -> None: ...
```
## Comments and docstrings (CM)

| ID | Rule |
|---|---|
| CM-1 | Comments explain **why** (business rule, workaround, trade-off, link to ticket or spec), never **what** the code obviously does. |
| CM-2 | No commented-out code. Delete it. No change history, authorship, or dates in comments (that is `git log`). |
| CM-3 | Delete or fix stale comments immediately. A wrong comment is worse than none. |
| CM-4 | Public modules, classes, functions, and methods have docstrings stating purpose, parameters that are not obvious, return value, and raised exceptions. Use one style (Google or NumPy) consistently. |
| CM-5 | `TODO` must carry an owner or ticket: `# TODO(JIRA-123): remove after v2 migration`. |
| CM-6 | If you feel the need to write a comment explaining a block, extract it into a function whose name is that comment. |
| CM-7 | One style for line comments: a single `#`, one space, then a short sentence or phrase (`# retry once: the API drops the first call after idle`). Inline comments need two spaces before the `#`. |
| CM-8 | No banner, divider, or decorative comments: no `# ------ utility functions ------`, `####### helpers #######`, `# ======`, `# **** SECTION ****`, ASCII boxes, or repeated `#` runs. If a file needs section dividers to be navigable, split the file. |
| CM-9 | No comments that only label a block or repeat the code (`# utility function`, `# loop over users`, `# increment i`, `# constructor`). Name things well instead (NM-1). |
| CM-10 | No shouting or noise: no ALL-CAPS comments, no exclamation marks, no emoji, no jokes, no `# end if` / `# end of class` closing markers. |
| CM-11 | Do not use triple-quoted strings as block comments. Triple quotes are for docstrings only; use `#` lines for comments. |
| CM-12 | Put the comment on its own line above the code it explains; trailing comments only for short notes (a unit, a ticket, a lint reason). Keep comments under the line length limit. |


### Comments: good and bad examples

Bad: decorative banners and labels. They add noise, rot when code moves, and are a sign that the
file wants to be split.

```python
# ------------------------------------------------------------------
# ------------------------ utility functions ------------------------
# ------------------------------------------------------------------

#################### HELPERS ####################

### utility function ###
def slugify(title: str) -> str: ...

# ==================== MAIN CLASS ====================
class Cart: ...

#*********************************
#      PRIVATE METHODS
#*********************************
```

Good: nothing at all. The names already tell the story. If you must group things, split the module
by capability (`slugs.py`, `cart.py`) instead of drawing lines inside one file.

```python
def slugify(title: str) -> str: ...

class Cart: ...
```

Bad vs good line comments:

| Bad | Why | Good |
|---|---|---|
| `#utility function` | no space, labels instead of explaining | delete it, or name the function well |
| `## increment counter` | double hash, repeats the code | delete it |
| `### TODO fix this later ###` | decoration, no owner, no ticket | `# TODO(PAY-482): drop after the v2 migration` |
| `# loop over users` above `for user in users:` | says what, not why | delete it |
| `# THIS IS VERY IMPORTANT!!!` | shouting, no information | `# order matters: discounts apply before tax (finance rule 12)` |
| `x = 5  # five` | restates the literal | `MAX_RETRIES = 5` |
| `# set timeout` above `timeout=10` | restates the code | `timeout=10,  # upstream p99 is 6 s` |
| `# Added by Sam on 2023-04-01` | history belongs in git | delete it |
| `# old_total = sum(prices)` | commented-out code | delete it, git remembers |
| `# end if` / `# end of function` | closing markers hide oversized blocks | shorten the block |
| `#fix` / `#comment` | missing space after `#` | `# fix: ...` with a real sentence |
| `"""this is a note"""` mid-function | string used as a comment | `# this is a note` |
| `# returns the user` above `def get_user()` | repeats the name | write a docstring only if it adds contract details |

Good comments explain **why**, flag a trap, or point at a spec:

```python
# Bad
# check if the user is active
if user.status == 1:
    ...

# Good: name carries the meaning, no comment needed
if user.is_active:
    ...

# Good: why, not what
# Stripe returns 429 for ~1 s after a burst; retrying immediately only extends the ban.
await asyncio.sleep(backoff_seconds)

# Good: a workaround with a link to its removal condition
# Workaround for httpx#2915 (connection reset on idle HTTP/2). Remove after upgrading to 0.28.
client = httpx.AsyncClient(http2=False)

# Good: documents a surprising business rule
# Refunds above 10_000 cents need manual approval (compliance policy CP-7).
if refund_cents > MANUAL_APPROVAL_THRESHOLD_CENTS:
    return RefundDecision.NEEDS_REVIEW
```

Docstrings: good and bad.

```python
# Bad: restates the signature, no contract information
def get_user(user_id: UUID) -> User:
    """Gets the user."""

# Bad: stale and wrong
def get_user(user_id: UUID) -> User:
    """Return user or None."""        # it raises NotFound now

# Good: purpose, non-obvious behavior, raised errors
def get_user(user_id: UUID) -> User:
    """Return the user with the given ID.

    Raises:
        NotFound: no user exists with this ID.
        ExternalServiceError: the database was unreachable after retries.
    """
```

Section comments inside a long function are a signal to extract functions (CM-6):

```python
# Bad: three comment-labelled phases
def import_orders(path):
    # read file
    ...
    # validate rows
    ...
    # save to database
    ...

# Good: the phases are named functions
def import_orders(path: Path) -> ImportReport:
    rows = read_rows(path)
    valid_rows, rejected = validate_rows(rows)
    save_orders(valid_rows)
    return ImportReport(saved=len(valid_rows), rejected=rejected)
```
## Pythonic correctness (PY)

These are the Python-specific bugs that clean-code lists written for Java miss.

| ID | Rule |
|---|---|
| PY-1 | Never use mutable default arguments (`def f(x=[])`). Use `None` and create inside, or `field(default_factory=list)`. |
| PY-2 | Late-binding closures: lambdas in loops capture the variable, not the value. Use a default argument (`lambda i=i: ...`) or `functools.partial`. |
| PY-3 | Compare with `==`; use `is` only for `None`, `True`, `False`, and sentinels. |
| PY-4 | Truthiness traps: `if not value` treats `0`, `""`, `[]`, and `None` the same. Write `if value is None` when `None` is the actual question. |
| PY-5 | Use context managers (`with`) for files, locks, DB sessions, HTTP clients, temp dirs. Write your own with `@contextmanager` or `__enter__`/`__exit__`. |
| PY-6 | `pathlib.Path` over `os.path` string juggling. Always pass `encoding="utf-8"` to `open()`/`read_text()`. |
| PY-7 | Time: use timezone-aware datetimes. `datetime.now(UTC)`, never `datetime.utcnow()` (deprecated) or naive `datetime.now()`. Store UTC, convert at the edges with `zoneinfo`. Use `time.monotonic()` / `perf_counter()` for durations. |
| PY-8 | Money and exact decimals: `Decimal` or integer cents, never `float`. |
| PY-9 | `zip(a, b, strict=True)` when lengths must match. `enumerate(items, start=1)` instead of manual counters. |
| PY-10 | Comprehensions for simple transforms; a plain loop when it needs more than one condition or side effects. No nested comprehensions beyond two levels. |
| PY-11 | f-strings for building strings; `%s`-style lazy args for stdlib logging (see LG-6). |
| PY-12 | Do not modify a collection while iterating over it. Iterate over a copy or build a new one. |
| PY-13 | `functools.lru_cache`/`cache` on methods holds `self` alive and caches across instances; use it on module-level pure functions, or a per-instance cache. Never cache functions with side effects or unhashable inputs. |
| PY-14 | `dict.get`/`setdefault`/`defaultdict` instead of check-then-set. `in` on a `set` for membership, not a `list`. |
| PY-15 | Do not catch-and-reinvent standard library features: `collections.Counter`, `itertools`, `functools`, `statistics`, `shlex`, `secrets`, `uuid`, `urllib.parse`, `enum`. |
| PY-16 | Use `__slots__`/`dataclass(slots=True)` only when you create very many instances; do not micro-optimize without a profile. |
| PY-17 | Use `secrets` for tokens and `hmac.compare_digest` to compare secrets. `random` is not for security. |
| PY-18 | `subprocess.run([...], check=True, capture_output=True, timeout=...)` with a list, never `shell=True` with interpolated input. |
| PY-19 | Avoid `global`, `nonlocal` games, and monkey-patching in production code. |
| PY-20 | Use `logging`/`warnings` and exceptions to communicate problems; never `sys.exit()` from library code (only from `main`). |


### Pythonic correctness: good and bad examples

```python
# Bad: mutable default, shared across calls
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags

# Good
def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    return [*(tags or []), tag]


# Bad: naive and deprecated datetimes
created = datetime.utcnow()
now = datetime.now()

# Good: aware UTC, monotonic for durations
created = datetime.now(UTC)
start = time.monotonic()


# Bad: float money
total = 0.1 + 0.2             # 0.30000000000000004

# Good
total_cents = 10 + 20


# Bad: unclosed file, implicit encoding, os.path juggling
f = open(os.path.join(base, "data.txt"))
text = f.read()

# Good
text = (Path(base) / "data.txt").read_text(encoding="utf-8")


# Bad: truthiness trap (0 is a valid retry count)
if not retries:
    retries = 3

# Good
if retries is None:
    retries = 3


# Bad: shell injection and no timeout
subprocess.run(f"convert {filename} out.png", shell=True)

# Good
subprocess.run(["convert", filename, "out.png"], check=True, capture_output=True, timeout=30)


# Bad: late-binding closure, all callbacks use the last i
callbacks = [lambda: print(i) for i in range(3)]

# Good
callbacks = [partial(print, i) for i in range(3)]


# Bad: check-then-set, list membership
if key not in cache:
    cache[key] = []
cache[key].append(value)
if name in ["a", "b", "c"]: ...

# Good
cache.setdefault(key, []).append(value)
if name in {"a", "b", "c"}: ...
```
## Clean Code rules adapted for Python

The classic "Clean Code" catalog (C1-C5, E, F, G1-G36, N, T) was written for Java. Most of it holds. Adjust these:

| Original advice | In Python |
|---|---|
| Max 3 arguments (F1) | Guideline. Keyword-only arguments and dataclasses make 4 to 5 readable. More than that means missing an object. |
| No flag arguments (F3) | Right for behavior-switching flags. A keyword-only `*, strict: bool = False` that tweaks validation is acceptable. |
| One assert per test (T) | Prefer **one behavior per test**. Several asserts on one outcome are fine. |
| Polymorphism over if/else (G23) | Often `match`, a dict of handlers, or a small `Protocol` is simpler than a class tree. Use polymorphism when behavior varies by type and keeps growing. |
| Law of Demeter, one dot (G36) | Aim at train wrecks through domain objects, not at fluent APIs or `Path`/`pandas`/ORM chains. |
| Getters and setters | Use plain attributes. Add a `@property` when you need validation or computation. |
| Interfaces for everything | Duck typing plus `Protocol`s where a boundary needs a contract (repositories, clients). |
| Checked exceptions / error codes | Exceptions, with a hierarchy (see `exceptions.md`). |
| Type encodings (Hungarian) | Type hints replace them. |
| Wildcard imports | Banned in Python (PEP 8). |
| Boy Scout Rule | Leave touched code cleaner. Do not widen scope: unrelated refactors belong in a separate change. |

## Refactoring playbook

When you improve existing code, do it in small steps with tests green between steps:

1. Add characterization tests if there are none.
2. Rename for intent.
3. Extract functions to separate levels of abstraction.
4. Replace flags, magic numbers, and string constants with enums and named constants.
5. Inject I/O and time to make logic pure and testable.
6. Fix error handling and logging at boundaries (see `exceptions.md`, `logging.md`).
7. Remove dead code and unused imports.

Do not mix a refactor with a behavior change in one commit. Mention any behavior change explicitly.
