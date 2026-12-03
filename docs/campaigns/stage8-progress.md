# Stage 8 progress

**P8.1 OWNER ACCEPTED & CLOSED for the local synthetic read-scope demonstration.** Stage 7 base e621eaf98478e677b9c87f7262680a30a93cfdad. [PR 60](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/60) head a264fe78748dfa6b710ce627acce8bcc5b8714a0, protected squash 167cda353e4451be7952cbe91388351f37a99009, verified main tree 9d0aa5c9a8c5a0ad051eea5454e95c056fde0264. [CI test job](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46702036502/job/142837913832) reported 1,932 passed and one warning. Builder focused suite: 143 passed. Advisory Cloud reviewer reconstructed the exact candidate and returned Security GO and Correctness GO after repair cycle 1; pytest was unavailable to that reviewer. Reviewer isolation was unverified.

One agent read demo-api health; the same agent's other-resource request produced a denial and zero additional adapter calls. Incident-level isolation within a resource, a shared per-request correlation ID, durable audit recovery, production deployment and live cloud IAM were not demonstrated. Unsupported profile rejection was in the harness. Production and post-restore mutation remain NO-GO. D1 unattended publication is unaccepted. ADR-0006 remains PROPOSED.


**P8.2 OWNER ACCEPTED & CLOSED for the synthetic identity and authorization proof.**
PR #61 merged at 7fce598f02d8e338e35d84aa2f79dc314ce01519 with verified tree
b0b9e0c1c9f1df5fd1e3c968549f5e3273cd26cd. CI run 46724434960, job
142918364647: 1,933 passed, one warning. Independent advisory Security and
Correctness GO after cycle 1. Reviewer write isolation remains unverified.
Live GCP IAM, Kubernetes enforcement, Argo synchronization and provider validation
remain unverified. D1 is conditional. ADR-0006 remains proposed.

**P8.3 OWNER ACCEPTED & CLOSED for the bounded local identity scope.**
[PR #62](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/62), protected
squash `6e7f65b7b0acaf7fc9899592971239090d9f091f`, verified tree
`766aa654aedb9c749b1f236ce8e9871ec960ec13`.
[Mandatory CI](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46872714459/job/143430797423)
reported 1,958 passed and one warning. Advisory Security and Correctness GO.
The Builder observed native TokenRequest, TokenReview and authenticated Agent
RBAC denials on the original candidate. The repaired verifier was independently
validated offline. The reviewer inspected the native probe and logs without
rerunning them. Node cleanup was recorded. Issued lifetime, Pod projection and
rotation, Gateway runtime enforcement, network isolation, live GCP IAM, full
temporary-file and kubeconfig cleanup, and reviewer write isolation remain
unverified. The historical expired-approval setup failure remains unresolved.

**P8.4 OWNER ACCEPTED & CLOSED** for the bounded local read-only Compose
profile. [PR #63](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/63)
merged at `3338ec97204dd4f3c7b4caab1ac5dd9fd0af076b`, tree
`86c936efb03b789a49136411f0636d94078420b8`. Independent Security GO and
Correctness GO after repair 1/2. The Builder reported live Compose smoke and
cleanup. The final reviewer reproduced focused and relevant tests, doctor
and patch reconstruction. See the [Compose contract](../tasks/stage8/product-runtime.md).

The original PR did not start a CI run. The cause remains unresolved.
[Manual run](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46935521320)
passed on the exact head, but was supplemental. After the Owner reopened
the PR, the eligible [PR CI job](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46935982113/job/143657704942)
passed with 1,982 tests and one warning. Required branch protection remained
active. The historical approval-window setup error remains unexplained.

**P8.5 OWNER ACCEPTED & CLOSED** for the bounded disposable, read-only,
nonproduction Kubernetes and GitOps profile.
[PR #64](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/64) merged at
`fd7a4d84f7af2f2e40731d31e0d7fb37cb1f99b1`, tree
`612812575b136a6beeaaf3913f3b7a0376d888db`. Independent Security and
Correctness GO after repair 1/2. [Mandatory PR CI](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46948807370/job/143704237984)
reported 1,989 passed and one warning. The single authorized
[native GitHub job](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46949796783/job/143707574038)
passed on the squash merge, including TokenReview, bypass and subject
denials, malformed-evidence abstention, Argo reconciliation, admission
denial and cleanup. The independent reviewer did not rerun the cluster
or full suite. An earlier Builder authorized investigation abstained for
an unresolved reason.

The P8.5 PR check initially did not appear. A metadata-only reopen and
empty fast-forward preserved the tree and patch. Runs for both heads
eventually appeared. GitHub's documented Actions and Webhooks degradation
is the strongest supported explanation, without a per-event trace proving
causation. No separate Python dispatch supplied the mandatory gate.

**P8.6 / Stage 9.C OWNER ACCEPTED & CLOSED.** On 2026-12-03 the Owner
accepted the bounded nonproduction scope and closed Phase 1, including the
Stage 9 Product Completion Campaign. Learning & Demonstration Mode is active.

[PR #65](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/65) published
source version `0.2.0rc1` through protected squash
`bff465c9ffa49a2b2a8e61374cc1ad98d2263d08`, tree
`5fa6292aa60a16d26b1645ea384dc7943bf508ba`. The independent exact-tree
review returned Security GO, Correctness GO and artifact integrity PASS.
Repairs used 0/2. [Mandatory PR CI](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/47080081940/job/144161411449)
reported 1,989 passed and one warning on checkout
`a0f7da2fcd688d270e69390bb1bf957cf01d970f`, whose tree matched the squash.
P8.5 native results above remain tied to their original runtime revision.
Browser clicks and interactive Passport downloads remain unverified.
[PR #55](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/55) was closed
as superseded after verification of its head and the replacement Interview Lab.

The squash and tree above remain the accepted Phase 1 runtime and evidence
baseline. Subsequent documentation revisions record acceptance without
extending it to a new runtime. Phase 2 is deferred. D1 is conditional and
paused. ADR-0006 remains proposed. Production and post-restore mutation
remain NO-GO. See the [release checklist](../portfolio/release-readiness.md)
for the separate distribution gates.
