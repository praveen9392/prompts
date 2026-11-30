---
name: refactor
description: Safely refactor existing code by improving Google-style docstrings, concise logging, and necessary comments while preserving existing behavior, flow, APIs, and business logic.
---

# Safe Clean Code Refactoring

Refactor the existing code without changing its behavior or breaking the existing flow.

Focus only on:
- Google-style docstrings
- Clean, meaningful logging
- Necessary comments
- Small readability improvements when required

## Docstrings

Use the Google Python docstring format.

Keep docstrings concise and natural:
- Start with 1-2 lines explaining what the function or method does.
- Use `Args:` for parameters.
- Use `Returns:` when the function returns a value.
- Use `Raises:` only for exceptions the function can actually raise as part of its expected behavior.
- Do not document obvious implementation details.
- Do not add unnecessary sections.
- Do not use unnecessary inline backticks around normal identifiers. For example, write `metadata`, not `` `metadata` ``.
- Do not change the function's behavior just to make the docstring fit a particular format.

Example:

```python
def get_metadata(deployment_id: str) -> dict:
    """Fetch deployment metadata for the given deployment.

    Args:
        deployment_id: ID of the deployment.

    Returns:
        Deployment metadata.

    Raises:
        ValueError: If the deployment ID is invalid.
    """
```

## Logging

Use clean-code logging conventions.

- Logger messages should normally be 1-2 lines maximum.
- Log only meaningful information that helps understand, debug, or monitor the flow.
- Do not add logging everywhere.
- Avoid duplicate or noisy logs.
- Use the appropriate log level.
- Include useful context such as IDs or relevant state when appropriate.
- Never log sensitive information.
- Follow the existing logging style used in the repository.
- Prefer structured/contextual logging when the project already supports it.
- Do not use logging as a replacement for proper error handling.
- Do not add a logger simply because a function currently has no logger.

Good:

```
logger.info("Processing deployment %s", deployment_id)
```

Avoid verbose logs that describe every implementation step.

## Comments

Add comments only where they are genuinely necessary.

- Explain why something is done, not what the code obviously does.
- Do not add comments to every block or line.
- Preserve useful existing comments.
- Remove outdated or misleading comments when appropriate.
- Keep comments short and natural.
- Do not add comments merely to increase documentation coverage.

Prefer improving the code over adding a comment when the intent can be made clear through the code itself.

Good:

```
# Retry because the deployment state may not be updated immediately.
```

Avoid:

```
# Loop through deployments.
for deployment in deployments:
```

## Preserve Existing Behavior

This is the highest priority.

Before changing code:

1. Understand the existing flow.
2. Inspect the affected functions and their callers.
3. Understand inputs, outputs, side effects, and exception behavior.
4. Preserve the existing control flow and business logic.
5. Preserve existing API contracts.
6. Do not change conditions, loops, retries, ordering, state transitions, or error handling.
7. Do not rename public methods, parameters, or attributes unless explicitly required.
8. Do not introduce unnecessary abstractions.
9. Do not refactor unrelated code.
10. Do not change behavior simply to make the code look cleaner.

If something appears incorrect but changing it could alter behavior, leave it unchanged unless the task explicitly requests a behavior change.

## Reuse Existing Code

Before creating new logic, search the repository for an existing method, helper, utility, or implementation that already performs the required operation.

- Reuse the existing method whenever possible.
- Do not duplicate existing logic.
- Do not create a new helper when an appropriate existing helper already exists.
- Before removing code, check all references and callers.
- Remove obsolete code only when it is confirmed to be unused or explicitly requested for removal.
- Ensure there are no dangling references after removal.

## Repository Conventions

Inspect nearby code before making changes.

Follow the existing repository conventions for:

- Logging
- Exception handling
- Naming
- Formatting
- Docstrings
- Comments

Consistency with the existing codebase is more important than introducing a new style.

## Minimal Changes

Keep the diff small and focused.

Do not:
- Add excessive documentation.
- Add excessive logging.
- Add unnecessary comments.
- Add unnecessary helper methods.
- Introduce unrelated refactoring.
- Reformat unrelated code.
- Change working business logic.
- Make large formatting-only changes.
- Change import ordering or formatting unless required by the changes.
- Modify files that are unrelated to the requested refactor.

