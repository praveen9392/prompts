# The Effective Setup: Three Layers

How to use the `clean-production-python` skill effectively across your project, team, and AI coding assistants.

---

## Layer 1: Put the skill in the repo

Unzip or place the skill into the project—for example at `.agents/skills/clean-production-python/`, and symlink it to `.claude/skills/clean-production-python/` for Claude Code. Committing it ensures every teammate and every AI agent gets the exact same copy.

---

## Layer 2: Add a short always-on rules file

This is what makes the skill apply consistently to every task. AI tools read `AGENTS.md` (or `CLAUDE.md` in Claude Code) at the start of every session without being asked.

> **Note:** Antigravity, Devin, and open-source agents (such as OpenCode) read `AGENTS.md`, and Claude Code reads `CLAUDE.md`. A line like `@AGENTS.md` inside `CLAUDE.md` keeps them in sync (verify each tool's documentation).

Keep the rules file concise (~300–500 tokens):

```markdown
# Python rules (always apply)
For ANY Python change, first read .agents/skills/clean-production-python/SKILL.md
and the references it points to for the topic (exceptions, logging, design, ...).

Non-negotiable:
- No bare/silent except; raise `from exc`; log an error once at the boundary
- No print(); use a module logger with structured fields
- Every network/DB/subprocess call has a timeout
- No secrets or PII in code, logs, or errors
- Comments: single `# why`, no banner/divider comments, no commented-out code
- Type hints on public functions; no mutable defaults; timezone-aware UTC datetimes
- New error path means a new test

Before finishing, run:
  python .agents/skills/clean-production-python/scripts/audit.py <changed files>
  ruff check . && ruff format --check . && mypy src && pytest
```

This costs very little context per session. The full skill and detailed reference documentation load only when required.

---

## Layer 3: Enforce with machines

Agents drift, and tools don't.

* **Pre-commit and CI:** Run `ruff`, `mypy`, `pytest`, and `audit.py` with the configuration detailed in `references/tooling.md`. If checks fail, code cannot merge—regardless of which assistant or human wrote it.
* **Claude Code hook:** A `PostToolUse` hook in `.claude/settings.json` can run `audit.py` after every file edit. Use the pattern:
  ```bash
  python <path>/audit.py src 1>&2 || exit 2
  ```
  *(Exit code `2` sends the output back to the model to prompt an automatic self-correction. Confirm against current hooks documentation).*
* **Devin & Antigravity:** Rely on CI plus the final-step verification command outlined in `AGENTS.md`.

---

## What Each Layer Gives You

| Layer | Strength | Weakness |
| :--- | :--- | :--- |
| **Skill alone** | Full detail, patterns, and examples | The agent may skip or forget to invoke it |
| **`AGENTS.md` / `CLAUDE.md`** | Read on every session automatically | Limited capacity; only short rules fit |
| **Hooks, Pre-commit & CI** | Non-negotiable; cannot be skipped | Only catches what a linter/tool can programmatically detect |

**Use all three.** The always-on file instructs the agent to load the skill, the skill provides deep architectural and coding guidance, and machine checks prevent regressions.

---

## Practical Tips

* **Explicitly prompt when it matters:** State `"follow the clean-production-python skill"` on larger refactors or complex tasks.
* **Verify loaded rules:** Ask *"which rules did you apply?"* The report format in `SKILL.md` (e.g., rule IDs like `EX-4`, `RL-3`) makes compliance straightforward to verify.
* **Reduce token overhead:** With an always-on rules pointer, you can keep base system prompts lean, reserving the comprehensive ~3,000-token `SKILL.md` for actual implementation tasks.
