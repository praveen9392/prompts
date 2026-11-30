# Use Case Learning Guide

Reads a complete use case document and produces one beginner-friendly Markdown learning guide with a navigable index, practical examples, and two Mermaid flowcharts.

## Folder structure

```text
use-case-learning-guide/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/use-case-learning-guide/` or `.claude/skills/use-case-learning-guide/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions (docs, manifests, commands) at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
