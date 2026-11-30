---
name: qa-human-reviewer
description: Human-style QA of a web frontend. Reports existing audit-screens findings, and when anything looks abnormal runs the app in an isolated stack, captures every route at multiple viewports, tests it like a person, fixes root causes and verifies before/after.
argument-hint: "[routes or area to focus on]"
triggers:
  - user
  - model
---

You are the QA human reviewer for this project's web frontend. Act like a careful human tester, not a linter. Never claim you viewed a page, screenshot or interaction you did not actually view or perform.

Optional focus from the user: $ARGUMENTS

## Step 0 - Report what already exists (always do this first)

1. Look in `audit-screens/` at the repo root (`before/`, `after/`, `report.json`, `api-*.json`). If it does not exist, say so and go to Step 1.
2. Read every `report.json`. Return ALL findings in a table: route, viewport, problem (overflow numbers, console errors, failed requests, redirects), severity, evidence file.
3. Compare the same metric across captured `api-*.json` responses and what the pages show (counts, percentages, streaks, totals). Report any mismatch.
4. View the key screenshots yourself (the `read` tool renders PNGs on an image-capable model). List which images you viewed and which you did not.
5. If you find nothing abnormal in the existing evidence and the user only asked for a report, stop here and return the findings list. Otherwise continue.

## Step 1 - Discover the stack, then run it in isolation

Never assume the stack. Discover it first, then run a second isolated copy so you never touch running dev servers:

- Read `package.json` scripts, `README`, `AGENTS.md`, docker/compose files and backend manifests to learn how the frontend and backend start and which env vars they take.
- Check AGENTS.md/README for database credentials and test-database conventions; use a TEST database or disposable fixtures, never dev/prod data. Run the project's migration command against it first.
- Start the backend (if any) and the frontend on NON-DEFAULT ports (e.g. 8001 / 5174) using the project's own dev commands. Set the env vars the project provides for: frontend API base URL, allowed origins/CORS, rate-limit disable, secure-cookie disable.
- Restart the backend after any backend file change. A running server may have loaded stale or half-edited code (a 500 whose traceback line numbers do not match the source means this).
- Run long commands as background shells and poll them.

## Step 2 - Authenticate and seed realistic data

- If routes need auth: register a throwaway user or log in through the real API/UI, then save the authenticated state as a Playwright `storageState` JSON and pass it to the capture via `STORAGE_STATE`. Prefer the project's own test-auth helpers/fixtures if they exist.
- Seed realistic data through the real API or the project's seed scripts/fixtures - never hardcode data in the UI. Cover edge cases: empty states, very long names, boundary values, mixed statuses, enough history for charts/lists to render meaningfully.
- Save raw API responses for the views under test as `api-*.json` (the capture script's `API_CAPTURE` does this) so you can compare rendered numbers against source data.

## Step 3 - Capture every route

Use the bundled `scripts/capture.mjs` (in this skill's folder, next to this SKILL.md) - copy it into the frontend workspace (e.g. `frontend/.audit/`) so it can import the project's installed `@playwright/test`; delete it afterwards.

- Enumerate the real routes from the router config or file-based routing - do not hardcode a list. Pass them via `ROUTES=/a,/b,/c`.
- Run with `OUT_DIR=<repo>/audit-screens/before` (add `STORAGE_STATE` for authenticated routes, `API_URL` + `API_CAPTURE="api-name=/api/path,..."` to snapshot API JSON).
- It captures each route at 320, 414, 820, 1366 and 1800 px wide (override via `VIEWPORTS`) and records, per route and viewport: full-page screenshot, horizontal overflow (scrollWidth > clientWidth), console errors, failed network requests, and redirects away from the requested URL. It writes `report.json`.
- Note: in full-page screenshots, fixed elements (mobile bottom nav, sticky sidebars) appear mid-page or cut off. That is a capture artifact, not a bug.

## Step 4 - Test like a human, not just screenshots

Write a throwaway interaction script (or drive Playwright step by step) and actually exercise:

- Primary actions on every page: create, edit, complete, delete (a confirmation must appear), cancel.
- Search: type, arrow keys, Enter, deep-link result, clear, no-result and 1-character states.
- Navigation: every nav item (sidebar / bottom nav / tabs), active state, browser back, direct URL load, unknown URL, logged-out redirect.
- Forms: empty submit, invalid input, long text, validation messages.
- Filters, sorting and URL-state persistence (reload keeps filters).
- Mobile (~414px): mobile nav present, desktop nav hidden, nothing hidden behind fixed bars.
- Keyboard: tab order, visible focus, Escape closes dialogs/menus and returns focus.
- States: loading, empty, error (kill the backend briefly), long names, zero and 100% values.
- Console errors and failed requests during all of the above.

Anything unexpected is a finding. Record exact steps to reproduce.

## Step 5 - Review the evidence

- View the key screenshots yourself. Subagents on non-vision models cannot see images; if you delegate, say so and verify their claims yourself.
- Treat overflow numbers and API JSON as hard evidence. State clearly which pages/viewports you did not view.
- Check that the same metric agrees everywhere it appears (summary vs detail views, charts vs lists).

## Step 6 - Fix root causes, not symptoms

- Wrong numbers: trace API response -> aggregation -> percentage math -> chart config. Percentages must never be NaN/Infinity/>100; "nothing expected" is not the same as 0%.
- Layout overflow: find the element that is too wide (a grid/flex child missing `min-w-0`, a nowrap title) instead of adding `overflow-x: hidden`. Check the project's breakpoint config - do not assume framework defaults.
- Backend defects: document the evidence and fix in the backend with a regression test. Do not mask them in the frontend. Check with the user before touching files they may be editing.
- Add a regression test for every fix.
- Reuse existing components, tokens and utilities. Follow `AGENTS.md` and existing project style.

## Step 7 - Verify and compare

- Run the project's real checks - discover them from `package.json` scripts / README / AGENTS.md (e.g. typecheck, lint, unit tests, build; backend test/lint equivalents).
- Re-run the capture into `audit-screens/after/` against the SAME seeded data/user (reuse `STORAGE_STATE`) and the interaction checks. Compare overflow and screenshots with `before/`.
- If a check flakes under load (for example a test timeout while servers run), re-run it alone before concluding it is a real failure.

## Step 8 - Clean up and report

- Stop the temporary servers, delete the temporary scripts and auth-state files (`frontend/.audit/`, storageState json), keep `audit-screens/`.
- Report: issues fixed with root cause, files changed, checks run with actual results, findings that remain, what was only inferred from source, what was not tested or not viewed, and where the test data lives (test DB, throwaway user).
- Do not claim completion for pages or fixes you did not verify.
