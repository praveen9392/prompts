# Example Product Requirement — Life

> This is a completed example showing how to use `requirement_template.md`. It describes the product and its expected capabilities while leaving the UX skill free to research and decide the best experience.

## 1. Project overview

**Project / product name:** Life

**Product type:** Personal productivity and life management — responsive web application

**One-line description:**
A personal workspace to organise daily activities, habits, tasks, notes, learning, and work progress in one place.

**Product overview:**
Life should help an individual manage different parts of their personal and professional routine without having to maintain separate tools or scattered notes. Users should be able to record what they do, plan what they need to do, track ongoing goals, and review their progress over time.

The product should feel like a useful everyday companion, not a complicated project-management system.

## 2. Problem and opportunity

**Problem to solve:**
Personal activities, habits, tasks, learning goals, notes, and work updates are often spread across different apps, documents, and manual tracking methods. This makes it difficult to maintain a clear view of daily activity and long-term progress.

**Why does it matter?**
People may lose track of commitments, forget activities, struggle to maintain habits, or find it difficult to understand how consistently they are progressing towards personal and professional goals.

**Current alternatives:**
To be researched. Potential alternatives include habit trackers, to-do list applications, note-taking tools, learning trackers, and general productivity platforms.

**What could be better?**
Investigate whether these activities can be brought together without creating an overwhelming interface. Find ways to make recording information quick, connecting related activities intuitive, and progress reviews meaningful.

## 3. Target users

**Primary users:**
Individuals who want to organise their daily routines and manage personal and professional responsibilities in one application.

**Secondary users:**
Not defined for the first version. Treat this as an individual-use product unless research or product requirements suggest otherwise.

**User context:**
Users may have different levels of technical familiarity. They may access the product briefly throughout the day, from a laptop or mobile browser. Common tasks should be easy to find and quick to complete.

## 4. Product goals and success

**Main product goals:**
1. Give users one place to manage important daily activities and responsibilities.
2. Help users build and review habits and learning progress.
3. Make personal and work progress visible over time.
4. Keep adding and reviewing information simple and low-friction.

**What should users be able to accomplish?**
Users should be able to record daily activities, create and complete tasks, manage habits, save and find notes, track learning or courses, record work progress, and review useful summaries of their activity.

**How will success be measured?**
Potential measures include:
- Users can complete common actions without confusion.
- Recording a task, habit update, activity, or note requires minimal effort.
- Users can quickly find information they previously saved.
- Progress views help users understand patterns rather than displaying numbers without context.
- The experience remains usable on mobile and desktop.

These are proposed success measures, not results from user testing.

## 5. Features and functional requirements

### Feature 1 — Daily activity tracking

**What it should do:**
Allow users to record and review activities completed during the day.

**Expected behaviour or rules:**
- Users should be able to add an activity with a name, date, time or duration where relevant, and optional notes.
- Users should be able to view activities by day and review previous entries.
- Users should be able to edit or remove an entry.
- The experience should make it easy to record an activity without requiring unnecessary information.

**Priority:** Must-have

### Feature 2 — Habit management

**What it should do:**
Allow users to create habits and track whether they complete them.

**Expected behaviour or rules:**
- Users should be able to create, edit, pause, and archive habits.
- Habits may have a schedule or frequency.
- Users should be able to mark a habit as completed or missed for a relevant day.
- Users should be able to review consistency over time.
- Handle days when a habit is not scheduled and avoid treating them as missed.

**Priority:** Must-have

### Feature 3 — Task management

**What it should do:**
Allow users to manage personal tasks and commitments.

**Expected behaviour or rules:**
- Users should be able to create, edit, complete, and delete tasks.
- Tasks may include a title, description, due date, priority, and status.
- Users should be able to review pending, completed, and overdue tasks.
- Users should be able to organise tasks in a way that supports both quick capture and later review.

**Priority:** Must-have

### Feature 4 — Personal notes

**What it should do:**
Provide a place to save and retrieve personal notes and useful information.

**Expected behaviour or rules:**
- Users should be able to create, edit, search, and delete notes.
- Notes may include a title, body, creation date, and optional category or tags.
- The interface should make saved notes easy to find.
- Saving feedback should be clear so users know whether their changes were kept.

**Priority:** Must-have

### Feature 5 — Learning and course tracking

**What it should do:**
Help users organise their learning goals and monitor course progress.

**Expected behaviour or rules:**
- Users should be able to add a course or learning item.
- A learning item may include a name, provider, link, status, target date, and progress.
- Users should be able to update progress and record learning notes or milestones.
- Users should be able to distinguish items that are planned, in progress, completed, or paused.

**Priority:** Should-have

### Feature 6 — Work progress tracking

**What it should do:**
Allow users to record and review progress on professional work or personal projects.

**Expected behaviour or rules:**
- Users should be able to create a project or work item.
- Users should be able to record updates, milestones, status, and relevant dates.
- Users should be able to review recent and historical progress.
- Keep this lightweight; do not assume the product needs a full enterprise project-management system.

**Priority:** Should-have

### Feature 7 — Progress analytics and visual reports

**What it should do:**
Help users understand their activity and progress over time.

**Expected behaviour or rules:**
- Provide useful summaries for relevant areas such as habits, tasks, learning, and work.
- Allow users to review progress over meaningful time periods where appropriate.
- Use visualisations only when they make a pattern or comparison easier to understand.
- Explain what a metric represents.
- Handle missing or insufficient data gracefully; do not display misleading charts or fabricated trends.

**Priority:** Should-have

## 6. User roles and permissions

