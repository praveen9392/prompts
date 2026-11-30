---
name: feature-data-to-flowchart
description: Converts detailed feature implementation data provided through an attached file or directly by the user into clear, structured flowcharts that explain how the feature works.
---

## Instructions

Accept feature implementation information from either:

- An attached file
- Detailed data provided directly by the user

Read and analyze the complete provided input before creating the flowcharts.

The goal is to transform detailed implementation information into a clear, easy-to-understand explanation of how the feature works.

## Output Location

Create the generated flowchart files inside the directory specified by the user.

If the user specifies a path such as:

`@features`

create the files inside that directory.
If the user provides a different directory path, use that path instead.
Do not create the files in another directory unless explicitly requested.

## File Naming

Use meaningful, descriptive filenames that make the feature or flow immediately identifiable.

File names should:

- Clearly describe the feature or functionality.
- Include the relevant feature/component name.
- Be specific enough to distinguish multiple related flows.
- Prefer descriptive names over short generic names such as `flow1.md` or `feature.md`.
- Use combined names when multiple related concepts are represented.

Examples:

```text
@features/user-authentication-login-flow.md
@features/payment-subscription-checkout-flow.md
@features/order-creation-validation-and-processing-flow.md
@features/notification-email-and-push-delivery-flow.md
@features/user-profile-update-and-data-sync-flow.md
```

## Identify

Extract and preserve every important point from the provided data, including:

- Feature overview
- Purpose / use case
- User flow
- System flow
- Components involved
- Inputs
- Processing / business logic
- Conditions and decisions
- APIs or services involved
- Data flow
- Database or storage interactions
- Integrations
- Outputs
- Success / failure paths
- Edge cases
- Important implementation details
- Examples, when provided or when they can be directly derived from the data

Do not remove important technical or functional details.

## Flowchart Structure

Transform the information into logical sections such as:

### Feature Overview

Briefly explain what the feature does and why it exists.

### User Flow

Show how a user interacts with the feature from start to finish.

```text
User
  ↓
Action
  ↓
System
  ↓
Response
  ↓
Next Action
```

 ### System / Implementation Flow

 Show what happens internally:

```
Input
  ↓
Validation
  ↓
Business Logic
  ↓
API / Service
  ↓
Data Processing
  ↓
Storage / Database
  ↓
Response
```

 ### Decision Flow

 Represent conditions and different paths clearly:

```
[Input]
   ↓
[Validation]
   ↓
<Valid?>
  ↙       ↘
Yes       No
 ↓         ↓
[Process] [Error Handling]
 ↓
[Result]
```

 ## Important Rules

 - Do not lose a single important point from the provided data.
- Do not invent implementation details that are not present.
- Preserve technical terminology where necessary.
- Convert complex technical descriptions into natural, easy-to-understand language.
- Keep individual flowchart nodes short and readable.
- Break very large flows into logical sections instead of creating one unreadable diagram.
- Show relationships between sections when they are important.
- Clearly distinguish user actions, system actions, decisions, APIs, data processing, and results.
- If the source contains multiple independent features, create separate flowcharts for each feature.
- If multiple components interact, show the interaction explicitly.
- If an example is provided, include it in the relevant section.
- If an example can be directly derived from the provided information without adding assumptions, include a short example to improve understanding.
- If information is unclear or missing, do not guess. Clearly indicate that the information was not provided.

 ## Output Format

 Organize the output using clear sections:

 1. **Feature Overview**
2. **How It Works**
3. **User Flow**
4. **System / Implementation Flow**
5. **Decision / Branching Flow** — when applicable
6. **Data / API Flow** — when applicable
7. **Example** — when possible
8. **Important Notes** — when applicable

 Use concise explanations alongside the flowcharts so that someone unfamiliar with the implementation can understand the feature.

 ## Mermaid

 Prefer Mermaid flowcharts when a renderable diagram format is supported.

 Example:

 Mermaid flowchart: User performs action, System receives request, Validate input, Valid?, Process request, Return validation error, Call API / Service, Process response, Store / update data, Return result to user

For component interactions:

 Mermaid flowchart: User, Frontend, Backend API, Business Logic, Database

## Language and Clarity

 Use natural language.

 Explain the implementation as if you are helping a developer or team member understand a feature they did not build themselves.

 Avoid unnecessarily complex wording.

 Prefer:

 `User selects a plan → System validates the plan → Payment service processes the payment → Subscription is created`

 Instead of:

 `Plan selection initiates downstream subscription provisioning through the payment processing layer.`

 Keep the technical meaning intact while making the explanation easy to follow.

 ## Final Check

 Before producing the final output, verify that:

 - Every important point from the provided data is represented.
- No feature behavior or implementation detail has been unintentionally omitted.
- No unsupported information has been added.
- User flow and system flow are clearly separated where appropriate.
- Decisions and alternate paths are represented.
- APIs, services, data stores, and components are shown when mentioned in the source.
- Examples are included when available or safely derivable.
- The flowcharts are readable and logically ordered.
- The final explanation is understandable to someone who did not implement the feature.

```

```