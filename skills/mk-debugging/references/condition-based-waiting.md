# Condition-based waiting

Flaky tests often guess at timing with a fixed delay. They pass on a fast machine and fail under load or in CI. Wait for the condition you care about instead of a guess at how long it takes. A test that needed `sleep(100)`, then `sleep(500)`, then `sleep(2000)` is two failed fixes sharing one premise ("it just needs more time"): run the premise test.

```typescript
// Guessing
await new Promise((r) => setTimeout(r, 50));
expect(getResult()).toBeDefined();

// Waiting on the condition
await waitFor(() => getResult(), "result");
expect(getResult()).toBeDefined();
```

## Helper

Use the framework's own helper when it has one (Testing Library `waitFor`, Playwright `expect.poll`). Otherwise:

```typescript
async function waitFor<T>(condition: () => T | undefined | null | false, description: string, timeoutMs = 5000): Promise<T> {
  const start = Date.now();
  while (true) {
    const result = condition();
    if (result) return result;
    if (Date.now() - start > timeoutMs) throw new Error(`Timed out after ${timeoutMs}ms waiting for ${description}`);
    await new Promise((r) => setTimeout(r, 10));
  }
}
```

- Poll about every 10 ms; 1 ms burns CPU.
- Always set a timeout with an error naming what never happened.
- Read state inside the loop; a value cached before it never changes.

| Waiting for | Condition |
| --- | --- |
| an event | `() => events.find((e) => e.type === "DONE")` |
| a state | `() => machine.state === "ready"` |
| a count | `() => items.length >= 5` |
| a file | `() => existsSync(path)` |

## When a fixed delay is right

Only when the test checks timed behaviour itself (debounce, throttle, a tick interval). Wait for the triggering condition first, then delay by a duration derived from the known timing, with a comment saying why:

```typescript
await waitForEvent(manager, "TOOL_STARTED");
await new Promise((r) => setTimeout(r, 200)); // two 100 ms ticks of partial output
```
