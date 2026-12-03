# Adaptive AgentOps customer objections

The evidence applies to the bounded local profiles and revisions linked
below. Production remains **NO-GO**. TESTED means the named evidence exists;
ACCEPTED means the owner accepted that specific historical scope. For Stage
6.E, this is the [accepted native Linux, local, nonproduction scope](../campaigns/stage6e-progress.md).

| Question | Decision, answer and current limit | Status and evidence |
| --- | --- | --- |
| Can an agent bypass the Controller? | Dedicated UIDs, protected sockets and mutual kernel authentication reserve the Target path for Controller. This applies to the supported local links under trusted host enforcement. | ACCEPTED · [Stage 4 D01–D03](../stage4-acceptance.md) |
| Can the agent approve its own action? | The frozen operator map requires a distinct approver principal and exact action binding. A compromised approver UID remains within the host trust assumption. | ACCEPTED · [Stage 4 D05–D06](../stage4-acceptance.md) |
| How is the inspector authenticated? | A distinct configured UID and mutually verified kernel credentials guard the dedicated maintenance socket. The UID represents an OS principal. | ACCEPTED for Stage 6.E local scope · [Inspection tests](../../tests/test_stage6e_inspection.py) |
| Why can the inspector read but not execute? | The maintenance launch exposes only one exact dispatch query. Its request path has no grant, approval, reservation or mutation methods. | ACCEPTED for Stage 6.E local scope · [Inspection contract](../tasks/stage6e/inspection-contract.md) |
| Who can open the databases? | Controller owns its history and inspection audit. Target owns its replay store. The trusted host administrator controls provisioning. | ACCEPTED for Stage 4 stores · [Stage 4 D07–D08](../stage4-acceptance.md) |
| What does UNKNOWN do? | The original outcome is retained. A new receipt observation may refine the diagnosis while execution authority remains spent. | ACCEPTED for Stage 6.E local scope · [Inspection tests](../../tests/test_stage6e_inspection.py) |
| How is missing evidence distinguished from no effect? | Lookup UNKNOWN covers absent and claim-only evidence. Only a separately bound durable Controller no-send record establishes that outcome. | ACCEPTED for Stage 6.E local scope · [Inspection contract](../tasks/stage6e/inspection-contract.md) |
| What if Target commits and loses the acknowledgement? | A read-only lookup can recover a matching retained simulated SQLite receipt. Historical UNKNOWN remains visible. | ACCEPTED for Stage 6.E local scope · [Native acceptance](../stage6e-acceptance.md#native-linux-acceptance) |
| Can reconciliation execute again? | Projection handles typed observations; the maintenance endpoint sends only the existing Target receipt lookup and writes disclosure audit. | ACCEPTED for Stage 6.E local scope · [Inspection tests](../../tests/test_stage6e_inspection.py) |
| What if a store or the audit fails? | Missing evidence preserves uncertainty; corrupt or conflicting evidence suppresses positive attribution. Unconfirmed audit suppresses protected disclosure. Automatic recovery is deferred. | TESTED with modeled faults · [Inspection tests](../../tests/test_stage6e_inspection.py) |
| Can one customer read another customer's data? | No multi-tenant boundary is defined. One trusted local launch configures one inspector and one dispatch scope. Enterprise isolation requires a new tenancy model. | DEFERRED · [ADR-0002](../decisions/ADR-0002-stage6-evidence-bridge.md) |
| What if an authorized UID is compromised? | Processes sharing a UID share its OS authority. The inspector still has only its configured method and dispatch; compromised Controller, Target or administrator is outside this model. | ACCEPTED trust model · [ADR-0001](../decisions/ADR-0001-stage4-identity-boundaries.md) |
| Is the audit tamper-proof? | A separate protected SQLite commit gates disclosure. Trusted service and administrator access limit the integrity claim. | ACCEPTED for local audit-before-disclosure · [Inspection contract](../tasks/stage6e/inspection-contract.md) |
| How is evidence provenance established? | Controller reads one validated historic binding and performs a mutually authenticated exact-key Target lookup. Source observations are independent and carry no common snapshot claim. | ACCEPTED for Stage 6.E local scope · [Inspection tests](../../tests/test_stage6e_inspection.py) |
| How do you bind Docker identity to the Agent? | The tested launch checked numeric UID/GID, user namespace maps and shared private PID membership. A reachable wrong UID was denied and a wrong server received zero proposal bytes. The host and daemon provision these identities. | ACCEPTED within the Stage 6 lab scope · [Stage 6.D assessment](../stage6d-technical-assessment.md) |
| Does shared PID visibility expose the host? | The Docker Agent shares the fixture's private PID namespace. It sees process metadata there. The test confirmed denial of access to the visible native Controller's process root. The Agent receives no host PID view or Docker daemon socket. | ACCEPTED within the Stage 6 lab scope · [Stage 6 assessment](../stage6-technical-assessment.md) |
| What does Kubernetes change? | One Restricted Pod shares a private PID namespace and assigns distinct UIDs and role mounts. The Agent cannot signal the Controller or open its process root. Cluster and node administrators remain trusted. | ACCEPTED within the Stage 6 lab scope · [Stage 6 runtime evidence](../stage6-k8s-gitops-assessment.md) |
| Can a recreated Pod replay a spent dispatch? | Replacing the Pod on the original node kept the native-protocol claims and UNKNOWN. The prior approved dispatches remained denied. The stores have no independent rollback-generation anchor. | ACCEPTED within the Stage 6 lab scope · [Stage 6 assessment](../stage6-k8s-gitops-assessment.md) |
| Who can change authority through Argo CD? | Argo reconciled a safe Git annotation and corrected drift. A schema-valid Git edit to enable token automount failed at the independent deployment spec lock. The reconciler has no delete, exec or state-volume writes. | ACCEPTED within the Stage 6 lab scope · [Stage 6 assessment](../stage6-k8s-gitops-assessment.md) |
| What did Agent replacement prove? | A replacement Agent used a fresh grant. Old dispatch authority remained spent and the native Target receipt still recorded one simulated effect. | ACCEPTED within the Stage 6 lab scope · [Stage 6.D assessment](../stage6d-technical-assessment.md) |
| What if a container or Pod loses state? | Historical retention and replay guarantees rely on protected durable storage. Ephemeral replacement and restore semantics require a separate plan and evidence. | DEFERRED · [ADR-0002](../decisions/ADR-0002-stage6-evidence-bridge.md) |
| What is the operational cost? | Maintenance holds the execution lease, requires a separate UID and audit directory, and performs bounded queries and up to one Target lookup. Production throughput and cost have no accepted measurements. | TESTED local mechanics · [Inspection contract](../tasks/stage6e/inspection-contract.md) |
| Why trust code written with AI agents? | Trust derives from scoped authority, exact-diff independent review, tests, traceable revisions and owner acceptance. Separate agent evidence does not provide human security certification. | TESTED process · [Developer loop](../developer-loop.md) |
| Which results are native? | Stage 4 has distinct-UID native evidence. Stage 5 is synthetic offline. Stage 6.E has 7 native markers on its exact acceptance runtime revision and separate ordinary tests. | ACCEPTED historical scopes · [Stage 4](../stage4-acceptance.md) · [Stage 5](../stage5-acceptance.md) · [Stage 6.E ledger](../campaigns/stage6e-progress.md) |
| What blocks production? | Remote identity, multi-tenancy, production deployment isolation, recovery, tamper-resistant auditing and real external effect semantics remain outside the accepted local scope. | DEFERRED · [ADR-0002](../decisions/ADR-0002-stage6-evidence-bridge.md) |

## P8.4 Compose Builder observations

| Question | Builder-observed evidence | Limit |
| --- | --- | --- |
| Can the Agent reach protected evidence directly? | The Agent reached Reader over TLS using its own Gateway credential and received HTTP 401. Its container had no fixture, SQLite state or Reader credential mount. | The trusted host and Docker daemon enforce the mounts. The mesh permits direct transport. |
| Do rejected requests reach Reader? | The live smoke run correlated successful Gateway results with Reader operation IDs. Scope, credential and forged-identity denials produced zero additional protected reads. An injected pre-execution audit failure also left the count unchanged. | Synthetic scope and one isolated run. |
| What happens when evidence is unavailable? | Stopping the Reader produced explicit investigation abstention and a failed Gateway result. | The read-only demo makes no durable recovery claim. |
| Can an operator inspect actual decisions? | The local Operator API returned recent redacted Gateway rows and a Passport derived from those rows. | Audit is ephemeral, host-admin accessible and limited to 100 rows per export. |

These Builder observations retain their original evidence scope under the
[P8.4 runtime contract](../tasks/stage8/product-runtime.md). The final P8.4
review, verified squash and Owner acceptance are in the
[campaign ledger](../campaigns/stage8-progress.md).

## Accepted integrated profiles

| Question | Observed result and limit |
| --- | --- |
| Does HTTP success prove acquisition? | The P8.4 Reader returned HTTP 200 with an empty object. Gateway recorded policy ALLOW and execution FAILED. Agent abstained. |
| Can a reachable Agent bypass Reader scope? | The P8.5 native run tested direct bypass denial and a valid wrong-subject token without extra protected reads. This demonstrates authorization; enforced network isolation is unverified. |
| Can Git grant workload authority? | P8.5 Argo reconciled scoped metadata, while RBAC and independent admission rejected a Pod-template change by the scoped identity. |
| What can a technical evaluator reproduce? | The local Compose checkout demonstrates synthetic reads, denial, audit and Passport. The separate kind lab demonstrates native identity and GitOps. Durable recovery and production operation remain outside scope. |

[Profile architecture](../architecture/product-mvp.md) ·
[Accepted evidence](../campaigns/stage8-progress.md)