**Does the product have different user roles?** Not defined.

**Roles and permissions:**
Treat the initial prototype as a single-person experience. Do not invent administrator, manager, or team workflows.

## 7. Important user workflows

**Primary workflow:**
Open Life → understand today's priorities and activity → record or update something quickly → see clear confirmation → continue with the day.

**Other workflows:**
- Create and manage a habit, then mark it complete for a scheduled day.
- Add a task, set relevant details, complete it, and review it later.
- Capture a note and find it through browsing or search.
- Add a course, update learning progress, and review milestones.
- Create a work item and record a progress update.
- Review an overview of progress across relevant areas.

**Special or alternative paths:**
- First-time user with no records.
- Returning user with existing data.
- No tasks due today.
- No habits scheduled today.
- No search results.
- Invalid or incomplete form input.
- User cancels an edit or delete action.
- A save or update operation fails.
- User has only a small amount of history, so analytics are not yet meaningful.

The UX skill should determine the best detailed journeys and screen sequence.

## 8. Data and content

**Information the product manages:**
Daily activities, habits and completion history, tasks, notes, learning items and progress, work items and updates, and summary information derived from those records.

**Example data:**
Use realistic but clearly fictional examples, such as:
- Activity: “Morning walk”
- Habit: “Read for 20 minutes”
- Task: “Prepare project notes”
- Note: “Ideas for the next learning project”
- Course: “Python backend development”
- Work item: “Update API integration”

**Content, terminology, or language requirements:**
Use plain, friendly, easy-to-understand language. Keep labels and instructions clear. Avoid unnecessary productivity jargon.

## 9. Platform and technical constraints

**Target platform:** Responsive web application

**Preferred technology:** No preference for the design stage.

**Prototype format:** A single self-contained HTML file using HTML, CSS, and vanilla JavaScript, following the attached UX skill's prototype instructions.

**Backend and integrations:** Not required for the prototype. Simulate data operations where needed and clearly identify them as simulated.

**Authentication and data persistence:** Not decided. Do not imply that real authentication or server-side persistence exists in the prototype. Use fictional sample data.

**Other technical constraints:**
- Must be usable on desktop, tablet, and mobile.
- Support narrow screens down to 320 CSS pixels.
- Keep the prototype self-contained and easy to run locally.

## 10. Design preferences and references

**Preferred visual direction:** Not decided. Recommend a distinctive visual direction suited to a personal life-management product.

**Brand requirements:** Product name is Life. No existing brand system supplied.

**Reference products or links:** Research relevant habit trackers, task managers, note-taking products, learning trackers, and personal productivity applications.

**What do you like about these references?** To be determined through research. Do not copy their interfaces.

**What should be avoided?**
- A generic dashboard that simply displays unrelated cards and charts.
- Unnecessary complexity.
- Too many steps for common daily actions.
- Decorative controls that do not provide useful functionality.
- Analytics that do not help users make sense of their progress.

## 11. Accessibility, privacy, and special requirements

- Target WCAG 2.2 Level AA.
- Support keyboard navigation and visible focus.
- Use semantic elements and accessible names for controls.
- Provide clear form labels, instructions, and error messages.
- Ensure appropriate text and non-text contrast.
- Support reduced-motion preferences.
- Make touch interactions comfortable on mobile.
- Use fictional sample data only.
- Do not expose or request real private information in the prototype.

## 12. Scope and priorities

**Must-have for the first version:**
- Daily activity tracking.
- Habit management.
- Task management.
- Personal notes.

**Should-have:**
- Learning and course tracking.
- Work progress tracking.
- Progress analytics and reports.

**Future possibilities:**
Not defined. Recommend possibilities only where they are supported by user needs and product research.

**Out of scope:**
- Enterprise team and organisation management.
- Real payment or subscription processing.
- Real third-party integrations.
- Production authentication and backend services.
- Any functionality not required to demonstrate the defined product experience.

## 13. Constraints, assumptions, and dependencies

**Non-negotiable constraints:**
The prototype should be responsive, self-contained, and runnable locally. Important interactions should work, and simulated behaviour should be clearly distinguished from real integrations.

**Known dependencies:**
No APIs, external services, or existing database have been provided.

**Assumptions the skill should avoid:**
- Do not assume users want a complex project-management tool.
- Do not assume every user tracks every area of life.
- Do not assume a habit should be marked missed on a day it was not scheduled.
- Do not present sample analytics as real user history.
- Do not invent user research findings or claim usability testing has happened.

## 14. Additional context

The main idea is to bring several everyday personal-management activities into one coherent experience. The product should help users capture information quickly, understand what needs attention, and reflect on progress without making them feel overwhelmed.

The experience should support quick daily use as well as deeper review over time. Make the different areas feel connected, but do not force users to use every feature.

---

## Final instruction to the UX skill

Use the attached `prompt.md` as the design and implementation standard. Treat this Life brief as the source of truth for the product requirements.

Research relevant products and common user experiences where current research tools are available. Identify recurring user frustrations and opportunities to make the experience better. Separate verified findings from assumptions and design hypotheses.

Independently develop the product strategy, user journeys, information architecture, visual identity, screen structure, and interaction patterns. Do not default to a conventional productivity dashboard or copy competitor interfaces.

Create a distinctive, polished, responsive, accessible end-to-end prototype. Include all important screens, menus, dropdowns, forms, confirmations, loading, empty, error, success, and edge states relevant to the defined workflows.

Use fictional sample data. Implement meaningful interactions. Identify simulated functionality and document technical limitations. Finish with accessibility and visual/functional QA findings.
