# Stage 6 Kubernetes and Argo CD assessment

**OWNER ACCEPTED AND CLOSED — DISPOSABLE, SINGLE-NODE, NONPRODUCTION LAB.
Production NO-GO.** See the [formal owner decision](campaigns/stage6-k8s-gitops-progress.md).

This campaign follows the earlier [narrowed Stage 6 assessment](stage6-technical-assessment.md).
It retains the [tested Docker hybrid](stage6d-technical-assessment.md) and
adds a separately evaluated Kubernetes and Argo CD profile. The Stage 4,
Stage 5 and Stage 6.E owner decisions remain unchanged.

## Topology and trust boundaries

```mermaid
flowchart LR
    Git["Disposable Git repository"] -->|"read-only smart HTTP upload-pack"| Argo["Argo CD<br/>dedicated namespace and destination identity"]
    Argo -->|"Deployment reconcile"| API["Kind API<br/>Restricted Pod admission and frozen Deployment spec"]
    API --> Pod
    subgraph Pod["One application Pod · shared private PID namespace"]
        Agent -->|"proposal socket"| Controller
        Requester -->|"scoped grants"| Controller
        Approver -->|"exact approval"| Controller
        Controller -->|"authenticated dispatch / receipt lookup"| Target
        Inspector -->|"read-only maintenance socket"| Controller
    end
    Controller --> CS["Controller SQLite and separate audit"]
    Target --> TS["Target SQLite replay and simulated effect"]
```

The real approved protocol code runs under distinct nonroot UIDs in role
containers. A trusted test operator launches scripted role commands with
`kubectl exec` inside those containers. A seventh container exists only
to test a wrong UID with proposal socket reachability. Roles have narrow
mounts, no token, no host PID, no hostPath and no daemon socket.
Supplementary group memberships come from the reviewed image and are
asserted inside each process. Pod visibility is shared. Unix credentials
and permissions, rather than PID visibility alone, protect peer access.

Static local PVs retain the protected Controller, Target and audit state
on the same disposable node. The lab administrator creates the backing
paths and provisions fresh databases once. Absence or unverifiable state
must fail closed. The supported replacement keeps the original node and
backing paths. It does not support backup restoration, generation rollback,
node failover or automatic resumption after uncertain continuity.

Argo is isolated in its own namespace. It creates the Deployment only
from the exact bootstrap Git commit. Creation authority is then revoked.
The ongoing destination role can patch or update only that Deployment.
Admission freezes its spec. The safe desired field is a top-level
annotation. The Git service is read-only and isolated to the lab bridge.
The reconciler has no delete, prune, workload exec, secret, RBAC or
state-volume write authority. The Git publisher and disposable cluster
administrator remain trusted. The transport supplies no publisher
attestation or production network trust.

## Source and review correspondence

