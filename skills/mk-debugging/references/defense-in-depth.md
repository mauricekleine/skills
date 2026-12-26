# Defense in depth

Read this after the root cause is fixed at its source. A single fix can be bypassed later by another code path, a refactor or a mock. Checks at the boundaries the bad value crossed make the bug impossible to reintroduce quietly.

## The rule that keeps it honest

A boundary check here **rejects a state that should never exist, loudly**: it throws or fails with a message naming the value. It never substitutes a default, skips the work, retries or clamps. Those tolerate the illegal state and hide the next occurrence, which is the guard the legitimacy test in `SKILL.md` forbids. If a state is legitimate at a boundary, handling it there is ordinary code, not defense in depth.

Add a check only where the bad state could plausibly arrive by another path. One at the entry point plus one guarding a dangerous operation is usually enough.

## Layers

| Layer | Purpose | Example |
| --- | --- | --- |
| Entry point | Reject invalid input at the API boundary | `createProject` throws when `workingDirectory` is empty, missing or not a directory |
| Business logic | Reject data that makes no sense for this operation | `initializeWorkspace` throws when `projectDir` is empty |
| Environment guard | Refuse a dangerous operation in the wrong context | In tests, `gitInit` throws for any directory outside the temp dir |
| Instrumentation | Leave a signal for the next investigation | Debug log with directory, cwd and stack before `git init` |

```typescript
async function gitInit(directory: string) {
  if (process.env.NODE_ENV === "test" && !resolve(directory).startsWith(resolve(tmpdir()))) {
    throw new Error(`Refusing git init outside the temp dir during tests: ${directory}`);
  }
  // ...
}
```

## Apply

1. List every point the bad value passed through, from the trace.
2. Pick the boundaries where another path could deliver it.
3. Add a loud rejection there, and a test that bypasses the earlier layer to prove the later one catches it.
