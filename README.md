# skills

Portable engineering craft skills for coding agents.

## Install

Install all skills or pick individual ones:

```bash
npx skills add mauricekleine/skills
```

In a Bun workspace, run through Bun so npm does not parse Bun-specific overrides:

```bash
bunx --bun skills add mauricekleine/skills
```

Install a single skill non-interactively:

```bash
bunx --bun skills add mauricekleine/skills --skill mk-improve -y
```

## Skills

| Skill | Purpose |
| --- | --- |
| [`mk-improve`](skills/mk-improve/SKILL.md) | Multi-mode alignment, KISS, taste, architecture, security, reliability, cleanup, and test-quality review (`light`, `branch`, `deep`, `cleanup`, `reconcile`). Defers to a repository's own `*-improve` skill when present. |
| [`mk-debugging`](skills/mk-debugging/SKILL.md) | Root-cause investigation before fixing: reproduce, trace backward, isolate one hypothesis, fix at the source, sweep siblings, and verify on the reported surface. |
| [`mk-oracle-testing`](skills/mk-oracle-testing/SKILL.md) | Test a whole defect class at once using reference, invariant, round-trip, idempotence, metamorphic, model-based, or differential oracles (`fast-check`, Hypothesis). |
| [`mk-taste`](skills/mk-taste/SKILL.md) | Evaluate and improve code, architecture, APIs, UI, and writing beyond correctness using Paul Graham's 14 "Taste for Makers" principles. |
| [`mk-optimistic-pragmatism`](skills/mk-optimistic-pragmatism/SKILL.md) | Decision framework for balancing quality, velocity, and security as one design problem, gating new rules or checks with evidence, and keeping canonical agent docs alive. |
| [`mk-hill-climbing`](skills/mk-hill-climbing/SKILL.md) | Opt-in protocol for bounded hill climbing over a working baseline across deterministic systems or benchmarks and stochastic LLM or agent evals, with hard fit gates, held-out verification, and anti-runaway stopping rules. |

## License

MIT. See [LICENSE](LICENSE).
