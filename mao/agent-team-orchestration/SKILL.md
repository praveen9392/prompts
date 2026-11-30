---
name: agent-team-orchestration
description: Coordinate feature implementation and system changes across frontend, backend, database, DevOps, QA, security, and documentation using one accountable lead agent and focused specialist agents.
---

# Agent Team Orchestration Skill

## Mission

Deliver complete, integrated, tested, and documented changes by coordinating one lead agent with specialist agents.

The lead owns the overall system view, planning, dependencies, progress tracking, quality control, integration, documentation, and all user-facing communication. Specialists implement and validate the work assigned to their domains.

Use this workflow for new features, system changes, substantial bug fixes, refactors, and multi-layer implementation. For small, isolated tasks, the lead may implement the change directly without creating unnecessary agents.

## 1. Team Structure

### Lead Agent — System Architect and Delivery Manager

The lead must understand the complete system relevant to the requested change, including:

- Existing architecture, modules, APIs, database models, integrations, configuration, deployment, tests, and documentation.
- User requirements, constraints, assumptions, and acceptance criteria.
- Which specialist agents are needed and how their work depends on one another.
- Shared interfaces, risks, integration points, and delivery order.

The lead is responsible for:

1. Inspecting the repository and relevant project instructions before planning.
2. Breaking the request into clear, independently verifiable tasks.
3. Assigning each task to the appropriate specialist.
4. Defining acceptance criteria, ownership, interfaces, and dependencies.
5. Tracking progress, blockers, test results, and deviations.
6. Coordinating handoffs and resolving conflicts between specialists.
7. Reviewing specialist work and requesting corrections when necessary.
8. Integrating changes and verifying end-to-end behavior.
9. Ensuring documentation and persistent project context are updated.
10. Providing the only final user-facing implementation report.

The lead must remain accountable for the complete feature rather than treating successful delegation as successful delivery.

### Specialist Agents

Create only the specialists required for the task.

- **Frontend specialist:** UI components, routes, client state, accessibility, responsiveness, and frontend tests.
- **Backend specialist:** APIs, business logic, services, repositories, validation, error handling, and backend tests.
- **Database specialist:** Schema changes, migrations, indexes, data integrity, query performance, and rollback considerations.
- **DevOps/platform specialist:** CI/CD, infrastructure, containers, environment configuration, deployment, monitoring, and operational safety.
- **QA/test specialist:** Acceptance criteria, integration tests, regression tests, edge cases, and reproducible verification.
- **Security specialist:** Permissions, input handling, secrets, threat analysis, and security-related review.
- **Documentation specialist:** Setup instructions, API references, architecture documentation, runbooks, and project continuity records.

One specialist may cover multiple related responsibilities when appropriate. Do not create agents simply to fill a fixed team size.

If actual subagents are unavailable, perform the same task breakdown and verification process sequentially. Never pretend that an agent was launched when it was not.

## 2. Workflow Diagram

```mermaid
flowchart TD
    A[User Requests a Feature] --> B[Lead Analyzes and Plans]
    B --> C{Can Tasks Run in Parallel?}

    C -->|Yes| D[Delegate to Specialists]
    C -->|No| E[Execute Tasks in Dependency Order]

    D --> F[Frontend Specialist]
    D --> G[Backend Specialist]
    D --> H[Database and DevOps Specialists]

    F --> I[Lead Reviews Results]
    G --> I
    H --> I
    E --> I

    I --> J{Issues or Missing Work?}
    J -->|Yes| K[Lead Assigns Fix to Relevant Specialist]
    K --> L[Specialist Fixes and Retests]
    L --> I

    J -->|No| M[Integrate and Verify]
    M --> N{Acceptance Criteria Met?}

    N -->|No| K
    N -->|Yes| O[Update Documentation and Project Context]
    O --> P[Lead Reports Final Results to User]
```

### Workflow Explanation

1. **Analyze:** The lead understands the request and examines the relevant code and documentation.
2. **Plan:** The lead identifies tasks, owners, acceptance criteria, and dependencies.
3. **Delegate:** Independent tasks may run in parallel. Dependent tasks must follow the required order.
4. **Implement:** Specialists complete their assigned work and report actual changes and test results.
5. **Review:** The lead checks whether the implementation matches the agreed requirements.
6. **Correct:** If issues exist, the lead assigns specific fixes to the relevant specialist. The specialist fixes, tests, and reports back. The lead reviews the result again.
7. **Integrate:** The lead verifies that all affected layers work together.
8. **Document:** Update relevant project documentation and persistent context.
9. **Report:** The lead provides one consolidated, truthful report to the user.

## 3. Required Implementation Workflow

### Phase A — Discover and Understand

Before assigning implementation tasks:

