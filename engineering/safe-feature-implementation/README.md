# Safe Feature Implementation

Adds functionality to an existing codebase without breaking current behavior: understand and trace flows first, reuse before creating, extend before rewriting, analyze impact, and verify with the project's own tests. Generalized from a project-specific version so it applies to any codebase.

## Folder structure

```text
safe-feature-implementation/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/safe-feature-implementation/` or `.claude/skills/safe-feature-implementation/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions (docs, manifests, commands) at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
