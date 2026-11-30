---
name: safe-feature-implementation
description: Safe feature implementation for any codebase — understand the existing flows, trace end-to-end, reuse existing services/repositories, extend before rewriting, preserve behavior and contracts, and verify with the project's own tests before finishing. Use when adding or changing functionality in an existing project.
---

# Safe Feature Implementation

## Purpose

Implement features safely in the current codebase: **add functionality without breaking existing behavior, maximize reuse, introduce new code only when genuinely necessary.**

Follow clean-code principles, existing project conventions, SOLID, and the Open/Closed Principle.

> **Project discovery first.** Paths, layer names, and tool names below are illustrative. Before applying this skill, read the project's `CLAUDE.md` / `AGENTS.md` / `README`, build manifests (`pyproject.toml`, `package.json`, etc.), and the folder layout to learn the real module structure, logger, error types, config, migration tool, and test/lint commands. Substitute the project's actual equivalents wherever an example appears.

---

## 1. Understand Before Implementing

Do **not** start coding immediately. First understand:

1. The feature being requested
2. Expected business behavior
3. Existing implementation related to the feature
4. Existing data flow
5. Existing APIs and contracts
6. Existing services and utilities
7. Existing database models and relationships
8. Existing state/status transitions (however the project models them: enums, lookup tables, constants)
9. Existing tests
10. Existing error-handling and logging patterns

### Trace the relevant flow end-to-end

