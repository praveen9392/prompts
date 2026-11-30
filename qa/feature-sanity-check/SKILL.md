---
name: feature-sanity-check
description: Sanity-check an existing feature end-to-end — trace happy path and edge cases, verify it works as expected, and report a red signal (broken) or green signal (good).
---

# Feature Sanity Check

Verify an existing feature actually works end-to-end. Trace the full flow, check happy path and edge cases, and give a clear red or green signal.

## Workflow

1. **Identify the feature** — From the 1-2 line prompt, locate the entry point (API route, service method, scheduler job). Read the code, follow the call chain to the bottom (repo, DB, side effects).
2. **Map the scenarios** — List the happy path and the realistic edge cases for this feature. Examples:
   - Happy path: normal input, expected output, expected state change.
   - Edge cases: missing/invalid input, empty state, not-found, already-done, concurrent/locked state, failure mid-way, retry, rollback, partial success.
3. **Trace each scenario** — Walk the code path for each scenario. Confirm:
   - Inputs are validated.
   - State transitions are correct.
   - Errors are handled (not swallowed).
   - Side effects (DB writes, git push, logs, audit) happen in the right order.
   - Rollback / cleanup works on failure.
4. **Verify with tests** — Run the existing tests covering this feature. If a scenario is untested, note it. Do not write new code unless asked.
5. **Signal** — Report the verdict:
   - 🟢 **Green** — feature works end-to-end across happy path and edge cases. State what was verified.
   - 🔴 **Red** — feature is broken or has a gap. State the scenario, the broken path, and the root cause.

## Rules

- Read the real code. Do not assume behavior from names or docs.
- Trace the full chain: API -> service/builder -> repo -> schema -> side effects.
- Check edge cases that actually matter for this feature, not invented ones.
- Reuse existing tests to confirm; do not modify code unless explicitly asked.
- If something looks risky but is not clearly broken, flag it as a warning, not red.
- Stay within the requested feature. Do not sanity-check unrelated code.

## Output Format

End with a clear, scannable verdict:

```
Feature: <name>

Scenarios checked:
- Happy path: <one-line result>
- Edge case <name>: <one-line result>
- Edge case <name>: <one-line result>

🟢 GREEN — <one-line summary of why it works>
```

or

```
Feature: <name>

Scenarios checked:
- Happy path: <one-line result>
- Edge case <name>: <one-line result>

🔴 RED — <scenario that fails>
  Path: <file/function> -> <file/function>
  Root cause: <why it breaks>
  Fix hint: <short suggestion>
```

Warnings (not red): list separately as `⚠️ <scenario>: <risk>`.

## Final Rule

Trace the real code, check what matters, give an honest red or green.