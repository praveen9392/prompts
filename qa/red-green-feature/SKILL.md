---
name: red-green-feature
description: Implement a feature from a 1-2 line prompt using TDD — write a failing test (red), make it pass (green), and confirm the feature works as expected.
---

# Red-Green Feature

Turn a 1-2 line feature prompt into a working, tested feature.

## Workflow

1. **Understand** — Read the prompt. Explore the codebase to find the right module, service, repo, and existing patterns. Reuse what exists; do not invent parallel abstractions.
2. **Red** — Write a failing test that captures the expected behavior. Run it; confirm it fails for the right reason (not a setup error).
3. **Green** — Implement the smallest change that makes the test pass. Run the test; confirm it passes.
4. **Signal** — Report the result:
   - 🔴 **Red** = failing test written, reason stated.
   - 🟢 **Green** = test passing, feature works as expected.
5. **Verify** — Run the relevant test file and a quick lint/typecheck if available. Do not break existing tests.

## Rules

- One feature at a time. Stay in scope.
- Follow existing repository conventions (naming, layering, logging, error handling).
- Reuse existing services/repos/helpers. Extend before rewriting.
- Do not change unrelated code or behavior.
- Tests must reflect real expected behavior, not implementation details.
- If the prompt is ambiguous, pick the most sensible interpretation and state the assumption.

## Output Format

End the task with a clear signal:

```
🔴 RED: <test name> — <why it failed>
🟢 GREEN: <test name> — <what now passes>
```

If only red is requested (draft the test, stop before implementing), say so and stop.

## Final Rule

Small change, real test, clear signal.
