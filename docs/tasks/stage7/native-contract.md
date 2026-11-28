# Stage 7.N native staging contract

Baseline `c1fcc0bf38699a1d6cc3db1ce4097e09892303b7`, tree
`c4f96fa176624bd92a67e0d55adf6ce876821a44`. PR #55 was open and is outside
this package. Stage 7 remains CONDITIONAL. Production remains NO-GO.

File scope is AGENTS.md, docs/developer-loop.md, this contract, the Stage 7
ledger, incident_investigation.py, the native staging and driver scripts,
the Stage 6.E acceptance harness entry point, two new Stage 7 native
scripts, the Stage 7.N native workflow, and focused regression tests.

| Boundary | Required native observation |
| --- | --- |
| Investigation | Healthy produces NO_ACTION. Conflicting, missing and stale evidence abstain. Stalled emits the typed proposal with two attributed sources. |
| Admission and approval | Stage 7 report runs under Agent UID. Missing grant, wrong Agent UID, wrong resource, preapproval dispatch and requester approval are denied. The separate Approver can approve the exact action. |
| Effect and inspection | In a fresh isolated fixture, commit one simulated effect with modeled ACK loss and retain UNKNOWN. Deny a repeat dispatch. The separate inspector correlates Target receipt and commits disclosure audit; wrong peers, unavailable evidence and uncertain audit follow the existing negative checks. |
| Continuity | No restored store input or recovery launch. Empty, temporary stores are provisioned once. Missing, restored, or unverifiable continuity cannot authorize resumed mutation. No independent rollback anchor is claimed. |

Ordinary tests verify imports, exact source scope and the integration
fixture. The workflow is manual, owner-only, exact-main-revision and
first-attempt-only. **This contract authorizes no privileged run.** A fresh
OWNER GO must identify the reviewed merged revision and workflow path.
