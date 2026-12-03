# P8.5 disposable Kubernetes and GitOps lab

Stage 9.B ports the Owner-accepted P8.4 read-only product to kind. P8.5 is
Owner accepted for its bounded disposable profile. PR #64, mandatory CI,
the verified merge tree, and the one authorized GitHub native run are
recorded in the [Stage 8 ledger](../../campaigns/stage8-progress.md).
P8.6 and Phase 1 are Owner accepted and closed. Learning & Demonstration
Mode is active. This contract documents the accepted profile and historical
run authority. Phase 2 remains deferred.

## Runtime and trust

Four Kubernetes Deployments run the P8.4 Operator, Stage 7 Agent,
Gateway and Reader under distinct ServiceAccounts in the Restricted
`p85-lab` namespace. Services are ClusterIP. The lab probe calls the
Operator over Pod loopback. The browser key remains an Operator-only
local credential. The mesh permits transport between workloads. There is
no network isolation claim.

| Connection | Projected audience | Expected subject suffix |
| --- | --- | --- |
| Operator to Agent | `aao-p85:operator-agent` | `p85-lab:operator` |
| Operator to Gateway audit | `aao-p85:operator-gateway` | `p85-lab:operator` |
| Agent to Gateway read | `aao-p85:agent-gateway` | `p85-lab:agent` |
| Gateway to Reader | `aao-p85:gateway-reader` | `p85-lab:gateway` |

The cluster administrator bootstraps dedicated per-service TLS keys and
trust pins. Internal clients verify server identity. Each receiving
service mounts an explicit API-audience projection and the namespace
Kubernetes CA bundle. Its only additional cluster permission is
`create tokenreviews`, needed even by Agent to authenticate Operator.
The review asserts literal authentication, exact audience, exact
namespace-qualified subject and the P8.3 error-field rule. Files are
reread on each use. Projection requests 600 seconds; the issued lifetime,
live rotation and expiry remain unverified. No credential appears in an
export. Agent has no protected Reader evidence or state mount, no
Gateway-to-Reader token and no permission to retrieve Reader Secrets.

The Gateway preserves pre-dispatch audit, scope and deterministic policy
from P8.4. Gateway and Reader state are separate memory-backed volumes.
The trusted administrator can read or replace lab state. Audit is
ephemeral and makes no tamper-resistance or recovery claim. No mutation
endpoint is present. Post-restore mutation and production remain NO-GO.

## GitOps boundary

The lab reuses Stage 6's pinned namespace installation, Git smart HTTP
server, scoped Argo destination, AppProject and independent Deployment
spec lock. The Git source contains only the synthetic Operator Deployment.
An automatically synced metadata annotation and drift correction demonstrate
reconciliation.
Workload creation, Secrets, Services and RBAC remain in trusted bootstrap.
The scoped application destination is restricted to the single lab
namespace, with Deployment updates restricted to Operator. The spec lock
denies attempts to change the live Pod template. Git server access is
read-only. No public endpoint or long-running cloud resource is created.

## Reproduction and gate

After approved disposable execution, run
`bash scripts/p85_kind.sh CHECKSUM_PINNED_TOOLS PRIVATE_EVIDENCE_DIRECTORY`
from the candidate checkout. The reviewed workflow carries the exact
upstream tool references. The harness checks live authorized health and
logs, wrong resource, absent/wrong-audience/wrong-subject credentials, direct Agent
bypass and Reader Secret denial, operation correlation, malformed evidence
abstention, Passport failure, Git reconciliation and admission rejection.
The wrong-subject probe reviews the same token sent to Gateway using the
existing Gateway TokenReview permission. It records the authenticated
Operator subject and requested audience, then correlates the generic HTTP
401 with the Gateway's internal subject-mismatch reason. The correlation
ID contains no credential. The Reader operation ledger is checked before
and after the denied probes. Acceptance checks also run under Python
optimization. It verifies removal of its own cluster, Git container, image tag and
private work directory. Shared caches remain outside the cleanup scope.

The GitHub integration workflow is dispatch-only, Owner-gated and bound to
an exact reviewed main SHA. It requires separate Owner run authorization
after workflow review. P8.4 browser interaction and Passport download
remain unverified at Phase 1 closure. Durable recovery and production security
remain outside Phase 1.
The historical approval-window fixture error is unresolved.
