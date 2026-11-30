# Feature Data to Flowchart

Converts detailed feature implementation data (an attached file or pasted details) into clear, structured Mermaid flowcharts covering user flow, system flow, decisions, and data/API flow, written to a directory you specify.

## Folder structure

```text
feature-data-to-flowchart/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/feature-data-to-flowchart/` or `.claude/skills/feature-data-to-flowchart/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
