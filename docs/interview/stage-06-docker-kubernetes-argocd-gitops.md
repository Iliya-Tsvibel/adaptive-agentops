# Stage 6 — Docker, Kubernetes, Argo CD & GitOps (Interview Lab)

**Owner ACCEPTED & CLOSED — disposable single-node nonproduction scope, 2026-11-28. Production NO-GO.**

This is a learning guide, not a new security contract, privileged-run authorization or claim of production readiness. For the comprehensive Russian beginner-to-interview tutorial, see the separately maintained user Project Source `stage-06-docker-kubernetes-argocd-gitops-interview.md`. This repository version is a concise, source-linked quick reference.

## PROBLEM

An AI Agent's proposed action must never become execution authority merely because the agent runs in Docker, Kubernetes or a GitOps-managed Deployment. Preserve authenticated principals, scoped delegation, distinct approval, one controller-mediated dispatch attempt, Target replay claims, historical UNKNOWN and audit-before-disclosure.

## WHY: two separate deployment proofs

1. **Stage 6.D Docker hybrid:** Only the Agent proposal client runs in Docker. Controller, Target, requester, approver, inspector and durable SQLite stores remain native. Docker's default PID namespace can hide the native Controller PID from the Agent; the accepted positive-PID and UID `SO_PEERCRED` check must not be weakened. A dedicated **private shared PID namespace** preserves the check without sharing host PID visibility. Rootful Docker daemon and host administrator are trusted.
2. **Stage 6 Kubernetes/Argo CD lab:** The owner required a working single-node kind lab, not a GitOps YAML demonstration. One Restricted Pod (Recreate Deployment) runs separate nonroot UID role containers and a wrong-peer fixture, with `shareProcessNamespace: true`, narrow mounts and no workload ServiceAccount token. Trusted operator uses scripted `kubectl exec` to exercise **real application protocol code**; containers otherwise hold with `sleep infinity`. This is a security integration lab, not autonomous production service lifecycle.

## HOW: one action path

```text
Untrusted Agent --propose/UDS--> Controller (kernel peer UID/PID + policy)
Requester --scoped grant-----> Controller
Approver  --exact approval----> Controller
Controller --atomic consume + reserve--> Target (claim/receipt/SQLite-only effect)
Inspector --read-only maintenance-----> Controller --authenticated receipt lookup--> Target
                                            |
                                   audit committed before reply
```

Proposal is not authority. A claimed or committed simulated effect can coexist with Controller's historical `UNKNOWN` when a reply was lost. Never automatically retry uncertain mutations. Inspection cannot approve, dispatch or mutate.

## Kubernetes controls: what was actually verified

- Distinct role UIDs and image-defined group membership, shared private PID visibility, `SO_PEERCRED` enforcement and wrong-UID/wrong-server denial.
- Agent cannot open protected role mounts, signal Controller or access its proc root. Application containers have zero capabilities, read-only roots, RuntimeDefault seccomp, no privilege escalation, no host PID or daemon socket, and no workload Kubernetes API token.
- Seven separately provisioned local PV/PVC backing paths retain socket directories and distinct Controller/Target/audit stores; Argo does **not** manage those stores.
- Same-node Pod replacement **with original backing files** preserved **two Target claims, one simulated SQLite effect, historical UNKNOWN and spent dispatch authority**. Missing Target database caused fail-closed startup without replacement DB or bound socket.
- Not established: arbitrary snapshot rollback, storage-generation fencing, node failover, remote identity, tenant isolation or external exactly-once effects.

## Argo CD and GitOps: not just CI

A pinned Argo CD 3.6.3 install reconciled actual Git commits from an isolated read-only smart HTTP source. After exact initial Deployment creation, its destination identity lost create permission. Ongoing RBAC allowed updates/patches of the **named Deployment**, but no delete, exec, Secrets, RBAC or persistent state writes. An independent Kubernetes ValidatingAdmissionPolicy froze Deployment `spec` on updates; Argo was allowed to reconcile a harmless **top-level annotation**.

1. Initial Git revision `f722db3ceada14cdd7b24192231f56c9ee302a61` synchronized.
2. Git change `ee2ef03ebbc508aa22a3395bea4ffab4a13f4467` updated safe annotation.
3. Live annotation drift was introduced and Argo restored the Git value, reaching Synced. Transient OutOfSync was **not** logged, but correction was directly observed.
4. Forbidden Git revision `1e9bf3c975a5548a19c16e43a8e4a3eaab2ce177` tried to enable `automountServiceAccountToken`. Kubernetes admission rejected the update; Argo reported **SyncFailed**, with unchanged Deployment spec and UID.
5. Safe follow-up `5f232cd83e5deab7c4a9eebb3b9929b2adb2a51a` synchronized and retained Pod and protected state.

**Trade-off:** Argo is deliberately not authorized to roll out arbitrary spec/image/identity changes in this lab. AppProject alone is not sufficient; Kubernetes RBAC and independent admission are enforcement boundaries.

## FAILURE MODES / SECURITY / EVIDENCE

