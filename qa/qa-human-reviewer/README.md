# QA Human Reviewer

Human-style QA of a web frontend: reports existing audit findings, runs the app in an isolated stack, captures every route at multiple viewports, tests like a person, fixes root causes, and verifies before/after. Requires Node and `@playwright/test` in the target frontend.

## Folder structure

```text
qa-human-reviewer/
│
├── SKILL.md
├── scripts/
│   └── capture.mjs   # multi-viewport route capture (Playwright); copy into the frontend workspace
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/qa-human-reviewer/` or `.claude/skills/qa-human-reviewer/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions (docs, manifests, commands) at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
