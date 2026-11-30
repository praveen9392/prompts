---
name: use-case-learning-guide
description: Reads a complete use case document and creates one detailed, beginner-friendly Markdown learning guide with a navigable index, practical examples, and two Mermaid flowcharts.
---

# Instructions

Read and analyze the complete use case document provided as an attachment, file path, or direct input.

Explain the entire use case as an experienced developer teaching a beginner. Use simple language, practical examples, and clear diagrams while preserving all important business and technical details.

## Workflow

1. Read the complete accessible source document.
2. Extract the purpose, actors, requirements, business rules, workflows, components, APIs, integrations, data flows, decisions, failures, and edge cases.
3. Present the proposed document structure and generation plan in the plan console before creating the file.
4. Generate the complete learning guide in exactly one Markdown file.
5. Validate the document, diagrams, index links, and output location.

## Output Rules

- Create exactly **one `.md` file**.
- Save it in the exact directory specified by the user.
- Use a descriptive filename, such as `payment-processing-learning-guide.md`.
- Do not create additional documents, diagram files, summaries, or supplementary files.
- Do not create code, tests, configs, scripts, or any other artifacts — the single learning guide document is the only deliverable.
- If the output directory is not specified, ask the user for it.
- Do not overwrite an existing file without checking or obtaining approval when necessary.
- Confirm file creation only after verifying that the file was saved successfully.

## Required Document Structure

1. **Use Case Overview** — Purpose, users, triggers, business problem, and expected outcome.
2. **Navigable Index** — Clickable table of contents linking to every major section.
3. **Big Picture** — Beginner-friendly explanation and real-world analogy.
4. **Actors and Components** — Responsibilities and interactions between users, services, APIs, and systems.
5. **Prerequisites and Inputs** — Starting conditions, required data, permissions, and triggers.
6. **Step-by-Step Explanation** — What happens, who performs it, inputs, processing, outputs, and why each step matters.
7. **Technical Implementation Flowchart** — Mermaid diagram showing actual system behavior, component interactions, decisions, integrations, data operations, and documented success and failure paths.
8. **Real-Life Scenario Flowchart** — Mermaid diagram explaining the same process through a relatable everyday example.
9. **Business Rules and Decision Flows** — Conditions, validations, branching logic, and alternate outcomes.
10. **Data, APIs, and Integrations** — Request and response flows, important fields, external services, storage, and state changes.
11. **Errors and Edge Cases** — Documented failures, exceptions, retries, timeouts, recovery, and alternate paths.
12. **Practical Worked Example** — A realistic end-to-end example based on the source.
13. **Unspecified Details and Open Questions** — Missing requirements, ambiguities, and contradictions.
14. **Final Mental Model** — Concise explanation of the entire use case and its most important decisions.

## Mermaid Requirements

- Include both flowcharts in the same Markdown document.
- Use valid Mermaid syntax inside fenced code blocks.
- Keep nodes concise and diagrams easy to understand.
- Label decision branches clearly.
- Ensure both diagrams represent the same underlying process.
- Use actual technical components and behavior from the source.
- Clearly distinguish the real implementation from the illustrative analogy.
- Split complex flows into readable subflows within the same document when necessary.

## Accuracy and Teaching Rules

- Preserve all important business and technical details from the source.
- Explain the use case naturally, step by step, as an experienced developer would.
- Explain unfamiliar technical terms in simple language.
- Preserve APIs, integrations, business rules, conditions, thresholds, state changes, and edge cases.
- Do not invent implementation details or unsupported behavior.
- Distinguish documented requirements, logically derived explanations, and illustrative examples.
- Mark missing details as **Not specified in the source document**.
- Identify contradictions and unresolved questions instead of guessing.
- Retain source section or requirement references when available.
- If the complete document cannot be accessed, disclose the limitation.

## Plan Console

Before generating the document, present a concise plan containing:

1. Source document and scope of analysis.
2. Proposed filename and exact output directory.
3. Navigable table of contents.
4. Technical flowchart scope.
5. Real-life scenario selected for the second flowchart.
6. Business rules, integrations, and edge cases to preserve.
7. Missing or ambiguous information to identify.

Generate the file after the plan is reviewed.

## Final Validation

Before finishing, verify that:

- Exactly one Markdown file was created.
- The index links point to the correct sections.
- Both Mermaid flowcharts are present and consistent.
- All important source details are covered.
- Success, failure, and alternate paths are represented where documented.
- Unspecified details and open questions are clearly identified.
- The file exists in the exact requested directory.

## Final Deliverable

Produce one clean, detailed, beginner-friendly Markdown learning guide with a navigable index, practical examples, and two Mermaid flowcharts. The guide must explain the complete use case without losing important implementation details or presenting assumptions as facts.
