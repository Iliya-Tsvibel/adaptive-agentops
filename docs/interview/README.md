# Adaptive AgentOps — Interview Lab (Stages 0–6)

**Purpose:** study the engineering choices, failure paths, security guarantees and evidence of the local project. These are *learning notes*, not new normative architecture decisions or claims of production readiness.

**Study order:**
1. [Stage 0 — Environment and engineering foundations](stage-00-environment.md)
2. [Stage 1 — PRD, threat model and permission contract](stage-01-requirements-threat-model.md)
3. [Stage 2 — Deterministic authorization and transactions](stage-02-policy-approval-sqlite.md)
4. [Stage 3 — Local LLM, tool boundaries and evaluation](stage-03-llm-evals.md)
5. [Stage 4 — Linux identity, delegation, dispatch and replay](stage-04-identity-delegation.md)
6. [Stage 5 — Synthetic offline reconciliation, diagnostics, evaluations and reliability](stage-05-offline-reconciliation-evals-reliability.md)
7. [Stage 6 — Docker, Kubernetes, Argo CD, GitOps and one-prompt–one-stage methodology](stage-06-docker-kubernetes-argocd-gitops.md)
8. [Cross-stage interview stories and the autonomous development loop](engineering-stories.md)

## Reading protocol

For each stage, answer aloud:
- **Problem:** What risk or missing capability motivated the stage?
- **WHY:** Why this design rather than simpler or more fashionable alternatives?
- **HOW:** Trace one real request through the code and data model.
- **FAILURE MODE:** What happens when a process crashes, a commit is ambiguous, a policy check fails or the result is missing?
- **SECURITY:** What trust boundary is actually enforced, and what remains trusted?
- **TRADE-OFF:** Which useful functionality or availability did we intentionally sacrifice?
- **EVIDENCE:** Which accepted tests, commit and run demonstrate the claim?
- **MY ROLE:** Distinguish owner-driven architecture and acceptance from AI-assisted implementation.

Do not memorize an impressive story you cannot reproduce. Open the relevant code and tests and explain them in your own words. The final multi-stage interview cheat sheet is deferred until Stage 9 / comprehensive Work review. Stage 6's dedicated study note documents the **one prompt — one Stage** bounded-autonomy method; it creates no new execution authority.

## Current claims and provenance

- These notes cover Stages 0–6. Stage 4 is accepted for its bounded local identity/dispatch scope; Stage 5 is separately accepted for synthetic offline, nonproduction reconciliation; Stage 6.E for native scoped read-only inspection; and full Stage 6 for the disposable single-node Docker, Kubernetes and Argo CD/GitOps lab. **These are distinct scopes. Production remains NO-GO.**
- Stage 4 executable acceptance SHA: `34c38d9087b5c34b97fa3d4b68cafc3dc8219e0a`; owner acceptance: [PR #24 comment](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/24#issuecomment-7188763211).
- Stage 4 cumulative native evidence: [32/32 markers](../stage4-acceptance.md) on a disposable native Ubuntu runner.
- Stage 5 accepted implementation: `1002b9c838fb42041b45f6b73104bc87cc20490f`; [formal owner sign-off](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/32#issuecomment-7203198226), [acceptance report](../stage5-acceptance.md). Post-acceptance hardening [PR #36](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/36) added 19 regressions; the final documented CI count is 1,865. Stage 5 native use 0/4, closed.
- Stage 6 accepted implementation: `33e8fee62c77100ddd6b59c6898844258268670c`; [runtime acceptance](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152784207/job/141002827322) (11/11 actual Kubernetes + Argo markers), [owner closure #54](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/54), closure main `d861f2318b9536e303a84b35685c243970268e5b`, [CI](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46156754155/job/141014988385) 1,898 passed. Separate Docker hybrid evidence was 3/3 Docker, 32/32 Stage 4 and 7/7 Stage 6.E on a different assessed runtime. Campaign 6/8 closed; both unused authorizations expired.
- Earlier acceptance and limitations: [Stage 2 security](../stage2-security.md), [Stage 3 acceptance](../stage3-acceptance.md).
- Normative identity decisions: [ADR-0001](../decisions/ADR-0001-stage4-identity-boundaries.md).
- Stage 1 historical specification source: **Corrected Baseline v0.1.1** in the ChatGPT IT Projects Project Sources (PRD, Architecture, Threat Model, Permission Matrix, Decision Record). It predates implementation.
- Stage 0 source: completed Environment Setup & Audit Project Source, not a comprehensive inventory of installed tool versions.

### Words that must not be conflated

`proposal ≠ authority`; `authentication ≠ authorization`; `delegation ≠ approval`; `reservation ≠ effect`; `audit event ≠ proof of delivery`; `UNKNOWN ≠ failure`; `at-most-one dispatch attempt ≠ exactly-once external side effect`; `synthetic or OS-UID approver ≠ MFA-verified physical human`.

## How to rehearse

1. Explain every stage in 60 seconds without looking.
2. Explain the concrete request path in 5 minutes, with a whiteboard.
3. Reproduce one positive and one negative verification from a disposable environment.
4. Explain an unresolved failure and the exact evidence needed to investigate it.
5. Say explicitly what the system does *not* prove.

These files are versioned learning materials. Update a claim only after checking the exact accepted artifact and source, and cite the change in a reviewed PR.