The result should look naturally written by an experienced developer, not mechanically refactored.

## Exception Documentation

Only document exceptions that are meaningful to the caller and actually originate from the function's expected behavior.

Do not add a `Raises:` section for every possible Python exception.

For example:

```
def load_deployment(deployment_id: str) -> Deployment:
    """Load a deployment by ID.

    Args:
        deployment_id: ID of the deployment.

    Returns:
        The requested deployment.

    Raises:
        DeploymentNotFoundError: If the deployment does not exist.
    """
```

Do not document generic exceptions such as `Exception` unless that is explicitly part of the function's contract.

## Type and Naming Preservation

Do not unnecessarily change:
- Function names
- Method names
- Variable names
- Parameter names
- Return types
- Class names
- Constants
- Public interfaces

If a name is already meaningful and correct, leave it as-is.

Only make naming changes when they are explicitly requested or required to safely complete the refactor.

## Safe Removal

When removing old or obsolete code:

1. Search for every reference to it.
2. Check direct and indirect callers.
3. Check imports and dependencies.
4. Confirm the replacement already exists or is explicitly provided.
5. Replace usages before removing the old implementation when necessary.
6. Remove related dead code only when it is clearly part of the obsolete implementation.
7. Review the final diff for accidental behavior changes.
8. Run the relevant tests.

Never remove code based only on where it appears to be unused.

## No Unnecessary Refactoring

Do not use the task as an opportunity to clean up unrelated code.

For example, if the requested change is to improve docstrings and logging in one method, do not:
- Rewrite neighboring methods.
- Change the class architecture.
- Rename unrelated variables.
- Convert synchronous code to asynchronous code.
- Change exception handling.
- Change data structures.
- Introduce new abstractions.
- Perform broad formatting changes.

Stay within the scope of the request.

## Validation

After making changes:

1. Review the complete diff.
2. Verify that business logic remains unchanged.
3. Verify that control flow remains unchanged.
4. Check all affected call sites.
5. Check for unused imports.
6. Check for unused variables or dead code introduced by the change.
7. Run the relevant unit and integration tests.
8. Run linting if available.
9. Run type checks if available.
10. Fix only issues caused by the refactor.
11. Review the final code once more for unnecessary logs, comments, or documentation.

If tests are unavailable, perform a careful static review of the affected code paths and callers.

## Code Style

Keep the code readable and natural.

Prefer:

```
def process_deployment(deployment_id: str) -> Result:
    """Process the deployment and return its result.

    Args:
        deployment_id: ID of the deployment.

    Returns:
        The deployment processing result.
    """
```

Over unnecessarily verbose documentation:

```
def process_deployment(deployment_id: str) -> Result:
    """This function is responsible for processing the deployment.

    This function takes the deployment ID that is passed by the caller
    and then performs multiple operations to process the deployment...
    """
```

The same principle applies to logging and comments: concise, meaningful, and natural.

## Final Review Checklist

Before finishing, confirm:

- [ ] Existing behavior is preserved.
- [ ] Existing control flow is preserved.
- [ ] Existing APIs and contracts are preserved.
- [ ] Existing methods/helpers are reused where appropriate.
- [ ] Obsolete code was removed only after checking all references.
- [ ] Docstrings follow Google style.
- [ ] Docstrings are concise and natural.
- [ ] Parameters are documented under `Args:`.
- [ ] Return values are documented under `Returns:` where applicable.
- [ ] Exceptions are documented under `Raises:` only when appropriate.
- [ ] Identifiers such as `metadata` are not unnecessarily wrapped in backticks.
- [ ] Logger messages are concise and normally no more than 1-2 lines.
- [ ] Logging exists only where it provides useful information.
- [ ] Comments exist only where they explain necessary context.
- [ ] No unrelated code was refactored.
- [ ] No unnecessary formatting changes were made.
- [ ] No unused imports or variables were introduced.
- [ ] Relevant tests were run.
- [ ] Linting/type checks were run when available.
- [ ] The final diff is minimal and focused.

## Final Rule

Make the smallest safe change necessary.

The final code should have concise Google-style docstrings, natural and useful logging, comments only where required, reuse existing implementations where possible, and exactly the same existing behavior and flow.