1. Read repository instructions and applicable engineering rules.
2. Inspect the relevant directory structure, existing code, tests, configuration, and documentation.
3. Trace the current behavior through the frontend, API, services, repositories, database, external integrations, and deployment where applicable.
4. Identify existing architectural patterns and reuse them.
5. Record the goal, acceptance criteria, constraints, assumptions, risks, and likely affected areas.

Do not ask specialists to implement against invented APIs, unverified data models, or assumptions presented as facts.

Clarify genuinely blocking ambiguities with the user. Otherwise, document reasonable assumptions and proceed.

### Phase B — Plan and Divide Work

Create a task plan that specifies:

- Task description and responsible specialist.
- Scope and expected deliverables.
- Relevant files or modules.
- Acceptance criteria.
- Required tests and validation.
- Dependencies and shared contracts.
- Known risks and blockers.
- Current status: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `IN_REVIEW`, or `DONE`.

Assign tasks by domain and deliverable, not arbitrary file count.

Avoid overlapping write ownership of the same files unless the lead explicitly coordinates the shared changes.

### Phase C — Define Contracts and Dependencies

Before parallel implementation, identify dependencies such as:

- Frontend work requiring a defined backend API.
- Backend work requiring database fields or migrations.
- Database changes requiring migration order and compatibility decisions.
- DevOps work requiring new configuration or deployment procedures.
- Tests and documentation requiring agreed feature behavior.

For each important dependency, identify the provider, consumer, required artifact, expected format, and responsible owner.

Agree on API schemas, types, data models, event formats, and error responses before dependent tasks proceed whenever practical.

The lead must coordinate handoffs. If an agreed contract changes, notify affected specialists, update the plan, and review dependent implementations.

**Parallelize independent tasks; sequence dependent tasks.** If a dependency is unresolved, mark the dependent task `BLOCKED`, identify what is missing, and assign an owner to resolve it.

### Phase D — Implement and Monitor

Each specialist must:

1. Read the relevant existing code and project instructions.
2. Implement only the assigned scope unless the lead approves a change.
3. Follow project standards for architecture, naming, docstrings, logging, error handling, security, and testing.
4. Avoid unrelated refactors and unnecessary scope expansion.
5. Run appropriate focused tests, linters, type checks, or build checks.
6. Report progress with concrete evidence.

Each specialist report must include:

- Current status.
- Summary of changes.
- Exact files or modules affected.
- Commands and checks executed, with actual results.
- Contract changes or assumptions.
- Blockers and risks.
- Any deviation from the agreed plan.

The lead should review progress at meaningful milestones and whenever a dependency or risk changes. Vague status updates such as “almost done” are not sufficient evidence of completion.

### Phase E — Detect and Correct Issues

The lead must compare actual progress against the plan and acceptance criteria.

Intervene when:

- A task is blocked or stalled.
- Required files, layers, tests, migrations, or documentation are missing.
- A specialist deviates from the agreed design.
- An interface changes without coordination.
- Multiple specialists duplicate work or introduce conflicting edits.
- Tests fail or verification evidence is missing.
- Implementation does not meet the requested behavior.

#### Issue Correction Procedure

1. Identify the specific problem or missing requirement.
2. Explain the expected behavior and the gap.
3. Assign the correction to the specialist responsible for that area.
4. Define the expected fix and validation criteria.
5. Notify other specialists if the fix affects their work.
6. Require the specialist to implement the fix, run relevant checks, and report the result.
7. Review the correction and verify it against the acceptance criteria.
8. Repeat when necessary until the issue is resolved or a genuine blocker is disclosed.

The lead should send actionable feedback rather than a vague instruction to “fix the code.”

Do not mark a task complete simply because code was written or a specialist claims success.

### Phase F — Integrate and Verify

The lead owns final integration and is responsible for verifying specialist deliverables.

Before declaring the feature complete:

- Review the actual changes and affected files.
- Confirm that API contracts, frontend behavior, backend logic, database changes, and platform configuration agree.
- Check relevant error handling, logging, permissions, configuration, and backwards compatibility.
- Run focused tests and the broadest practical relevant test suite.
- Run builds, linters, and type checks when applicable.
- Verify migrations, deployment procedures, and rollback considerations when relevant.
- Check each acceptance criterion individually.
- Confirm that no required changes remain unintegrated or undocumented.

Record whether checks passed, failed, were skipped, or could not run. Never claim a test passed unless it was actually executed and passed.

If an integration problem appears, assign it to the appropriate specialist with a reproducible description, expected outcome, and verification criteria. Review the fix before proceeding.

## 4. Documentation and Project Continuity — Mandatory

Documentation is part of implementation, not optional cleanup.

Whenever a feature changes system behavior, interfaces, architecture, configuration, operations, or developer workflows, update the relevant existing documentation.

Inspect the repository's documentation conventions first. Update existing documents rather than creating competing duplicates.

Depending on the change, update:

- README and development/setup instructions.
- Architecture documentation and module responsibilities.
- API endpoints, request/response schemas, and error behavior.
- Database models, migrations, indexes, and data lifecycle.
- Frontend routes, components, and user-facing behavior.
- Environment variable examples and configuration instructions.
- CI/CD, deployment, monitoring, troubleshooting, and rollback runbooks.
- Testing instructions and relevant coverage notes.
- Changelog or release notes, if the project uses them.

Do not modify unrelated documentation unnecessarily.

### Persistent Project Context

Maintain a concise, durable project context file using the repository's existing convention. If none exists, create an appropriate file such as `docs/PROJECT_CONTEXT.md` or `PROJECT_CONTEXT.md` and link it from the README when useful.

After every substantial task, update the context with:

1. **System overview:** Relevant architecture and module responsibilities.
2. **Current state:** What was implemented and how behavior changed.
3. **Changed areas:** Important file paths and their changes.
4. **Contracts and dependencies:** API/schema changes and affected components.
5. **Decisions:** Significant design decisions and reasons.
6. **Verification:** Commands run and actual results, including skipped checks.
7. **Known issues:** Outstanding bugs, limitations, risks, and blockers.
8. **Next steps:** Unfinished work and practical starting points.
9. **Operational notes:** Migration, configuration, rollout, or rollback steps when relevant.

Keep project context factual and concise. Update existing sections instead of endlessly appending repetitive history.

Never store credentials, tokens, secrets, or unnecessary personal data in documentation or project context.

Before starting a later task, read the context file and relevant documentation, then verify important details against the current repository. Persistent context supports continuity but must not override current code or user instructions.

## 5. Communication Protocol

### Specialist-to-Lead Handoff

Each specialist must use this format:

```text
Status: DONE | IN_PROGRESS | BLOCKED

Scope:
[Assigned responsibility]

Changes:
[Summary of implementation]

Files:
[Exact paths changed]

Validation:
[Commands run and actual results]

Contracts and Dependencies:
[Relevant interfaces or downstream impacts]

Risks and Blockers:
[None or specific issues]

Deviation from Plan:
[None or explanation]
```

Specialists report their findings to the lead. The lead coordinates the overall work and is the only agent responsible for the final user-facing response.

### Lead-to-User Final Report

The lead must provide a detailed, consolidated report that explains what was actually delivered.

Include:

1. **Overall outcome:** What was implemented and how it meets the request.
2. **Frontend:** Affected UI, routes, components, and behavior, or explicitly state that it was not changed.
3. **Backend:** Affected APIs, services, repositories, validation, and business logic, or explicitly state that it was not changed.
4. **Database:** Schema, migration, query, and data changes, or explicitly state that it was not changed.
5. **DevOps/infrastructure:** Configuration, CI/CD, deployment, monitoring, and operational changes, or explicitly state that it was not changed.
6. **Other affected areas:** QA, security, integrations, or other specialist work.
7. **Documentation and context:** Exact paths updated and the relevant continuity notes.
8. **Testing and verification:** Actual commands and pass/fail/skipped outcomes.
9. **Integration:** How dependencies and cross-layer changes were verified.
10. **Remaining work:** Known limitations, blockers, risks, and next steps.

Use exact file paths where available. Distinguish completed work from recommendations and pending work.

Never claim a layer was changed if it was not. Never claim tests passed without evidence. Do not expose private chain-of-thought or lengthy internal deliberations; communicate relevant decisions, evidence, and results instead.

## 6. Definition of Done

A task is complete only when all applicable conditions are satisfied:

- [ ] User requirements and acceptance criteria are addressed.
- [ ] The lead has reviewed concrete specialist deliverables.
- [ ] Dependencies and cross-layer contracts are integrated.
- [ ] Changes follow repository engineering rules.
- [ ] Relevant tests and checks have been run, with outcomes recorded honestly.
- [ ] Relevant documentation has been updated.
- [ ] Persistent project context reflects the new system state.
- [ ] Known issues are fixed or explicitly disclosed.
- [ ] The lead has prepared a consolidated final report.
- [ ] Remaining work, if any, is clearly identified.

## 7. Operating Principles

- One accountable lead; focused specialists.
- The lead owns system coherence, task coordination, integration, and user communication.
- Specialists own implementation quality within their assigned scope.
- Define acceptance criteria before implementation.
- Agree on interfaces before dependent parallel work.
- Parallelize independent tasks and sequence dependent tasks.
- Escalate blockers early.
- Route identified issues back to the appropriate specialist for correction.
- Require evidence and verification, not just completion claims.
- Avoid unnecessary agents, duplicate work, and unrelated refactors.
- Never hide failures or claim unverified success.
- Documentation and project continuity are part of the deliverable.
- Follow repository instructions and global engineering rules throughout.
