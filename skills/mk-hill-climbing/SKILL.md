---
name: mk-hill-climbing
description: >-
  Opt-in protocol for bounded hill climbing over an existing working baseline when improving a graded metric
  (accuracy, quality, latency, throughput, or cost) with automated guardrails and held-out verification. Covers
  both deterministic systems or benchmark loops and stochastic LLM, prompt, skill, or classifier evals. Do not
  use as a default workflow, and decline it for bug fixing (use mk-debugging), binary correctness invariants
  (use mk-oracle-testing), greenfield prototyping or discovery, ordinary feature builds, or subjective work
  without a calibrated signal. A repository's own hill-climbing or performance skill extends this one.
---

# Hill climbing

Hill climbing is an opt-in experimental method for moving a graded metric up from an existing working baseline. It is never a default way of working. When a repository has its own hill-climbing or performance skill, follow its domain metrics, floors, and oracles on top of these rules.

## 1. Fit gate

Run this check before building a harness or starting a loop. Proceed only when all five conditions hold:

1. **Working baseline.** The target already runs end to end.
2. **Graded headroom above noise.** Meaningful improvement is possible above measurement variance, and success is a continuous or probabilistic curve rather than a binary invariant.
3. **Hard correctness guardrails.** Automated tests or oracles exist (or can be locked first) so optimizing the primary metric cannot silently break semantics.
4. **Cheap, attributable surface.** Small reversible edits run fast enough to test hypotheses cleanly, an upper-bound impact check shows the bottleneck can matter, and open PRs or prior records do not already cover the work.
5. **Grounded signal.** Evaluation uses real tasks, traces, or workloads, or a capped 1 to 2 round synthetic pass intended only to validate heuristics before collecting real data.

Refuse hill climbing and route elsewhere when a better method owns the problem:

| Problem shape | Route instead |
| --- | --- |
| Bug, test failure, or broken invariant | `mk-debugging` (root-cause tracing, not guess-and-keep edits) |
| Binary correctness contract (auth, secrets, quotas, isolation, protocol state machines) | `mk-oracle-testing` and deterministic tests |
| Greenfield prototype or product discovery (zero working baseline) | Build the happy path first; record at most a one-sentence north-star metric |
| Ordinary feature build, refactor, or subjective work without validated ground truth | Normal engineering and `mk-taste` |
| Continuous production or fleet monitoring ("what keeps breaking?") | Observability first; hill climbing tests changes on one chosen flow |

## 2. Build and lock the ruler

Separate the evaluator and correctness guardrails from the editable target. Lock evaluation scripts, fixtures, and correctness checks before round 1 (with a content hash or explicit off-limits rule). Never let the optimizing loop weaken its own ruler.

Verify the measurement pipeline before running real candidates:

- **Smoke-test the grader.** Run stand-in checks (an oracle expected near 100%, a null or unchanged baseline expected near 0%, and deliberately weak negative controls for subjective or A/B grading) to prove the grader distinguishes good from broken.
- **Check mechanism wiring.** Confirm that toggling the lever you plan to edit changes the score, and recompute the headline metric directly from raw per-case outputs.
- **Separate plumbing from capability.** Log timeouts, crashes, API errors, and truncated runs separately (`errors.jsonl` or `crash` status). Never average infrastructure failures in as zero scores.
- **Check for observational ceilings.** If positive and negative cases share identical observable inputs, surface the collision and fix the observables instead of climbing an unreachable gate.
- **Measure baseline noise empirically.** Before round 1, measure run-to-run variance on the baseline (repeated runs for stochastic targets; paired `stock, candidate, control` blocks for timing targets) and verify headroom exceeds noise.
- **Protect the held-out set.** Split training/development and held-out confirmation sets randomly by natural unit (source document, repository, fixture family, session), never by baseline score. Keep held-out cases, answers, and traces outside the optimizer's read path. Score the held-out set at most once per promotion, and retire any case whose failure details leak into tuning.

Before the first edit, write a compact state record on disk (outside the product diff, in a scratch or gitignored run directory) naming:

1. Primary metric and unit.
2. **Minimum practical impact floor** in absolute terms (never a relative percentage alone) plus neighboring regression vetoes.
3. Hard budget ceiling (max attempts and wall-clock limit).
4. Concrete ship-or-kill exit condition.

## 3. Choose the execution track

### Track A: Deterministic and systems optimization

Use for latency, throughput, memory, parsers, compilers, and deterministic rule or detection engines.

