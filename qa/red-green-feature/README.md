# Red-Green Feature

Implements a feature from a 1-2 line prompt using TDD: write a failing test (red), make it pass with the smallest change (green), and report the signal.

## Folder structure

```text
red-green-feature/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/red-green-feature/` or `.claude/skills/red-green-feature/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
