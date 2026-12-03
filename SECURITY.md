# Security rules

**Production remains NO-GO.** The accepted Stage 4 scope is local and
nonproduction. Native Linux is the security-acceptance environment. WSL2,
same-UID tests, and mocked CI supply development evidence.
[Stage 4 architecture](docs/architecture/stage4-local.md)

## Deployment profiles

| Profile | Scope |
| --- | --- |
| Legacy Stage 2/3 | Typed proposals, policy and SQLite approval for simulated loopback effects |
| Native Stage 4 | Dedicated OS principals and protected local approval/dispatch under the accepted ADR |
| Stage 6 | Historical disposable Docker/Kubernetes/Argo lab and separate native inspection |
| Stage 7 | Source-attributed synthetic incident investigation with bounded native and offline evidence |
| P8.3 | Builder-observed TokenRequest and TokenReview on the original candidate; repaired verifier evaluated offline |
| P8.4 | Owner-accepted single-host Compose boundary for read-only synthetic evidence |
| P8.5 | Owner-accepted disposable kind boundary with projected tokens, native TokenReview and scoped Argo |

The P8.4 contract at `docs/tasks/stage8/product-runtime.md` defines the new
profile. It treats the Agent as potentially compromised and trusts the
operator host, Docker daemon, Operator, Gateway, and Reader. Root, Docker
administrators, compromised trusted services, and a hostile local browser
are outside its threat model. Pinned TLS and pair-specific service credentials
protect internal routes, including when the Agent can reach Reader on the
mesh. Host and Origin checks complement a separate browser session key.
Only Gateway holds both read authority and the pre-execution audit boundary.
The profile offers no mutation endpoint. Historical security evidence applies
to its original environment.

The P8.5 contract at `docs/tasks/stage8/kubernetes-product-lab.md` scopes
Kubernetes trust to the disposable cluster and its administrators. Receiving
services verify the API server CA and use projected credentials authorized
only to create TokenReviews. Fixed route audiences and namespace-qualified
subjects constrain caller identity. The cluster mesh permits direct
connections. Evidence of authenticated denials does not establish network
isolation or authorize production.

## Threat assumptions

Treat an unprivileged agent as potentially compromised. Model output, proposal
fields, reported identity or role, external content, and unauthenticated
endpoints are untrusted. Protect the Control Plane, its state and deployment
inputs, and the target boundary. Trust in the host kernel, administrator,
and reviewed Control Plane defines the local threat model. Processes sharing
an authorized UID share that principal. The local design supplies no claim
of human MFA, workload attestation, tamper-proof audit, or production
availability.

## Least privilege and isolation

Use only the identities, groups, permissions, network routes, and storage
needed for the approved task. Keep approval and dispatch authority in the
Control Plane and maintain the distinct identities and authenticated IPC
boundaries defined by ADR-0001. Keep development credentials outside
worktrees, test fixtures, prompts, artifacts, and logs. CI and child
processes receive only their required permissions and inputs. Treat a
repository rules file and a read-only doctor result as guidance and
evidence, independent of OS or sandbox enforcement.

## Fail closed

Deny unknown, missing, mismatched, expired, or malformed authority and
unverifiable peer identity. Unavailable required policy, clock, audit, or
state and ambiguous approval or reservation commits cannot grant authority.
Preserve immutable action scope and fingerprints and consume approval
atomically with reservation. Permit at most one controller-mediated
mutation attempt per action. An uncertain outcome cannot restore retry
rights. Proposal admission, verdict delivery, and execution are separate
events. [Stage 2 boundaries](docs/stage2-security.md) · [Stage 4.2 contract](docs/tasks/stage4/4.2-scoped-delegation-contract.md)

## Phase 1 release limits

The Compose and Kubernetes contracts scope their own synthetic evidence.
Network isolation with an enforcing CNI, issued token lifetime, live expiry
and rotation, durable audit recovery, trusted restoration, reviewer write
isolation, and credential-free Builder isolation remain unverified.
The Owner accepted the bounded nonproduction Phase 1 scope and closed it on
2026-12-03. Learning & Demonstration Mode uses the `docs/campaigns/stage8-progress.md`.
Source publication preserves the runtime profiles and trust roots. Packages,
OCI distribution, tags and GitHub Releases require separate Owner authorization.

## Guardrails and escalation

Prohibited for this local program are production access or deployment,
real infrastructure mutations, exposing or committing credentials or
private signing keys, automated installation or bootstrap with elevated
privileges, credential or GitHub permission expansion, and additional paid
spend. Stage 4 excludes GCP/GKE, Kubernetes, and GitOps. New dependencies
or installations require explicit scope approval. Privileged native security
acceptance requires a separately authorized disposable run. Changes to
security rules require independent review before commit or push.

| Severity | Gate |
| --- | --- |
| Critical or High | Block publication and merge. Record affected trust boundaries, evidence, and required remediation. |
| Medium or Low | Record the impact and evidence. Block if the finding violates the approved contract, trust boundary, or an acceptance gate. Otherwise disclose it for the owner's decision. |

Stop for a security blocker outside the allowlist, unsafe setup, unknown
authority, conflicting sources, suspect evidence, or exhausted repairs.
Report suspected credential exposure privately to the owner with redacted
evidence. Preserve evidence and avoid investigation steps requiring broader
privileges. [Developer loop](docs/developer-loop.md)
