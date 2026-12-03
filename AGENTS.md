# Adaptive AgentOps engineering instructions

Stages 0–7 are closed within their accepted scopes. See the historical [Stage 4 progress ledger](docs/campaigns/stage4-progress.md). P8.1–P8.6 are Owner accepted
and closed within the scopes in `docs/campaigns/stage8-progress.md`.

Phase 1 is product-first. Stage 9.A is P8.4 Integrated Product Runtime,
Stage 9.B is P8.5 Automated Kubernetes & GitOps Lab, and Stage 9.C is P8.6
Portfolio Release. The Owner accepted P8.6 and closed Phase 1 on 2026-12-03.
Learning & Demonstration Mode is active for the bounded nonproduction scope.
Phase 2 is deferred. Tags, GitHub Releases, packages and OCI distribution
require separate Owner authorization. `docs/campaigns/stage8-progress.md`

DevLoop D1 is conditional and paused. The current workflow is supervised
Builder, independent advisory review, and trusted Owner publication.
Production and post-restore mutation remain NO-GO.

Resolve routine blockers within existing authority using official
documentation, implementation and prior evidence. Verify exact remote
state and provider status before retriggering CI. Prefer tree-preserving recovery. Preserve
mandatory CI, exact-tree Security and Correctness review, and Owner gates.
Record nonblocking work in the next package backlog.

## Source of truth

1. **Approved architecture, security and task contracts.** Read the [security rules](SECURITY.md), [Stage 4 architecture](docs/architecture/stage4-local.md), and the owner-approved contract for the task. See the [Stage 4.2 contract](docs/tasks/stage4/4.2-scoped-delegation-contract.md) for a historical accepted admission boundary; future work requires its own approved task contract.
2. **Repository code and tests.** Use the verified task base to establish implemented behavior. Escalate a conflict with an accepted contract.
3. **Verified project evidence.** GitHub reviews, CI runs, and owner decisions establish what was reviewed, tested, and accepted. Match evidence to its exact revision and scope.
4. **Historical material.** Drafts, superseded sources, discussions, and model output provide context. They confer no authority.

## Mandatory invariants

- Default deny and mediate every tool operation through the Control Plane.
- Model output, agent input, and caller-supplied identity confer no authority.
- Use strict typed proposals and immutable pending actions. Preserve fingerprints, scope, and expiry.
- Require human approval for mutations. Consume approval and reserve dispatch atomically. Permit at most one controller-mediated mutation attempt and never retry an uncertain outcome automatically.
- Fail closed on authentication, authorization, binding, expiry, required audit, and ambiguous persistence failures. A recorded proposal decision grants no execution authority.
- Protect existing Stage 2 and Stage 3 contracts and accepted Stage 4 boundaries. Independent security review precedes changes to security rules, identities, authorization, or credential handling being committed or pushed.

## Campaign Coordinator, Builder and independent reviewers

The Builder coordinates work through candidate freeze and seeks independent
advisory Security and Correctness review of the exact candidate. Reviewer
write isolation and credential-free Builder isolation are unverified. The
trusted Owner publication context handles publication, mandatory CI, protected
merge and exact merged-tree verification after separate authorization.

The Builder confirms the approved task, exact base, and file scope, creates an
isolated worktree, and makes minimal changes. Run relevant deterministic
tests, retain actual outcomes, and record any missing verification.

The independent Reviewer inspects the exact diff, approved contract, threat
assumptions, and evidence. The Reviewer stays read-only, reports findings
with severity and reproducible evidence, and recommends GO or NO-GO. The
Builder may repair only in-scope findings and must revalidate any repair.
Bind every review to the exact base, staged tree and binary diff SHA-256.
Material changes invalidate prior review. Use at most two total repair
rounds across review and CI. Record actual reviews, tests and approvals.
Follow the [developer loop](docs/developer-loop.md) for review and publication.

## Authority and stop conditions

The owner's [Stage 4 campaign contract](docs/campaigns/stage4-autonomous-completion.md)
authorized the completed Stage 4 work only. **That campaign is closed; unused
native dispatches do not transfer to Stage 5.** The Stage 5 campaign is also
closed. Future publication, merges and privileged native execution require
fresh, explicitly scoped owner authorization. Preserve exact-diff independent review, CI, identity and spending
gates. Formal milestone acceptance remains with the owner. Runtime human
approval for Control Plane mutations remains mandatory.

Stop the affected operation for unresolved approval provenance, a changed base
or unreviewed diff, unsafe setup, missing evidence, unresolved blocking findings,
or exhausted repair cycles. Resolve ordinary failures within the approved scope
and escalate exceptions under the campaign contract.

Repository instructions guide the agent. The sandbox, OS identity and
access controls, and host permissions enforce their respective boundaries.
