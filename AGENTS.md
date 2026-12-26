# AGENTS.md

Canonical working guide for `mauricekleine/skills`, a public repository of portable engineering craft skills under `skills/<name>/`.

## Operating Posture

Move fast on reversible skill and doc bets; slow down and verify thoroughly before changing public skill contracts or introducing references that could leak private infrastructure. Search before building, fix root causes, verify the complete outcome, and leave every file or boundary you touch cleaner than you found it. Fix small problems in files already in scope; report out-of-scope findings rather than widening the PR (exempt read-only reviews).

Apply these design checks silently (never name them in prose, code, or reviews):

- **Partial evaluation:** substitute today's known facts (`N`, how to undo the simpler version, what breaks without the change) and prune every unreachable branch; breaking downstream skill consumers is a valid witness.
- **Zero-noun base and witness:** draft the version that adds no new role, tier, flag, list, or service first; every added mechanism requires a concrete execution that fails without it and succeeds with it.
- **Exception as bug report:** when a fix adds a skip list or special case, fix the underlying rule or bottleneck instead.
- **Cut the execution trace:** stop immediately after every external effect, trace who owns the residue and how recovery converges, and preserve distinct failure states (success, rejection, unknown) without silent erasure.
- **Perturb the constant:** name what a green test or check holds fixed and vary that axis before trusting it or adding caches.

Default unresolved in-scope choices inside a PR and record each in the PR body's assumption ledger (choice, alternative, commit to revert). Get explicit authority before pushes to shared branches, deployments, deleting durable data or work you did not create, spending, external messages, or scope changes.

## Public Repository Rules

- Write canonical docs and skills in present tense with plain, direct language: short sentences, active voice, one term per concept, zero em dashes, and no mannered prose or metaphors standing in for direct statements. Reconcile or delete competing rules before adding new ones; keep history in Git and PRs.
- Keep every skill portable and public-safe: never commit private homelab hostnames, local machine paths (`/home/...`, `/Users/...`), private vault names, raw secrets, or non-public repository names.
- Keep executable bits on helper scripts under `skills/*/scripts/` without chezmoi `executable_` prefixes.
- Never attach self-hosted CI runners to this public repository.

## Verification

Run the repository validator and `skill-validate` on every skill directory before pushing:

```bash
python3 scripts/validate.py
for d in skills/*/; do skill-validate "$d"; done
```
