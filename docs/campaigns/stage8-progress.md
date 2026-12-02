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

**P8.4 / Stage 9.A candidate.** Implementation and local verification are
authorized. Advisory review and Owner acceptance remain pending. See the
[product runtime contract](../tasks/stage8/product-runtime.md).
P8.5 and P8.6 need separate authorization. D1 remains CONDITIONAL and paused.
ADR-0006 remains PROPOSED. Production and post-restore mutation remain NO-GO.
