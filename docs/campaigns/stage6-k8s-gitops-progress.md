# Stage 6 Kubernetes and Argo CD campaign

**OWNER ACCEPTED AND CLOSED — DISPOSABLE, SINGLE-NODE, NONPRODUCTION LAB.
Production NO-GO.**

The owner communicated the formal decision directly outside GitHub. It covers
the documented Stage 6 Docker, Kubernetes, Argo CD and GitOps lab. The accepted
Kubernetes and Argo CD implementation is
`33e8fee62c77100ddd6b59c6898844258268670c`. The final assessed main was
`39279e67e0d43733debfced545e9927fe2a8d2c5`.

The decision cites 11/11 distinct Kubernetes and Argo CD runtime checks,
preserved historical Docker and native Linux evidence, actual Git sync and
Git-driven change, live drift correction, admission denial, and retained
replay claims, historical UNKNOWN and audited inspection across supported Pod
replacement. Required CI, independent agent reviews, and verified PR and
squash-merge tree correspondence support the decision.

Production readiness, fully autonomous service lifecycle, multi-node
recovery, arbitrary snapshot rollback safety, remote identity, multi-tenancy,
tamper-resistant audit, and external exactly-once execution remain outside
the accepted scope.

## Campaign history

The owner reopened the narrowed Stage 6 disposition and required Docker,
Kubernetes, Argo CD and live GitOps. Verified starting GitHub main was
`edb1dbc79d8cc7816fbaf5ade02854fdd15849d5`. This campaign had eight
fresh disposable acceptance runs. No earlier allowance transferred.

| Work package | Evidence |
| --- | --- |
| Architecture | [Lab contract](../tasks/stage6/k8s-gitops-acceptance.md). Separate read-only reviewers evaluated Kubernetes confinement, persistent state, and Argo reconciliation authority. |
| Implementation | [PR #47](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/47) merged after exact-diff repair and passing required CI. |
| Git transport repair | [PR #48](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/48) replaced static HTTP with read-only upload-pack. A path-scoped ownership repair cleared independent re-review. |
| Smart Git transport | [PR #49](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/49) added the Git smart HTTP backend, verified read-only access before Argo starts, and restarted Argo components to apply configured refresh settings. |
| Denial evidence repair | [PR #50](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/50) added scoped server dry-run preflight and exact revision corroboration, keeping the admission policy unchanged. |
| Schema-valid negative test | [PR #51](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/51) replaces the input intercepted by built-in validation with the forbidden token automount edit. |
| Argo startup observation | [PR #52](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/52) added one normal initial refresh and bounded startup diagnostics without changing later Git-driven checks. |

## Privileged run accounting

| Number | Exact revision and job | Result | Remaining after dispatch |
| --- | --- | --- | --- |
| 1 | `2e024b71d4b419a82fe398c999df8f3b0ae76987` · [46149200173](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46149200173/job/140991808868) | Native hosted Ubuntu 24.04.5, Docker 28.0.4, kind 0.33.0, Kubernetes 1.37.0, Argo CD 3.6.3. Cluster and initial sync succeeded. Six markers passed. Failed on Argo static HTTP branch discovery. | 7 |
| 2 | `1c31ded15f565d971ab317312875538101bd7da8` · [46150005065](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46150005065/job/140994367496) | Cluster healthy. Initial Argo Git daemon fetch failed, with no application markers. | 6 |
| 3 | `063ac527d6fa6efcf58e0a8b302e6f6a7f62efc7` · [46150750035](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46150750035/job/140996659634) | Eight markers through actual Git change and drift correction. Timed out awaiting admission denial evidence. | 5 |
| 4 | `4f4e088878178fd3f9fcd9082a7b552914313b7b` · [46151577524](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46151577524/job/140999160966) | Eight markers passed. Built-in validation rejected invalid security context before the intended policy preflight, so the bad Git revision was withheld. | 4 |
| 5 | `970900e714cbdcbbb3414ea99f9b573f7507ad77` · [46152094418](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152094418/job/141000734930) | Setup and Git preflight passed. Initial Argo status stayed empty, so no application markers ran. | 3 |
| 6 | `33e8fee62c77100ddd6b59c6898844258268670c` · [46152784207](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46152784207/job/141002827322) | Passed 11/11 distinct markers. Exact Git-driven Kubernetes/Argo proof, admission denial, retained state, and absent-state startup denial. | 2 |

Campaign closed at **6/8**. Both unused authorizations expired.
Additional spending was **$0**.

The [technical assessment](../stage6-k8s-gitops-assessment.md) binds claims
to observed runtime and exact CI revisions.
