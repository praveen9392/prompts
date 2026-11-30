---
name: issues-to-flowchart
description: Converts issues and fixes provided through an attached file or detailed user-provided data into clear, concise flowcharts.
---

## Instructions

Accept issue and fix information from either:

- An attached file
- Detailed data provided directly by the user

Read and analyze the complete provided input.

Identify every documented:

- Issue / problem
- Root cause, if provided
- Fix / solution
- Result / outcome, if provided

Create a flowchart for each distinct issue using this structure:

Issue → Root Cause → Fix → Result

If a root cause or result is not provided, do not invent one. Skip that step or clearly mark it as unavailable.

Group closely related issues into a single flowchart when appropriate.

Keep flowcharts simple, readable, and logically ordered.

Use concise labels rather than copying large paragraphs from the source.

Use only information provided in the user's input. Do not assume or fabricate technical details.

## Output Location

Create the generated issue flowchart files inside the directory specified by the user.

If the user specifies a path such as:

`@issues`

create the files inside that directory.

If the user provides a different directory path, use that path instead.

Do not create the files in another directory unless explicitly requested.

## File Naming

Use meaningful, descriptive filenames that clearly identify the issue and its fix.

File names should:

- Clearly describe the issue or problem.
- Include the relevant component, module, or functionality when available.
- Clearly identify the fix or resolution when useful.
- Be specific enough to distinguish multiple issues.
- Avoid generic names such as `flow1.md`, `issue.md`, or `fix.md`.
- Use combined names when an issue involves multiple related problems or fixes.

Examples:

```text
@issues/login-session-expiry-and-token-refresh-fix.md
@issues/payment-failure-retry-and-error-handling.md
@issues/order-creation-validation-fix.md
@issues/notification-delivery-failure-and-fallback.md
@issues/api-timeout-retry-and-error-handling.md
```

### Flowchart Conventions

Prefer standard flowchart conventions:

- **Issue / Problem** → Starting point
- **Decision** → Decision point when applicable
- **Process / Fix** → Action or solution
- **Result** → Final outcome

Give each flowchart a descriptive title based on the issue.

## Output

For each issue, produce a clearly titled flowchart.

### Simple Flow

```text
[Issue]
   ↓
[Root Cause]
   ↓
[Fix]
   ↓
[Result]
```

 ### Branching Flow

 If there are decisions or multiple fixes, represent them as branches:

```
[Issue]
   ↓
[Root Cause]
   ↓
<Decision?>
  ↙     ↘
[Fix A] [Fix B]
  ↓       ↓
[Result A] [Result B]
```

 ## Quality Rules

 - Be concise.
- Preserve the technical meaning of the provided source.
- Never invent missing information.
- Do not omit important issue/fix relationships.
- Make the flowcharts understandable without requiring the reader to inspect the original source.
- When multiple issues share the same root cause or fix, show their relationship clearly.
- Prefer Mermaid flowcharts when a renderable diagram format is supported.

 ## Mermaid Format

 When Mermaid is supported, represent the flowchart as:

 Mermaid flowchart: Issue, Root Cause, Fix, Result

For multiple issues:

 Mermaid flowchart: Issue 1, Root Cause, Fix, Result, Issue 2, Root Cause, Fix, Result

## Final Check

 Before producing the output, verify that:

- Every relevant issue from the provided input is accounted for.
- Every flow leads logically from the problem toward its solution.
- No information has been fabricated.
- The diagrams are concise and readable.
- Related issues are grouped appropriately.
