# World-class UX & Product Prototype Designer

A reusable prompt-based UX design skill for turning product ideas and requirements into researched, thoughtfully designed, and interactive product prototypes.

## Folder structure

```text
product-prototype-designer/
│
├── SKILL.md
├── README.md
└── templates/
    ├── requirement_template.md
    └── requirement_template_example.md
```

| File | Purpose |
|---|---|
| `SKILL.md` | The main skill instructions. It defines how the AI should think, research, design, prototype, and review the product. |
| `templates/requirement_template.md` | A blank, reusable template to describe any new product. Make a copy of this file for each project. |
| `templates/requirement_template_example.md` | A completed example brief for the **Life** productivity application. Use it as a reference for the level of detail expected. |
| `README.md` | This guide. It explains how to use the files together. |

## How to use the skill

### Step 1 — Load the skill instructions

Use `SKILL.md` as the main instruction file for your UX skill or AI agent.

Depending on the tool you use, this may mean adding it as the skill's instruction file, system instructions, project instructions, or attaching it as a reference document.

Do this once when setting up the skill. You do not need to paste the entire prompt into every product brief if your tool already loads it as the skill instruction.

### Step 2 — Create a requirement brief

For each new project:

1. Make a copy of `templates/requirement_template.md`.
2. Rename the copy to something meaningful, such as `my_product_requirements.md`.
3. Fill in the details you know.
4. Leave unknown items as `Not decided — recommend the best approach`.
5. Attach or provide the completed brief when invoking the UX skill.

Do not spend time specifying screen layouts, button positions, colours, or navigation patterns unless you have a genuine preference or constraint. Describe the product, users, problems, required capabilities, and limitations. The skill should recommend the experience and visual direction.

### Step 3 — Use the Life example as a reference

Open `templates/requirement_template_example.md` to see a completed example.

It demonstrates how a product idea can be described without dictating the UI. It is an example brief, not a second blank template. Replace it with a new example or rename it to `product_requirement_example.md` if you prefer the filename to state that more clearly.

### Step 4 — Submit the brief with the skill

A typical request to the skill can be as simple as:

> Use the attached World-class UX & Product Prototype Designer instructions. Treat the attached product requirement document as the source of truth. Research the relevant product domain, identify user needs and opportunities, and create the complete product experience and working prototype. State assumptions where details are missing.

Provide both:
- The skill instructions (`SKILL.md`), if they are not already loaded by your tool.
- The completed project requirement brief.

### Step 5 — Review the deliverables

The skill is instructed to work through these areas:

1. Product understanding and assumptions.
2. Domain, competitor, and user-experience research.
3. UX strategy, user journeys, and information architecture.
4. Product-specific visual and interaction direction.
5. Complete screen and component-state planning.
6. A working, responsive prototype.
7. Accessibility assessment.
8. Visual, functional, responsive, and accessibility QA.

Review research citations and distinguish verified findings from hypotheses. A prototype may simulate authentication, persistence, APIs, or backend behaviour; simulated functionality must be identified rather than presented as a real integration.

## How to write a good requirement

A useful brief explains **what needs to be achieved**, not a pre-decided design solution.

Good:
- “Users need to record habits and review consistency over time.”
- “A manager should be able to review progress across assigned projects.”
- “The app must work on mobile and desktop.”

Avoid prescribing the interface without a reason:
- “Put three cards at the top.”
- “Always use a left sidebar.”
- “Use a purple gradient and glassmorphism.”

You can still provide reference products, visual preferences, brand guidelines, or mandatory design constraints. Treat these as useful context; the skill should explain when a different approach would better serve the users.