Identify the main flows of this codebase (see `CLAUDE.md` / `AGENTS.md` / README / architecture docs). Identify which one the feature touches and trace it. A typical layered flow looks like this (adapt to the project's real layers):

```
API / Router (e.g. <module>/api.py)
    ↓
Builder / Service (e.g. <module>/service.py, *_builder.py)
    ↓
Repository (e.g. <module>/repo.py, *_repo.py)
    ↓
ORM / Schema (e.g. schema/*.py)
    ↓
External Services / Runtime (e.g. git, secret manager, orchestrator, scheduler, message queue)
```

Also trace related: models → schemas → validators → services → repositories → background jobs / schedulers → events / event bus → status updates → API responses → tests.

Do not assume the feature affects only the file mentioned in the ticket.

---

## 2. Analyze the Existing Codebase

Search for existing functionality to reuse. Look for:

- Existing methods with similar behavior
- Existing services (e.g. `OrderService`, `DeploymentRecordService`, `UserProfileService`)
- Existing repositories (e.g. `OrderRepository`, `DeploymentScopeRepository`)
- Existing validators / processors
- Existing status handling (enums, lookup values, constants)
- Existing error handling (the project's exception hierarchy, e.g. `ServiceError`, `NotFoundError`, `InvalidPayloadError`)
- Existing logging (the project's configured logger — structured, not `print()`)
- Existing configuration (settings module / config classes / env handling)
- Existing helper functions (utility / common modules)
- Existing background jobs (schedulers, workers, queues)
- Existing deployment/runtime logic (integration and infrastructure services)
- Existing tests covering related behavior

### Reuse priority

```
1. Reuse existing method directly
2. Extend existing method safely (backward-compatible)
3. Extract common logic into reusable method
4. Add a new method only when required
5. Add a new abstraction/module only when genuinely necessary
```

Never duplicate an existing implementation.

---

## 3. Preserve Existing Behavior

Before modifying an existing method, determine:

- Who currently calls it?
- What inputs/outputs/side effects does it have?
- Which APIs depend on it?
- Which background jobs depend on it?
- Which tests depend on it?
- Are there hidden assumptions?

Prefer **existing behavior + new behavior for the new condition** over **replace existing behavior**.

If a method is used by multiple flows, keep changes backward compatible.

---

## 4. Follow the Open/Closed Principle

Prefer extending existing services over rewriting:

```
Existing Service
    ├── Existing Flow
    └── New Flow
```

Do not create duplicates like `create_item()` + `create_item_for_new_feature()` when the existing method can be safely generalized.

If adding a parameter: provide a backward-compatible default, keep it readable, avoid boolean-parameter explosions, consider an options object when complexity warrants it.

---

## 5. Perform Impact Analysis

Before coding, identify what could be affected:

### API
- Request/response schema (the project's request/response models)
- Validation, HTTP status codes
- Existing consumers (frontend, other services, sync jobs, third-party integrations)
- Backward compatibility

### Database
- Models / schema definitions
- Relationships, foreign keys, queries
- Constraints, transactions
- Existing data compatibility
- **Migrations** — find where the project's migration tool and config live (they may not be at the repo root)

### Services
- Existing service methods, shared methods, business rules, side effects

### Background Processing
- Scheduled / background jobs
- Event bus, pub/sub, streaming endpoints (SSE, websockets)
- Multi-step workflows, approval gates, state machines

### State Management
- How status fields are modeled (enums, lookup-table FKs, constants) — follow the existing approach
- Status fields such as `deployment_status`, `onboarding_status`, `version_status`, `scope_status`
- State transitions, flags (`is_active`, `is_deleted`, `is_ready_to_deploy`, `removal_in_progress`)
- Retry behavior, failure states

### External Systems
- Version control / GitOps integrations
- Secret managers
- Package/chart registries, container orchestrators and their config
- Authentication / authorization providers and middleware

### UI / Consumers
If an API contract changes, check whether the frontend or any other consumer depends on the existing response.

---

## 6. Identify Hidden Dependencies

For every changed piece of code, ask: *"If I change this, what else could behave differently?"*

Search all references before modifying shared code.

```
Changed model field → queried? serialized? filtered? used for status? permissions?
Changed service method → who calls it? background jobs? batch flows? retry paths?
Changed status → who reads/writes it? which transitions depend on it? UI? deployment?
```

Do not stop after finding the direct caller.

---

## 7. Implementation Strategy

1. Identify the smallest safe change
2. Reuse existing implementation wherever possible
3. Modify existing code only where required
4. Add new code only where existing code cannot safely support the requirement
5. Keep responsibilities separated (API → Service/Builder → Repo → Schema)
6. Avoid unnecessary abstractions, speculative refactoring, unrelated cleanup

---

## 8. Clean Code Requirements

### Naming
Use descriptive names. Bad: `data`, `res`, `obj`, `tmp`, `flag`. Prefer: `deployment_record`, `customer_mapping`, `deployment_status`, `is_shared_deployment`.

### Layering (follow the project's convention; typical example)
- **API layer** (e.g. `api.py`): HTTP only, thin handlers
- **Service/Builder layer**: business logic only
- **Repository layer** (e.g. `repo.py`): data access only
- **Schema layer**: ORM models only

Controllers must be thin — call `service.create_item(request)`, not inline validation+database+deployment.

---

## 9. Logging

Use the project's configured logger (find it in the config/logging module). Do not use `print()`.

Prefer structured context:
```
logger.info("Deployment started", extra={"customer_id": customer_id, "item_id": item_id})
```

**Never log**: passwords, tokens, secrets, API keys, personal data, secret-manager values.

Levels: `DEBUG` (diagnostic), `INFO` (lifecycle), `WARNING` (recoverable), `ERROR` (failures).

Do not add excessive logging.

---

## 10. Comments

Comments explain **why**, not **what**.

Good:
```python
# Preserve the deployment record so deployment history remains auditable
# even after the customer mapping is removed.
status = COMPLETED
```

Add comments when: business logic is non-obvious, a workaround exists, a DB relationship is subtle, a status transition has implications, shared deployment behavior needs explanation, a concurrency decision is intentional.

Do not comment obvious code. Do not add or remove comments unless asked.

---

## 11. Error Handling

Follow the project's patterns. Do not silently swallow errors. (The example below is illustrative; use the project's own exception types and logger.)

```python
try:
    deployment = get_deployment(deployment_id)
    return execute_deployment(deployment)
except DeploymentNotFoundError:
    logger.error(f"Deployment {deployment_id} not found")
    raise
except DeploymentExecutionError as exc:
    logger.error(f"Failed to execute deployment {deployment_id}: {exc}")
    raise
except Exception as exc:
    logger.error(f"Unexpected error: {exc}")
    raise ServiceError(f"Unexpected error: {exc}") from exc
```

Catch specific exceptions (e.g. database errors such as `SQLAlchemyError`, `IntegrityError`, `UniqueViolation`, plus `ValidationError`, `NotFoundError`, `ServiceError`). Add context to re-raised errors. Do not expose internal details through API errors.

---

## 12. Transactions and Data Consistency

When a feature changes multiple related records, use transactions correctly. Use the project's existing transaction mechanism (e.g. session `commit()` / `rollback()`, unit-of-work, or transaction decorators).

Avoid leaving the system in a partially updated state. Consider: transaction boundaries, rollbacks, partial failures, retries, idempotency, concurrent requests.

---

## 13. Concurrency and Race Conditions

For operations involving deployments, instances, replica counts, shared resources, mapping removal, or status transitions — explicitly consider concurrent requests.

Reuse existing: locks, transactions, idempotency, DB constraints, status checks, retry mechanisms. Only introduce new concurrency controls when necessary.

---

## 14. Shared Resource Safety

Many systems have **shared resources** — e.g. one `deployment_group_id` mapping to a single release / pod / record used by multiple tenants or consumers. Prefer treating sharing as a derived fact (count the consumers) rather than a boolean column.

Before deleting, stopping, scaling, or modifying a shared resource:
```
Identify resource → Find all consumers → Determine if shared → Only modify if safe
```

The removal of one consumer's mapping must never break another consumer's active resource. Use the project's existing queries/repository methods to count consumers of a resource.

---

## 15. API Changes

Before creating a new endpoint or changing an existing API:
1. Search for an existing endpoint that can support the behavior
2. Check whether the existing request/response contract can be extended safely
3. Check frontend and other consumers
4. Preserve backward compatibility

Respect the project's API versioning, route prefixes, and feature flags. Follow any existing audit-logging convention for write operations (e.g. an audit decorator or middleware).

---

## 16. Database Changes

Do not modify the schema unless required. Verify whether existing schema already contains the needed info — prefer deriving from existing relationships.

If a migration is required:
- Use the project's migration command (e.g. Alembic: `alembic -c <path-to>/alembic.ini revision --autogenerate -m "describe change"`)
- Make it backward compatible where possible
- Consider existing production data, rollback, deployment ordering
- Update related models/schemas/tests
- Check the project's lint/format config for excluded paths (e.g. migrations, tests) — don't reformat them

---

## 17. Testing

Inspect existing tests for related behavior before implementing. Locate the project's test layout (e.g. unit vs integration directories and which run in pre-commit/CI).

Add or update tests for:
- **Existing behavior** — ensure existing scenarios still work
- **New behavior** — cover the requested feature
- **Edge cases** — failure and boundary conditions
- **Regression** — flows most likely to be affected

Scenario matrix for multi-branch features:
```
Scenario                     Expected Result
-------------------------------------------------
Existing flow                 unchanged
New valid request             succeeds
Invalid request               validation error
Shared resource               safe behavior
Resource not found            correct error
Already completed             idempotent behavior
Partial failure               consistent state
Concurrent request            safe behavior
```

Run the project's unit test command (the pre-commit/CI scope), e.g. `pytest <unit-test-dir>`. Disable coverage for speed where the project allows it, e.g. `pytest -o addopts=""`.

Do not write tests only for the happy path.

---

## 18. Before Coding — Produce an Implementation Plan

Provide a concise plan:
- **Current Flow** — how the existing system works
- **Required Change** — what the feature needs
- **Reusable Code** — existing classes/functions/modules to reuse
- **Files to Modify** — exact files and why
- **New Files** — only genuinely required
- **Risks** — potential regressions or side effects
- **Test Plan** — what scenarios will be tested

If the user asks for immediate implementation, perform this analysis internally and proceed with the same reasoning.

---

## 19. During Implementation

Implement incrementally:
```
1. Models / schema changes (+ migration)
2. Shared reusable logic (utility modules)
3. Business/service logic
4. Repository/query changes
5. API changes
6. Background/event changes
7. Tests
8. Logging/error handling
9. Integration validation
```

After each meaningful change, verify existing callers remain compatible.

---

## 20. Do Not Over-Engineer

Avoid: unnecessary design patterns, new frameworks, new abstractions for one use case, duplicate services/repositories, premature optimization, unrelated refactoring, renaming unrelated code, large-scale restructuring.

> **The smallest clean change that correctly implements the feature and preserves existing behavior.**

---

## 21. Do Not Break Existing Contracts

Be careful with: API response fields, status codes, existing lookup enum values, DB fields, method signatures, event payloads, job contracts, configuration, frontend assumptions.

If a breaking change appears unavoidable: identify it explicitly, explain why, look for a backward-compatible alternative, do not silently introduce it.

---

## 22. Final Verification

- **Functional**: new feature works, all scenarios work, edge cases handled
- **Regression**: existing functionality unchanged, APIs compatible, flows working
- **Code Quality**: no duplicate logic, methods reused, clean naming, appropriate logging, proper error handling, no unnecessary abstractions
- **Data Integrity**: no unintended deletion, relationships valid, statuses consistent, transactions correct, audit history preserved
- **Testing**: existing tests pass, new tests pass, regression tests pass, edge cases covered

Run the project's real checks: unit tests (e.g. `pytest <unit-test-dir> -o addopts=""`) and lint/format hooks (e.g. `pre-commit run --all-files`). Discover the exact commands from the project's docs and config.

---

## 23. Final Response After Implementation

Summarize using:
- **Implementation Summary** — what was implemented
- **Existing Code Reused** — services/methods/queries/utilities reused
- **Files Changed** — for each: path, what changed, why
- **New Code** — genuinely new functionality
- **Behavior Changes** — only intentional changes
- **Backward Compatibility** — how existing functionality was preserved
- **Tests** — added/updated, scenarios covered
- **Risks / Follow-ups** — remaining risks or manual verification needed

---

## Core Rules

1. Understand first, code second
2. Existing codebase is the source of truth
3. Reuse before creating
4. Extend before rewriting
5. Follow Open/Closed Principle
6. Do not break existing behavior
7. Do not duplicate business logic
8. Add new code only when necessary
9. Keep changes focused
10. Use the project's configured logger, never `print()`
11. Comment non-obvious business decisions
12. Handle errors explicitly (specific exceptions, with context)
13. Consider transactions and concurrency
14. Protect shared resources (anything used by more than one consumer)
15. Preserve data and audit history
16. Maintain backward compatibility
17. Test both new and existing behavior
18. Follow existing project conventions over personal preference
19. Do not make unrelated refactoring changes
20. Prefer the smallest clean implementation

## Golden Rule

> **Before writing new code, prove that existing code cannot safely be reused or extended.**
