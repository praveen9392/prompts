# Issues to Flowchart

Converts documented issues and fixes into concise Issue → Root Cause → Fix → Result flowcharts, written to a directory you specify.

## Folder structure

```text
issues-to-flowchart/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/issues-to-flowchart/` or `.claude/skills/issues-to-flowchart/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
