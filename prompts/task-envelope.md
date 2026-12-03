# Task envelope

The smallest useful task statement. It names the goal, the workspace and the
*evidence* - because "done" must be checkable without asking a second model.

```
Task: {goal}

Workspace: {workspace}
Acceptance evidence: {evidence}

Remember: one shell, your own timeouts, your own history. Print <<DONE>> with
the proving output when finished.
```

Why include the evidence line: a model that knows what will be checked chooses
cheaper paths. A model that is told only "fix it" runs until it feels finished.

Why not include a plan: a plan in the task is a plan the model will follow even
when the first command contradicts it.
