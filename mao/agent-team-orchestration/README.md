# Agent Team Orchestration

Coordinates feature implementation and system changes across frontend, backend, database, DevOps, QA, security, and documentation using one accountable lead agent and focused specialist agents.

## Folder structure

```text
agent-team-orchestration/
│
├── SKILL.md
└── README.md
```

## How to use

1. Copy this folder into your project (for example `.agents/skills/agent-team-orchestration/` or `.claude/skills/agent-team-orchestration/`), or reference it from this central repository.
2. Let your AI agent load `SKILL.md` — it is project-agnostic and discovers each project's conventions (docs, manifests, commands) at run time.
3. Mention the skill by name, or rely on the `description` in the `SKILL.md` frontmatter for automatic triggering.
