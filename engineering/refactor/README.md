# Safe Clean Code Refactoring

Safely refactors existing code (Google-style docstrings, concise logging, necessary comments) while preserving behavior, control flow, APIs, and business logic.

## Folder structure

```text
refactor/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/refactor/` or `.claude/skills/refactor/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