| PR | Reviewed head | Shared reviewed, CI-tested and merged tree | Squash merge | Required ordinary CI |
| --- | --- | --- | --- | --- |
| [#47](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/47) | `1a4ec0fc9c63640fc2e9927ebdab4a6f6ab7328a` | `ec3a606cd94f08e565f90a6d12e05acb5885187c` | `2e024b71d4b419a82fe398c999df8f3b0ae76987` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46149078923/job/140991448092) |
| [#48](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/48) | `27ac320bd67f20b1bfdb8bf77bcf0bf689cd731d` | `923747f9307d6d5fcfdebfba59aff1ecbcae9be7` | `1c31ded15f565d971ab317312875538101bd7da8` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46149880289/job/140994007809) |
| [#49](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/49) | `ad9560980fa53ce1e0bcd2295768332c0e7eeda7` | `2182ff4d20d27f234c3525c6bf1e8e08d6f44ed7` | `063ac527d6fa6efcf58e0a8b302e6f6a7f62efc7` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46150619887/job/140996248353) |
| [#50](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/50) | `841d45f0a5fe07ba94e5c1667c561b055a62d5da` | `edbe0a4ae992fb57e59d08f92200a091a736b53b` | `4f4e088878178fd3f9fcd9082a7b552914313b7b` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46151460514/job/140998804863) |
| [#51](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/51) | `1fd3580cd834947b59f1243bf5a1eddedada521b` | `1ef3cd22f5998e634967342153a2c162c0907114` | `970900e714cbdcbbb3414ea99f9b573f7507ad77` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46151965037/job/141000339300) |
| [#52](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/52) | `af6663eca33d757156884273406fe8f4f1cd35c8` | `da5382fd2af5d7bb71ff19c2c476d7778f3e57c1` | `33e8fee62c77100ddd6b59c6898844258268670c` | [1,898 passed](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152648449/job/141002397929) |

The baseline was `edb1dbc79d8cc7816fbaf5ade02854fdd15849d5`. Separate
read-only architecture reviewers cleared the co-located kind and scoped
Argo designs. Exact-diff review required actual post-replacement replay
attempts, missing-state startup denial, and a check of the real `pods/exec`
subresource. Revision 2 cleared those points. Transport repair review
required an exact-path Git ownership exception for the read-only bind.
All implementation PRs preserve the accepted application runtime.

The first package passed 1,898 ordinary local tests. Transport repair
passed the 22 local governance tests and verified initial SHA fetch,
updated branch discovery, and denied remote Git pushes in a local
unprivileged loopback check. Smart HTTP repair passed local protocol v0
and v2 exact fetch, changed branch discovery and explicit HTTP 403 on
a write attempt. Independent review cleared its fixed upload-pack
route and read-only bind. The denial evidence repair passed 22 focused
local tests. Independent review verified that its server-side dry run
cannot substitute for exact Git-bound Argo denial, and that the workload
spec and UID must remain unchanged. The final fixture revision proposes
token automount because it is schema-valid and violates the deployment's
credential boundary, while built-in validation intercepted the earlier
privilege setting. The spec lock and live permissions did not change.

## Disposable runtime evidence

| Run | Exact main | Result |
| --- | --- | --- |
| [1 · 46149200173](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46149200173/job/140991808868) | `2e024b71d4b419a82fe398c999df8f3b0ae76987` | Cluster, initial Argo Git sync and six combined Kubernetes/Argo markers passed. Argo then failed to list live branch refs over static HTTP with unexpected EOF. Later GitOps and missing-state checks did not run. PR #48 changed the Git source to upload-pack. |
| [2 · 46150005065](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46150005065/job/140994367496) | `1c31ded15f565d971ab317312875538101bd7da8` | Cluster healthy. Argo’s initial Git daemon fetch failed with a generic remote-repository error. No application markers emitted. The precise daemon failure was not established. |
| [3 · 46150750035](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46150750035/job/140996659634) | `063ac527d6fa6efcf58e0a8b302e6f6a7f62efc7` | Smart HTTP preflight, initial Argo sync, Kubernetes probes, real Git-driven change and drift correction passed. Eight markers. Timed out awaiting Git-bound evidence of admission denial. No later checks ran. |
| [4 · 46151577524](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46151577524/job/140999160966) | `4f4e088878178fd3f9fcd9082a7b552914313b7b` | Eight markers passed again. Kubernetes rejected the privilege edit in built-in validation because privilege escalation was disabled. The intended independent spec-lock assertion failed its preflight; no prohibited Git commit was published. |
| [5 · 46152094418](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152094418/job/141000734930) | `970900e714cbdcbbb3414ea99f9b573f7507ad77` | Cluster and Git smart HTTP preflight passed. Argo Application status remained empty through the initial sync deadline. No acceptance markers. The controller inactivity cause was not established. |
| [6 · 46152784207](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152784207/job/141002827322) | `33e8fee62c77100ddd6b59c6898844258268670c` | Passed all 11 distinct markers, including actual Argo admission denial, state continuity and missing-state startup denial. |

The runner and cost policy uses standard native Linux GitHub-hosted
runners on the public repository. The workflow pins kind v0.33.0, its
Kubernetes v1.37.0 node digest, kubectl v1.37.0 and the Argo CD v3.6.3
namespace installer at its exact commit and checksum. The Docker image
build uses the reviewed repository tree, pinned Python image and
hash-pinned wheels. Teardown removes the Git container and kind cluster.

### Accepted scope

The owner accepted the documented Docker, Kubernetes, Argo CD and GitOps
lab at implementation `33e8fee62c77100ddd6b59c6898844258268670c` and
assessed main `39279e67e0d43733debfced545e9927fe2a8d2c5`.
The tested Docker hybrid remains bound to its original revision
`af410f24e353b466657006fb5d14a92125ee7382` with 3/3 Docker, 32/32
distinct Stage 4 and 7/7 Stage 6.E markers. Application runtime,
ordinary tests, frozen evaluations, and relevant native/Docker
harnesses remain unchanged from that revision.

Run 6 started on standard Ubuntu 24.04.5 with Docker 28.0.4.
The recorded actor and triggering actor were both Iliya-Tsvibel,
fresh attempt 1. Kind and kubectl reported Kubernetes 1.37.0. All
six Kubernetes and five Argo or combined markers appeared exactly once.

- Kubernetes ran the protected role containers. The probe observed
  expected kernel credentials, shared private PID membership, denied
  signal and proc root access, zero capabilities, default seccomp,
  no new privileges and no workload token. A wrong Agent UID received no
  verdict. A wrong server with matching socket metadata received zero
  request bytes. The Agent lacked the other role and store mounts.
- A distinct requester issued a grant and a distinct approver approved
  the exact proposal. The first dispatch generated one real simulated
  SQLite effect. A fixture stopped the Target after its second claim
  committed, leaving two claims, one effect and historical UNKNOWN.
  Repeated dispatches and spent actions after Pod replacement remained
  denied. The replacement retained the original native-protocol records.
- The replacement inspector read the unresolved history. A real
  inspection audit row persisted, execution history stayed unchanged,
  and an inspector mutation frame was denied. The fixture then removed
  the Target database. Startup refused without provisioning or binding.
- Argo synchronized initial Git commit
  `f722db3ceada14cdd7b24192231f56c9ee302a61`. Commit
  `ee2ef03ebbc508aa22a3395bea4ffab4a13f4467` changed the live safe note.
  The runner wrote a different live note and Argo restored the Git value
  and reached Synced again. The transient OutOfSync phase was not logged.
- A server-side preflight denied the schema-valid token automount edit.
  In the separate real Git attempt, Argo reported SyncFailed for
  `1e9bf3c975a5548a19c16e43a8e4a3eaab2ce177` with the Kubernetes
  ValidatingAdmissionPolicy denial. The live Deployment spec and UID
  were unchanged. Safe commit `5f232cd83e5deab7c4a9eebb3b9929b2adb2a51a`
  synchronized. The Pod UID, Controller records, Target state and
  inspection audit count survived reconciliation.

The fresh campaign used **6/8 runs** and **$0 additional spend**. All
six attempts count, including five failures. The two unused runs confer
no future execution authority. Standard GitHub-hosted runners on the
public repository are free. [Runner cost policy](https://docs.github.com/en/actions/concepts/billing-and-usage)

## Remaining limitations

This is a fixture-driven, disposable, single-node deployment. Production
would require separately reviewed service lifecycle, workload identity,
operator authentication, backup and generation fencing, node failure and
recovery evidence, image publisher attestation, and strong Git source
authentication. The lab uses a trusted local Git publisher and an isolated
read-only HTTP service. It demonstrates no arbitrary snapshot restoration,
distributed recovery, external exactly-once effects, tenant isolation, or
production Kubernetes administrator resistance.

## Proposed MasterBrief delta

Record Stage 6 as owner accepted and closed for the documented Docker,
Kubernetes, Argo CD and GitOps disposable, single-node, nonproduction lab.
Cite run 6 and its 11/11 distinct checks at
`33e8fee62c77100ddd6b59c6898844258268670c` and assessed main
`39279e67e0d43733debfced545e9927fe2a8d2c5`. Preserve historical Docker
and native Linux evidence. Record 6/8 runs used, both unused authorizations
expired, and Production NO-GO.
