# Root-cause tracing

Bugs often show deep in a call chain: `git init` in the wrong directory, a file written to the wrong place, a database opened at the wrong path. Trace backward from the symptom to the original trigger and fix it there.

## Trace

1. **Symptom.** `git init` ran in `packages/core/`, the source tree.
2. **Immediate cause.** The code that did it: `execFile('git', ['init'], { cwd: projectDir })`.
3. **Caller and value.** Who called this, with what? `projectDir` was `''`, and an empty `cwd` resolves to `process.cwd()`.
4. **Keep climbing.** `WorktreeManager.create(projectDir)` ← `Session.initializeWorkspace()` ← `Session.create()` ← `Project.create(name, context.tempDir)` in a test.
5. **Origin.** The test read `context.tempDir` at the top level, before `beforeEach` set it, so it got `''`.

The fix belongs at step 5: make `tempDir` a getter that throws when read before setup. A check in `git init` would have hidden the bug (the empty directory is never a legitimate state there) and left the test reading uninitialised setup elsewhere.

## Instrument when you can't trace by reading

Log just before the suspect operation, with the values and the stack:

```typescript
console.error("DEBUG git init", { directory, cwd: process.cwd(), stack: new Error().stack });
```

- In tests, write to stderr (`console.error`); test loggers are often silenced.
- Log before the operation, not after it fails.
- Include directory, cwd, relevant environment variables and timestamps.
- Run and filter: `bun test 2>&1 | grep 'DEBUG git init'`. Read the test file names and line numbers in the stacks and look for the shared pattern.

Remove the instrumentation once the cause is found, or keep it as the cheap signal step 5 asks for if it would have shown the cause at first look.

## Find which test pollutes shared state

When a file or directory appears during a test run and you don't know which test creates it, bisect with the script in this skill:

```bash
~/.agents/skills/mk-debugging/scripts/find-polluter.sh '.git' 'src/**/*.test.ts' bun test
```

It runs each matching test file alone with the given runner (default `npm test`) and stops at the first one that creates the path. Run it from the repository root on a clean tree.
