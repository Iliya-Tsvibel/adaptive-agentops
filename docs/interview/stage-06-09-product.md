# Interview Lab — Stages 6–9

| Stage | Explain the boundary | Evidence |
| --- | --- | --- |
| 6 · Docker and GitOps | Stage 6.D containerized the Agent client while preserving native UID/PID peer checks through a private shared PID arrangement. The separate kind lab ran one Restricted Pod with local role-specific mounts and real protocol probes. Argo reconciled metadata under RBAC and independent admission. | [Stage 6 assessment](../stage6-k8s-gitops-assessment.md), [PR #54](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/54), [native job](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152784207/job/141002827322) |
| 7 · Investigation | Normalize and attribute narrowly scoped observations. Missing, stale or conflicting evidence can lead to abstention. A simulated restart proposal carries no dispatch authority. | [Stage 7 contract](../tasks/stage7/incident-contract.md), [accepted campaign](../campaigns/stage7-progress.md) |
| 8 · Access and identity | P8.1 verifies a narrower resource scope. P8.2 isolates principals and scopes offline. P8.3 observes native TokenRequest/TokenReview on the original tree, then evaluates the repaired verifier offline. | [P8.1–P8.3 evidence](../campaigns/stage8-progress.md) |
| 9.A · P8.4 product runtime | FastAPI Operator, Agent, Gateway, and Reader form a read-only slice. Compose pins peer TLS and uses pair credentials. SQLite records authorization and validated execution separately. | [PR #63 and acceptance](../campaigns/stage8-progress.md), [Compose contract](../tasks/stage8/product-runtime.md) |
| 9.B · P8.5 Kubernetes runtime | Separate workloads use projected service-account tokens, native TokenReview, narrow RBAC and restricted metadata reconciliation. Kubernetes admission independently constrains Git intent. | [PR #64 and acceptance](../campaigns/stage8-progress.md), [native job](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46949796783/job/143707574038) |
| 9.C · P8.6 portfolio | Bind verification to the candidate tree and historical evidence to its original revision. The Owner accepted Phase 1 after protected source publication and mandatory PR CI. Licensing and distribution remain separate gates. | [Release readiness](../portfolio/release-readiness.md) |

## Walk through the demo

Start the [Compose quickstart](../../README.md#p84-compose-quickstart).
Select the stalled incident. Trace the typed request, pre-execution audit
commit, Reader acquisition and observation bindings. Point to the health
and log references. Try the forbidden read and check that no additional
protected execution appears. Compare execution status with policy in the
Passport. Explain the trust boundary using the
[architecture diagram](../architecture/product-mvp.md), then clean up.

## Concise technical answers

- **Where does authority come from?** Server-resolved caller identity and
  deterministic policy decide a typed request. Historical mutation paths
  add independent approval and an atomic reservation. Model output is input.
- **Why SQLite?** A small local transactional boundary records approval,
  reservation or audit. This records local state; uncertainty about remote
  effects and trusted recovery remains a separate problem.
- **Why verify token audience and subject separately?** Audience constrains
  intended use. Subject determines the caller. An authenticated Operator
  token for the Gateway audience lacks Agent authority.
- **Why RBAC and admission as well as Argo?** Git declares desired state.
  AppProject scopes reconciliation intent, RBAC scopes the destination
  identity, and independent admission denies forbidden spec changes.
- **Why run negative tests and evaluations?** Verify downstream calls and
  audit state as well as HTTP status. Evaluations test synthetic behavior.
  Native tests establish selected runtime boundaries.
- **Who owned the work?** The human Owner set architecture, governance and
  acceptance. AI assisted research, implementation, tests and repairs.
  Independent advisory review is revision-specific evidence.

Stage 6 facts were cross-checked against the accepted assessment and
[PR #55](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/55). The PR
was closed as superseded after main contained this replacement guide and
the accepted Stage 6 assessment. Current supervised practice supersedes
historical automation proposals.
