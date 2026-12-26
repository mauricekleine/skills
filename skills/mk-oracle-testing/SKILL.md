---
name: mk-oracle-testing
description: >-
  Test a whole defect class at once with an oracle, a property or a model (fast-check, Hypothesis). Use when writing
  or reviewing tests for code that pages, ranks, limits, merges or intersects results; escapes, redacts or truncates
  text; reruns, retries or deduplicates; or takes concurrent writers. Also use when a fix lands where the same kind of
  bug was fixed before, or a PR body says a case is still open. A repository's own oracle-testing skill takes
  precedence.
---

# Oracle testing

An example test proves the case its author imagined. An **oracle** decides whether any output is right for any input, so a generator can search the cases nobody imagined and the shrinker hands back the smallest one that fails. Use this skill to turn the defect _class_ into one property, where the alternative is one example test per bug.

When the repository has its own oracle-testing skill, follow that one: it carries the repository's gotchas and its catalogue of existing oracles. [EXAMPLE.md](EXAMPLE.md) walks one oracle end to end.

## Tools

- TypeScript and JavaScript: [fast-check](https://fast-check.dev). `fc.assert(fc.property(...))`, `fc.asyncProperty`, `fc.sample`, `fc.commands` with `fc.modelRun` / `fc.asyncModelRun`, and `fc.scheduledModelRun` for interleavings. Add it as a dev dependency at the version the repository's catalog or lockfile pins, if any.
- Python: [Hypothesis](https://hypothesis.readthedocs.io). `@given`, `@example` for kept counterexamples, `hypothesis.stateful.RuleBasedStateMachine` for models, `.example()` to sample a strategy.

The rest of this skill names fast-check calls; Hypothesis has an equivalent for each.

## Steps

### 1. Name the class

State the defect as a relation that must hold for every input, not as the one input that broke. "Page two loses a box" is an instance; "a paged read returns what an unpaged read returns, or says it is incomplete" is the class.

Search history for earlier instances before writing anything:

```bash
git log --format='%h %ad %s' --date=short -- <path> | grep -E '^[0-9a-f]+ \S+ fix'
```

Two or more fixes of the same shape in one module mean the class is live. Read their PR bodies for anything recorded as still open; that is where the oracle will find its first counterexample.

Done when the class fits one sentence that starts "for every".

### 2. Pick the oracle

Choose the cheapest oracle that decides correctness for the class:

| Oracle | The property | Fits |
| --- | --- | --- |
| Reference | The output equals a brute-force answer computed from the whole input | search, filtering, intersection, ranking over a modelled source |
| Invariant | A relation between input and output holds: counts, bounds, subset, order | limits and quotas: `results.length === min(limit × sources, available)` |
| Round trip | `decode(encode(x)) === x`, and the encoded form carries no forbidden token | escaping for Slack, HTML, terminals; serialisation |
| Idempotence | Running twice, or crashing at step k and rerunning, ends in the state one clean run reaches | bootstrap, installers, migrations, generators, receipts |
| Metamorphic | A known change to the input makes a known change to the output | timing, ranking: delay one leg and only that leg's duration grows |
| Model-based | Random command sequences against the code and a small model of its state agree after every step | registries, grants, leases, schedulers, concurrent refresh |
| Differential | Two implementations agree: old and new, paged and unpaged, cached and uncached | rewrites, caches, a pinned CLI contract |

Redaction is an invariant with a hostile generator: for any token embedded anywhere in any text, at any truncation length, no long substring of the token survives. Draw tokens from an alphabet disjoint from the code's fixed error wording, or a token that happens to spell part of that wording reads as a leak.

A round trip holds only over the inputs the code promises to preserve. HTML parsing normalises NUL and CR, and a terminal sanitiser drops controls on purpose, so restrict the round-trip generator to the promised domain and state the lossy part as its own invariant.

A metamorphic or permutation property alone passes when the feature is switched off: grouping that never groups is order-independent too. Pair it with an independent oracle for what the feature must produce.

An oracle asserts only what the contract promises. Checking a tie-break order the contract leaves open fails on a valid change; compare order only across strictly different ranks, or name the tie-break in the test title as part of the contract. An answer that claims no order ties every item. Check the change by mutating only the tie-break: the property still passes.

An oracle that computes its expectation from how the code works, such as how many pages the reader will request, drifts with the code and checks nothing. Have the model record what it observed, such as the page keys it served, and derive the expectation from that.

Done when you can say which column decides pass or fail.

### 3. Model the real thing

An oracle over an external source needs a model of that source. The model is a stub only if it emits what your code expects. Build it from what the real source does: the tool's own code at a named SHA, its schema or a recorded response. Model every limit the real source enforces: page size, offset ceiling, result cap, truncation and completeness flags, post-response filtering, and the order it returns. Model how it ends a stream too: a per-row cursor means a full final page needs one more empty read before the stream is done. Cite the source of each rule in the test.

Run the model against the real thing below it whenever the repository has a lane for that, such as a real Postgres or a Workers runtime. Substitute only what lies outside the repository. The oracle's own model of the code's state, such as a queue's lifecycle or the rows a page has loaded, is independent of the code and may describe anything inside it. A property that substitutes a transport proves the code above it; name the path it leaves to other tests, such as the RPC and SQL behind a UI.

Done when every behaviour the model has can be traced to the real source.

### 4. Write the generator to reach the edges

Generate sizes on both sides of every ceiling the code or model knows (0, 1, the ceiling, the ceiling plus one), duplicates and ties, recurring entries, the interesting item at every position, and a failure at every step. Draw the caller's own parameters too, such as `wanted` or `limit`, because a fix that holds at one page size often breaks at another.

Then sample the generator and read the distribution before trusting a green run:

```ts
for (const value of fc.sample(arbitrary, { numRuns: 50, seed: 42 })) console.log(summary(value));
```

A generator inside a test file cannot always be imported without starting the file's fixtures. Sample it with a temporary test in the same file, then delete the test and put the summary in the PR body.

For a command model, count the states the sequences reach and the commands the model accepts, not only the inputs drawn. Random command lists rarely reach a deep state such as a second lease expiry; generate the steps that lead there (claim, expire, sweep) as one command.

A property that passes because no generated input reached the edge proves nothing. Shape generators from records and arrays rather than `chain` where you can, so the shrinker can reduce them. A generator picking from a list of constant edge cases shrinks only toward the first constant; draw a small scalar that the test maps to the edge instead.

For concurrency, `fc.scheduledModelRun` awaits each command before the next, so commands never overlap on their own. Start the overlapping commands without awaiting them, then drain them with `scheduler.waitFor` so fast-check chooses the interleaving. A concurrency counterexample is the commands plus their order: keep both in `examples` by building the scheduler with `fc.schedulerFor` from the order the failure printed. A scheduler drawn with `fc.sample` and a seed replays the same order only while fast-check and the set of scheduled tasks stay the same; after either changes, the kept example can replay a different interleaving and pass.

Done when the sample shows inputs past each ceiling and the interesting item in the regions the code treats differently.

### 5. Assert correct or honest

When the code may legitimately return a partial answer, the property is "correct, or reports itself incomplete". Check soundness separately: every item returned belongs in the answer. Treat an unknown completeness flag as a claim to test. If `null` reaches a surface that warns only on `false`, a miss reported as `null` is silent.

Correct-or-honest also accepts code that fails or answers empty on every input. Add a usefulness property for what the code promises: a healthy source within the supported bound succeeds, and matches the search can reach fill the page.

A kept example for rollback or retry needs a state change to undo. Rolling back a delete that matched nothing passes whatever the code does.

### 6. Run it red, shrink, keep the counterexample

```ts
import fc from "fast-check";

test("a paged read returns every row or says it is incomplete", async () => {
  await fc.assert(fc.asyncProperty(arbitrary, async (input) => { /* oracle */ }), {
    examples: [[shrunkCounterexample]],
  });
});
```

Prove the property bites. In order of strength, it fails on:

1. the defect you are fixing;
2. the parent of an earlier fix in the class, checked out in a scratch worktree. Adapt only the setup: the fixture to that commit's API, the pinned property-testing library, and current test-support files. A failure in that setup is not a bite;
3. the earlier defect reproduced by hand in the current code, when its parent no longer runs or tests a contract that has since been removed;
4. a deliberate break (stop paging early, drop a check).

Say in the PR which one you used, and that the stronger ones were not run. Read the shrunk counterexample and explain it in one sentence. Fix the code, then add that counterexample to `examples` (Hypothesis: `@example`) so every run replays it first. Name the defect in a focused example test so a regression points at its cause, or point at the existing test that already names it.

A property over shared state cleans up in `finally`. Otherwise one failing case leaves rows behind, and every case the shrinker tries after it fails for that reason instead.

On a failure, fast-check prints the `seed` and `path`; pass both to `fc.assert` to replay it exactly. Under some runners (Bun among them) `fc.assert` can hide the inner assertion's message, so keep the shrunk input, `seed` and `path` from the failure output. A pure property keeps `numRuns` at whatever finishes within a second. A property over a real database, a DOM or shell scripts runs a handful of cases plus its kept examples; before opening the PR, run it once with a fixed seed and a large `numRuns`, and report that run.

Done when the property failed on the defect with a counterexample you can explain, passes after the fix, and the sampled distribution covers the edges.
