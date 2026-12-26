---
name: mk-optimistic-pragmatism
description: >-
  Use before proposing or adding any rule, limit, guard, hook, permission, check, policy or doc section, when
  deciding whether an existing constraint or mechanism earns its cost, when balancing quality, velocity and
  security, and when editing canonical agent primers such as AGENTS.md and CLAUDE.md.
---

# Optimistic pragmatism

Treat quality, velocity, and security as one design problem. Optimize the whole system; accept a cost in one pillar only when evidence shows a better total outcome. Before refining a rule, process, or component, check why it exists, what outcome it earns, and whether deleting it is simpler.

Within the authorized scope, ship the permanent fix with its concrete dependencies, tests, and docs rather than a workaround or deferred plan. Stop at the authorized outcome; do not expand into speculative edge cases.

## Make tradeoffs earn their cost

A valid tradeoff names the concrete outcome, current evidence, realistic likelihood and impact, blast radius, recoverability, and cost on the other pillars. Look first for a design that improves quality, velocity, and security together. When none exists, choose the smallest justified sacrifice, make recovery proportionate, and revisit the choice when new feedback changes the evidence.

Hard constraints and upfront prevention earn permanence only through a concrete threat (such as a credible P0/P1 security risk), a meaningful reduction in risk, and an operational cost proportionate to that reduction. Everywhere else, prefer bounded, reversible changes that are cheap to observe, undo, and repair, and diagnose observed behavior before adding layers, knobs, or policy.

Before adding or tightening a hook, guard, permission rule, or check, supply four things: a replay or count across every affected harness, its denominator and exclusions, a reason comment beside the rule, and a delete condition. Record the motivating model/version with the evidence; when a new model lands, `mk-routing-refresh` replays the motivating cases and deletes rules that no longer change behavior. A delegated brief that builds one names `mk-optimistic-pragmatism` and tells the worker to load it.

## Keep canon alive

Write `AGENTS.md`, `CLAUDE.md`, `LEAD.md`, `GOAL.md`, `PRODUCT.md`, and similar agent-facing documents in the present tense: the desired behavior, enduring principles, mental models, and current values an agent needs to start well.

- Integrate a lesson by sharpening, replacing, or deleting current guidance. Describe how to work now, not how the guidance evolved.
- Route history and rationale to Git, ADRs, logs, reports, or source notes. Route reminders and open work to trackers. Route repeatable mechanical invariants to code, tests, types, or configuration. Route situational detail behind a precise context pointer.
- Before adding an instruction, consider deletion, consolidation, rephrasing, relocation, and automated enforcement. Add prose only when agent judgment is the right layer and the guidance will materially improve future decisions.
- Give permanent context to a caution or guardrail only when it addresses a concrete recurring risk and remains the simplest proportionate response. State the desired behavior directly.
- Keep top-level documents short enough to act as primers. Specific incidents and catalogs of imagined failure modes dilute them.
