# P8.4 integrated product runtime

Stage 9.A / P8.4 is Owner accepted for the bounded local Compose profile.
Stage 9.B / P8.5 is the separately accepted Kubernetes lab. Stage 9.C /
P8.6 and Phase 1 are Owner accepted and closed. Learning & Demonstration
Mode is active. This contract preserves the original P8.4 scope and
evidence. The closure record is in the
[Stage 8 ledger](../../campaigns/stage8-progress.md).

The original P8.4 Builder baseline was commit
`6e7f65b7b0acaf7fc9899592971239090d9f091f`, tree
`766aa654aedb9c749b1f236ce8e9871ec960ec13`. P8.4 added a read-only
Compose flow from browser to Operator, Stage 7 Agent, Gateway and Reader.
The Stage 7 pipeline generates a source-attributed synthetic investigation
from the actual Reader responses. Simulated restart proposals are untrusted
display data. Gateway uses the existing typed health policy and the Stage 7
strict log-read request shape. Both require the server-owned Agent identity,
the exact resource and a predefined incident. An ALLOW and its committed
audit record precede the Reader request. Before recording a successful
execution, Gateway validates the observation's typed fields, source, scope,
fixture, incident, timestamps, value and content reference. Agent validates
the same bindings before Stage 7 consumes evidence. Invalid observations
yield an ALLOW policy event and FAILED execution, then explicit abstention.
The request is attempted once.

## Identity and authority

| Caller | Receiver | Credential and authority |
| --- | --- | --- |
| Local operator | Operator | Per-launch browser session key and loopback Host/Origin checks. Start preset investigations, try the denied read and view/export audit. |
| Operator | Agent | Pinned Agent TLS certificate and Operator→Agent secret. Start preset investigations or the fixed denied probe. |
| Operator | Gateway | Pinned Gateway TLS certificate and separate Operator→Gateway secret. Read recent redacted audit only. |
| Agent | Gateway | Pinned Gateway TLS certificate and Agent→Gateway secret. Gateway resolves the fixed Agent principal and applies read policy. |
| Gateway | Reader | Pinned Reader TLS certificate and Gateway→Reader secret. Reader independently enforces read scope. |

Secrets are generated locally per project as independent 256-bit random
values. Each is mounted read-only only where needed. Private server keys
are mounted only by the service they identify. TLS roots are per-service
self-signed certificates with DNS identity and one-day validity. Internal
HTTP clients verify both certificate and hostname. Bearers are static
for the demo session with no JWT claims, independent expiry or hot rotation.
Cross-link rejection tests the scheme's audience binding. Stop and
recreate the project to revoke and rotate bearer credentials. The browser
uses a session key over host loopback HTTP. It keeps the key in the page
and sends it only to its own origin. The local browser and host are trusted.

The mesh permits peer connections. Authentication and policy enforce the
Reader boundary even when Agent can connect directly. Agent has no Reader
secret, backing fixture file or SQLite state mount. The Docker daemon,
host administrator and other trusted services can access their own
secrets/state. A compromised Agent can fabricate reports and repeat reads
within its authorized scope. Its report is presentation data. Gateway audit
and the Reader execution ledger are the sources for execution evidence.
One server-generated operation ID joins each allowed or denied policy event,
its result and any Reader record. The Agent-supplied incident ID is report
context and grants no authority. SQLite is ephemeral and audit is
administrator-accessible. The Passport exports the latest 100 Gateway rows
and status counts. Reader ledger counts are verified separately by the
smoke harness. Network policy enforcement, durable recovery and audit
tamper resistance remain outside this profile.

Containers run nonroot with a read-only root, dropped capabilities,
no-new-privileges, scoped credential mounts and no daemon socket, host
PID or host network. Only Operator publishes a loopback port. The build
fetches pinned public dependencies. The runtime uses no cloud service,
paid API or external infrastructure tool.

## Reproduction and evidence

Run from an isolated checkout, with a local Docker daemon and a free port.

```bash
bash scripts/p84_demo.sh up
# Open the printed URL and enter the key from the printed file path.
# Use the printed cleanup command when finished.
mkdir -m 700 /tmp/aao-review-evidence
bash scripts/p84_demo.sh smoke /tmp/aao-review-evidence
```

The smoke harness checks readiness, browser Host/Origin/session enforcement,
authorized health and log observations, direct authenticated-scope denials
and missing or wrong credentials, forged principal headers, protected mounts,
Reader execution counts, pre-execution audit failure and Reader unavailability.
It correlates Reader and Gateway records, checks the Passport against real
audit, scans outputs and service logs for the generated secrets, and the
launcher verifies project resource and local state removal. Docker's shared
base image and build cache are outside project cleanup. The evidence bundle
records the actual runs. Mandatory GitHub CI, independent advisory review,
trusted Owner publication and formal acceptance remain separate gates.

Builder observation on Docker Engine 28.5.1 and Compose v2.40.0 Desktop:
all four services became healthy. The initial investigation produced two
Reader records covering health and log evidence. One further authorized
forged-header test produced a third record under the configured Agent
principal. Wrong-resource, restart, cross-link, missing/malformed/incorrect
credential, and direct Reader denials produced zero additional Reader
records. Injected audit failure returned HTTP 503 with the count unchanged.
Stopping Reader yielded explicit abstention and a failed audit result.
The Passport API response matched persisted audit. The smoke harness wrote
that response to a JSON file, and the generated
keys were absent from sampled responses and logs. Cleanup verified absence
of project containers, networks, volumes, image tag and session directory.
Browser JavaScript and the browser download interaction remain untested. Policy
exception injection is an in-process test. The live smoke tests actual
policy denials and a live audit failure. The self-signed certificate
expiry and bearer lifecycle were not exercised in the live smoke run.
