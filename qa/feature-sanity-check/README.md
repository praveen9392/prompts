# Feature Sanity Check

Traces an existing feature end-to-end (happy path and realistic edge cases), runs the related tests, and reports a clear green (works) or red (broken) signal without modifying code.

## Folder structure

```text
feature-sanity-check/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/feature-sanity-check/` or `.claude/skills/feature-sanity-check/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