| Scenario | Accepted observation | What was NOT proved |
| --- | --- | --- |
| Wrong UID can reach socket | Denied; no valid verdict | Remote/human MFA identity |
| Wrong-UID lookalike server | Zero proposal bytes | Cross-node UDS |
| Lost acknowledgement / committed claim | Historical UNKNOWN; no automatic retry | Exactly-once external effects |
| Restart Pod with original PV | Claims/effect/UNKNOWN persist, old authority spent | Arbitrary backup or node recovery |
| Missing Target database | Startup fails without recreating DB/socket | Structurally valid old DB rollback detection |
| Git metadata drift | Argo reconciles back to Git | Unrestricted application rollout |
| Git attempts forbidden spec change | Admission rejects and Argo SyncFailed | Privileged cluster-admin compromise |

**Exact evidence denominators:**
- Kubernetes + Argo lab: **11/11 distinct runtime markers**, [successful run #46152784207](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152784207/job/141002827322) on `33e8fee62c77100ddd6b59c6898844258268670c`.
- Historical separate Docker hybrid: **3/3 Docker**, **32/32 distinct Stage 4**, **7/7 Stage 6.E**, [run #46133235506](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46133235506/job/140942822779) on `af410f24e353b466657006fb5d14a92125ee7382`.
- Final closure ordinary PR CI: **1,898 pytest passed + one existing warning**, [CI #46156754155](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46156754155/job/141014988385).
- Kubernetes/Argo campaign: **6/8** privileged attempts used; **five failed**, with recorded repairs and incomplete root-cause evidence; both unused authorizations expired. **$0 additional spend**.
- Stage 6 closure: [PR #54](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/54) at `d861f2318b9536e303a84b35685c243970268e5b`, owner accepted; no runtime changes in the docs closure.

## Interview drill (explain aloud)

**WHY** shared PID namespace? The original local authentication checks peer UID *and positive PID*, not just socket path. Namespaces change what peers can observe. We preferred a narrow shared private PID space to weakening authentication.

**HOW** does authorization differ from identity? Kernel-derived UID/PID identify the local peer. Policy, server-held scoped grant, independent approver and atomic reservation decide whether that peer's specific proposal may proceed.

**FAILURE MODE** on stale database restore? A valid old SQLite DB may be missing a later replay claim. PVC or Pod identity cannot prove storage generation. Never silently restore mutation authority after uncertain rollback; a separately trusted generation/recovery contract is future work.

**SECURITY** of Argo? Initial create is narrowly provisioned then revoked; ongoing named Deployment update RBAC plus an independent immutable-spec admission policy ensure Git-controlled metadata cannot become unrestricted identity/mount/token authority.

**TRADE-OFF** of the demonstration? We validated actual kernel-bound application code and GitOps state transitions in disposable single-node Kubernetes, not production service lifecycle, disaster recovery, remote tenancy or a general rollout engine.

**MY ROLE** (when AI helped implement): owner defined stage outcomes, security envelope and formal acceptance; Codex chose implementation branches and performed reviews/tests/repairs/verified merges. Separate agent reviews are process evidence, **not human security certification**.

## One Prompt — One Stage (working methodology)

- **One owner GO per Stage** defines a measurable outcome, non-goals, trust boundaries, forbidden operations, CI/negative tests, disposable privileged-run ceiling, spending ceiling and final acceptance gate.
- **Bounded Codex autonomy inside the Stage:** independently choose reversible engineering `if/else` alternatives; build, test, obtain separately instantiated **read-only** architecture and exact-diff reviews, repair, rerun CI, verify trees and squash-merge reviewable PRs **without task-by-task owner approvals**.
- **Stop affected operation for hard blockers:** changed security contract, added production/paid resources, new credentials/permissions, invalid provenance, exhausted privileged budget or unresolved blocking review. Do not silently turn NO-GO into GO.
- **One final owner review:** Codex reports accepted outcomes and failures, tested revision, scope, provenance, reviewer limitations, risks and cost. Owner alone formally accepts Stage and authorizes the successor. Coding-campaign GO never replaces **runtime human approval** for dangerous mutations.
- Never reuse unused campaign runs from previous Stages; every privilege budget expires at closure.

This is a **learning description of the methodology**, not new authority to start Stage 7 or rerun closed privileged experiments.

## Source navigation

- [Stage 6 owner assessment](../stage6-k8s-gitops-assessment.md), [owner campaign](../campaigns/stage6-k8s-gitops-progress.md), [ADR-0005](../decisions/ADR-0005-stage6-argocd-lab.md).
- [Kubernetes Deployment](../../deploy/stage6/workload/deployment.json), [Kubernetes/Argo harness](../../scripts/stage6_k8s_lab.py), [role probe](../../scripts/stage6_k8s_probe.py), [Git read-only transport](../../scripts/stage6_git_http.py), [workflow](../../.github/workflows/stage6-k8s-gitops.yml).
- [Accepted Stage 6 closure PR #54](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/54).

**Study goal:** explain one request, one security denial, one failure, one GitOps reconciliation, and one evidence limitation without exaggeration. Production remains **NO-GO**.
