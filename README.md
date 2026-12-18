# Prompts & Skills

A central library of reusable AI skills, grouped by category. Each skill is a folder with a `SKILL.md` (the instructions) and a `README.md`.

```text
<category>/<skill>/
├── SKILL.md
├── README.md
└── references/ scripts/ templates/   (optional)
```

## Skills

| Category | Skills |
|---|---|
| `mao` (multi-agent orchestration) | agent-team-orchestration |
| `architecture` | principal-software-architect |
| `engineering` | safe-feature-implementation, refactor, clean-production-python |
| `qa` | qa-human-reviewer, feature-sanity-check, red-green-feature |
| `ux` | existing-product-audit-and-redesign, product-prototype-designer |
| `ui` | cinematic-website-experience, immersive-3d-website-experience, dynamic-interactive-ui, minimalist-clean-ui, motion-animated-ui, bento-grid-modular-ui, ai-native-conversational-ui, editorial-typography-driven-ui, data-visualization-dashboard-ui, gamified-experiential-ui |
| `documentation` | use-case-learning-guide, feature-data-to-flowchart, issues-to-flowchart, project-interview-prep |

## Add skills to a project

AI tools look for skills at `<skills-dir>/<skill>/SKILL.md` (Claude Code: `.claude/skills`, Windsurf: `.windsurf/skills`, Devin: `.devin/skills`). `setup.ps1` downloads only the skills you pick, without cloning this repo into your project.

1. Save [setup.ps1](setup.ps1) somewhere permanent, e.g. `C:\tools\setup.ps1`. Requires `git`.
2. Open PowerShell in your project root.
3. See what is available:
   ```powershell
   C:\tools\setup.ps1 -List
   ```
4. Install what you need:
   ```powershell
   C:\tools\setup.ps1 -Skills refactor,safe-feature-implementation   # by name
   C:\tools\setup.ps1 -Categories qa,ux                              # by category
   C:\tools\setup.ps1 -Categories qa -Target .\.windsurf\skills      # other tool
   ```
5. Commit `.claude/skills` so your team gets the same copy.

To update, run the same command again; to pin a version, add `-Ref <tag>`.

## Make them always apply

Add a short note to your project's `CLAUDE.md` / `AGENTS.md`:

```markdown
Skills live in .claude/skills/. Before any task, read the SKILL.md of the skill that applies
(features: safe-feature-implementation, Python: clean-production-python, refactors: refactor).
```
