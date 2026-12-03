## Summary

<!-- Briefly describe what skill or change this PR introduces, which category it belongs to, and why it is useful for the community. -->

- **Category:** <!-- e.g., architecture / engineering / qa / ux / ui / documentation / mao -->
- **Skill Name:** <!-- e.g., clean-production-python -->
- **Type:** [ ] New Skill &nbsp; [ ] Skill Improvement &nbsp; [ ] MCP Server / UI &nbsp; [ ] Documentation

## What Changed

<!-- List the files added or updated (e.g., `<category>/<skill-name>/SKILL.md`, `README.md`). -->

- 

## Testing & Verification Checklist

Please confirm you have tested your skill/changes in your own environment before requesting a review:

- [ ] **Tested in an AI coding agent:** Verified the prompt/skill produces accurate, repeatable results on real tasks in your own environment (e.g., Claude Code, Antigravity, Windsurf, Cursor, or Devin).
- [ ] **Skill folder structure:** Placed under `<category>/<skill-name>/` with both `SKILL.md` and `README.md`.
- [ ] **Valid frontmatter:** `SKILL.md` includes YAML frontmatter with `name` and a clear `description` for MCP discovery.
- [ ] **MCP & test suite check:** Ran `cd mcp_server && uv run pytest` and confirmed all tests pass (and the new skill is discovered).
- [ ] **Root catalog updated:** Added the new skill to the root `README.md` table (if adding a new skill).
- [ ] **Clean & reusable:** No hardcoded local paths, secrets, API keys, or PII; instructions are project-agnostic and reusable across teams.

## Test Evidence (Optional)

<!-- Share a short note or screenshot of how you tested the skill/prompt. -->
