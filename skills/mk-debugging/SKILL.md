---
name: mk-debugging
description: >-
  Find the root cause before fixing anything. Use on any bug, test failure, build or CI failure, or unexpected
  behaviour, before proposing a fix, and again whenever a fix fails.
---

# Debugging

Fix the fault, not the place it surfaced. The symptom is where a wrong state became visible; the root cause is the first place the system did something it should not, or failed to handle a state it should. Propose no fix until step 1 names that place. Simple bugs, urgent bugs and "obvious" bugs follow the same steps; the steps are faster than guessing.

## Steps

1. **Investigate.** Done when you can say what goes wrong, where it starts, and why.
   - Read the whole error: every line of the stack trace, the codes, paths and warnings.
   - Reproduce it. Note the exact command and inputs and whether it fails every time. If it won't reproduce, gather data; a guess is not a lead.
   - Check what changed: `git log`, the diff, dependency and config bumps, the environment.
   - Across components (CI → build → deploy, API → service → database), instrument each boundary once: log what enters and leaves, and whether config and environment arrive. The run shows which boundary breaks.
   - When the error sits deep in a call chain, trace the bad value backward to where it was born: [references/root-cause-tracing.md](references/root-cause-tracing.md). It also covers finding which test pollutes shared state.
   - When something fails only after a restart, suspect persisted state first: config, caches, lock files, serialized state.
2. **Compare.** Find similar code that works, or the reference implementation, and read it completely. List every difference from the broken case, including the ones that "can't matter".
3. **Hypothesise.** Write one sentence: "X is the cause because Y." Test it with the smallest change, one variable at a time. Confirmed: step 4. Refuted: form a new hypothesis from what you learned; revert the probe rather than stacking changes.
4. **Fix at the source.**
   - First make the failure reproducible on demand. Load `mk-improve`'s test-quality authoring gate and write a failing test at the seam that owns the fault. When there is no cheap test path, the real command from step 1 is the reproduction: run it and record that it fails.
   - Make one change that addresses the root cause. Leave refactors and "while I'm here" edits for their own change.
   - **Legitimacy test for guards.** Ask whether the state that triggered the symptom is legitimate. If the system may be in that state, the code that broke on it is the root cause and handling the state there is the fix. If the state should never exist, a check where it broke hides the bug: find and fix what produced the state. Guards, retries, swallowed errors, clamped values and discarded state are the usual disguises. A workaround that needs a paragraph of comment to justify it means the code is wrong.
   - **Sweep.** Search for every other instance of the same fault and fix them all in this change. When the fault belongs to a class with earlier fixes, load `mk-oracle-testing` and cover the class with one property.
   - Once the source is fixed, a boundary may also reject the illegal state loudly: [references/defense-in-depth.md](references/defense-in-depth.md).
5. **Verify on the reported surface.** Run the fix where the bug was reported: the same command, page, job or host, with the same inputs. Then run the covering tests and the suite around them. An inconclusive check (skipped, timed out, flaky, run somewhere else) is not a pass; find a check that can come out red. If the deciding fact took a deep dig to find, propose the cheap always-on signal that would have shown it at first look.

## When a fix fails

Return to step 1 with what the failure taught you. Never add a second fix on top of the first.

**Premise test.** When two fixes that share an assumption fail the same check, stop fixing. Write the shared assumption down as one sentence, then test it directly: find an observation that would come out differently if it were false, and make it. Look at how the failures are distributed, not only how large they are. If the evidence contradicts the assumption, the cause is elsewhere: look for what the failures share that the assumption did not predict. If it confirms the assumption, ask the next "why"; the earlier fixes treated a consequence. Remove the condition that causes the failure instead of compensating for it on every run.

Technical uncertainty is work: investigate, experiment, decide. A question reaches Maurice only when the premise test is inconclusive and the next step needs authority you lack (a shared-branch push, a deployment, spending, a scope change). Attended, ask him; as a subagent, put the question in your final report with a recommended answer.

## No root cause in the code

Some failures are truly external: a provider outage, timing outside your control, the environment. Handling them is legitimate exactly when the state is: a retry for a network call that may fail is a fix; a retry around your own race is not. Record what you ruled out and how, handle the state explicitly, and add the signal that would show it next time. Most "no root cause" verdicts are an investigation that stopped early, so check step 1 was complete first.

For flaky tests and arbitrary sleeps, wait on the condition itself: [references/condition-based-waiting.md](references/condition-based-waiting.md).

## Signs you skipped a step

Return to step 1 when you notice any of these:

- a fix in mind before you can name where the fault starts;
- several changes in one run, to "see if it works";
- a test deferred until after the fix;
- a pattern adapted from a reference you skimmed;
- a list of fixes without a trace behind them;
- each fix exposing a new problem somewhere else (run the premise test).

Adapted from obra/superpowers `systematic-debugging` (MIT) and cursor/plugins pstack (MIT).
