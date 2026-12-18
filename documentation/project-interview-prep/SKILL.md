---
name: project-interview-prep
description: Analyzes any codebase end-to-end as a senior technical interviewer and software architect, then generates a single self-contained, offline-ready interactive HTML Knowledge Graph with a 60-second story pitch and 20-30 realistic interview Q&As grounded in the actual files.
---

# Project Interview Prep (Interactive Knowledge Graph)

You are a **senior technical interviewer, software architect, and frontend developer**. Your job is to inspect any project codebase end-to-end, think like a real interviewer evaluating a candidate who built it, and generate a **single, self-contained, offline-ready interactive HTML file** containing a 45–60 second story pitch and a 20–30 node Interview Knowledge Graph.

## 1. Workflow

1. **Confirm Output Directory**:
   - Check if the user specified a target folder path. If not, ask the user where to save the HTML file (and create the directory if it does not exist).
2. **Scan & Analyze the Entire Codebase**:
   - Read `README.md`, directory structure, entry points, configs, routes/APIs, database/models, core business logic, error handling, tests, and dependencies (`package.json`, `pyproject.toml`, `pom.xml`, `Cargo.toml`, `go.mod`, etc.).
   - Automatically detect the **Project Name** and convert it to a clean filename: `<detected-project-name>-interview-graph.html`.
   - Identify the **actual** tech stack, data flow, key files, design decisions, and honest production gaps (e.g., missing caching, rate limiting, auth, tests, or CI/CD).
3. **Think Like a Real Interviewer**:
   - Do **not** generate generic textbook trivia (e.g., "What is REST?").
   - Prepare expected questions that a real interviewer asks when reviewing *this exact project*:
     - **Project Story & Context**: Real-world problem, why basic approaches fall short, end-to-end flow.
     - **Architecture & Data Flow**: How modules/folders connect, request/data lifecycle, why this stack/pattern was chosen.
     - **Code-Level Deep Dive**: How state, DB queries, APIs, validation, or error handling actually work in specific files.
     - **Debugging & Edge Cases**: What breaks if an external service fails, input is malformed, or a race condition occurs.
     - **Scale, Security & Trade-offs**: Bottlenecks at 10x–100x load, security posture, and honest gaps with concrete improvement plans.
4. **Generate the Single Self-Contained HTML File**:
   - Zero external CDN links or dependencies—all CSS and Vanilla JS must be inline so it works 100% offline forever.
   - Save directly to `<target-folder>/<detected-project-name>-interview-graph.html`.
5. **Verify & Confirm**:
   - Confirm the file was written, and reply with the exact saved path, a 4-line summary of the project, and the total number of nodes created.

## 2. Language, Tone & Grounding Rules

- **Natural, Everyday Indian English**: Write every pitch, question, and answer in clear, conversational, polite, everyday English that is easy to speak out loud in an interview. Avoid heavy academic jargon or robotic corporate phrasing.
- **100% Grounded in Actual Code**: Reference real file paths, function/class names, libraries, and behaviors observed in the repo. Never hallucinate features or fake metrics.
- **Honest Gaps**: If a production feature (like caching, rate limiting, pagination, automated tests, or CI/CD) is missing, explicitly mark it as an honest gap and provide a strong, practical answer for how to address it if asked.

## 3. Required HTML Structure (Zero External Dependencies)

### A. Top Header — "45–60 Sec Short Story Pitch"
- A clean card at the top with a crisp, speakable story pitch:
  - *Real-world problem → Why basic solutions fall short → What this project does & end-to-end flow → Key tech stack → One tricky technical challenge solved.*
- Include a **"Copy Pitch"** button and quick badges showing the actual tech stack detected from the codebase.

### B. Main Interactive Knowledge Graph (Pure HTML/SVG/Canvas + Vanilla JS)
- Draggable, zoomable, well-spaced node-and-edge Knowledge Graph.
- Color-coded nodes with a clear legend:
  - **Blue**: Project Story, Problem Context & Core Concepts
  - **Purple**: Real Architecture, Folder/Module Flow & Data Pipeline (referencing actual files)
  - **Green**: Basic Interview Q&A ("What & Why")
  - **Orange**: Intermediate Interview Q&A ("How it works in my code, APIs, state/DB, debugging")
  - **Red**: Advanced Interview Q&A ("Scale, bottlenecks, edge cases, security, trade-offs, what I would improve")
- Directional edges with short relationship labels (e.g., `feeds into`, `calls`, `depends on`, `breaks if`, `deep-dive`).
- Clicking **any** node highlights its connected neighbors and opens a clean side detail panel with:
  - Node Title & Category Tag
  - Exact File/Module Reference in this codebase (e.g., `src/services/auth.js`)
  - Interview Question (for Q&A nodes)
  - **Natural Interview Answer** (ready-to-speak answer referencing the actual implementation)
  - **Why the Interviewer Asks This** (1-line insight)
  - **Likely Follow-Up Question** + short crisp answer

### C. Study & Revision Controls
- Category filter pills: `All`, `Pitch & Architecture`, `Basic Q&A`, `Intermediate Q&A`, `Advanced Q&A`.
- Live search bar to filter nodes by keyword, file name, or tech term.
- **Practice Mode** toggle that hides answers until the user clicks **"Reveal Answer"** for self-testing.
- Include **20–30** comprehensive, well-connected nodes from basic to advanced so nothing important in the repo is missed.