- **Bound end-to-end impact first.** Measure the full user action or workflow before optimizing a subcomponent. Microbenchmarks diagnose causes; they never justify shipping on their own.
- **Check hard limits early.** Run correctness oracles (`mk-oracle-testing`), boundary limits, permission checks, and edge cases before long benchmark runs. An average speedup never excuses a correctness failure.
- **Use paired or interleaved blocks.** Randomize execution order inside balanced blocks containing `stock`, `candidate`, and a second unchanged `control` run under matched build flags and clean state resets. Require the `stock` vs `control` A/A check to stay within noise before trusting any gain.
- **Keep comparisons symmetric.** When comparing a new approach or rewrite against an existing baseline, give the baseline an equal optimization budget so algorithmic improvements are not misattributed to a rewrite.
- **Drive hypotheses from evidence.** Form edits from profiles, allocation counts, or per-case error buckets. Keep an untracked `results.tsv` or `results.jsonl` outside Git history so reverting failed edits never erases the ledger.

### Track B: Stochastic, LLM, and agent optimization

Use for prompts, skills, tool descriptions, retrieval pipelines, classifiers, and model or effort routing.

- **Analyze real errors before automating.** Inspect representative traces manually first. Fix clear engineering bugs directly instead of building an optimization loop around them.
- **Pick the cheapest valid grader.** Use programmatic verification for constrained outputs. For open-ended outputs, use checkable binary pass/fail rubric claims or blind randomized pairwise A/B comparisons against a frozen baseline output. Avoid uncalibrated 1 to 5 Likert scales, and do not self-judge with the exact model under test. Validate automated judges against human labels and re-check periodically for criteria drift.
- **Grade outcomes and reset state.** For agents, grade final workspace or database state rather than rigid tool-call sequences, and start each trial from a clean resettable state.
- **Keep loop state on disk and analysis fresh.** Persist scores and artifacts on disk. Spawn a fresh context or subagent for failure analysis, passing only training traces and training rows (never held-out transcripts).
- **Pre-register predictions and check variance.** State the expected gain and falsifier before each edit, run a brief de-fluff pass on prompt or skill edits, and check build variance when tuning prompts that generate intermediate stochastic artifacts.
- **Reuse native tooling when it fits.** In Claude Code on a first-party Claude API app, you may delegate the LLM eval harness and report viewer to Anthropic's `claude-api` skill while keeping this skill's fit gate and stopping rules.

## 4. Climb, audit stalls, and stop

- **One hypothesis per round.** Size each change to clear the noise floor. Snapshot or commit before running, log every kept and rejected attempt, and revert immediately on failure, regression, or movement inside noise.
- **Check identity-based regressions.** Compare per-case gains and losses, not only the aggregate net score. Report tradeoffs on the Pareto frontier instead of letting silent losses hide behind net gains.
- **Apply the simplicity criterion.** All else equal, simpler code and shorter prompts win. Reject complex patches whose incremental benefit barely clears noise; keep simplifications that match the best score.
- **Treat time strictly as a ceiling, never a floor.** A wall-clock budget caps spend and runtime; it is never a completion requirement. Never disable early stopping or invent synthetic sub-problems to fill remaining hours.
- **Cap purely synthetic loops.** Run at most 1 or 2 short synthetic rounds to shake out obvious heuristics and verify the harness. Once synthetic ambiguity or a ceiling appears, stop climbing and collect real-world ground truth before continuing.
- **Run a stall audit.** After 2 or 3 consecutive rejected or flat rounds, stop editing and classify the remaining failures: artifact or code gap, grader or benchmark flaw, harness or infrastructure error, structural or observability ceiling, or measurement variance.
- **Use an anti-myopia escape hatch.** When the stall audit confirms real headroom but incremental edits plateau or grow ugly (`mk-taste`), run a premise test (`mk-debugging`) or try one bounded structural jump (or a fresh-context parallel fork from the best state). If that stalls too, stop cleanly.

## 5. Confirm and ship (or stop with zero changes)

1. **Simplify and rebuild clean.** Strip non-essential complexity and every benchmark or test-only switch from the winning candidate, then rebuild with shipping settings.
2. **Confirm once on fresh `main`.** Run independent confirmation on the untouched held-out set against current `main`. When stacking multiple changes, run leave-one-out ablation to prune edits that do not pull their weight.
3. **Keep experiments out of the product diff.** Commit only the shippable product change and focused regression tests. Keep scratch harnesses, experiment ledgers, and synthetic generators outside the PR, and re-check for overlapping PRs before opening one.
4. **Treat zero changes as a valid win.** If no candidate clears the practical impact floor, holds up on held-out confirmation, and preserves every guardrail, stop cleanly, record the decision and revisit trigger, and recommend not merging.

Adapted from Anthropic's `claude-api` eval and hill-climbing playbook, Andrej Karpathy's `autoresearch` (MIT), and Hamel Husain and Shreya Shankar's evaluation field guides.
