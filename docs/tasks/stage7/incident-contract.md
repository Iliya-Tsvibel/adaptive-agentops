# Stage 7 Incident Investigation Agent

The operator selects one bounded simulated demo-api incident. The CLI emits
one structured report with source-backed observations, explicit inference,
gaps, denied route requests, and a typed restart proposal where justified.
Production remains NO-GO. The incident CLI has read-only evidence authority.

The initial profile uses two in-process, typed synthetic sources. Health is
the initial read. Degraded or missing health triggers a log read. An optional
untrusted route suggestion can add that read, but cannot remove required
evidence, set identity, invoke a third capability, or grant remediation.
An unhealthy observation and a fresh stalled-worker record from independent
fixture source types are required together for a proposal. Corresponding
source references bind the normalized records and acquisition metadata. Raw
logs, model messages and caller-supplied route values are never disclosed.

Deterministic routing is the reproducible default. Optional local Ollama
inference sees only normalized health and the fixed demo-api resource.
It returns one typed decision, READ_LOGS or FINISH. Trusted code permits
one optional log read, consolidates duplicate read requests, and denies
FINISH when evidence is still required. Missing health skips inference
and still requires the log read. Inference failure falls back to the
same deterministic evidence policy. The report records categorized route
decisions, including denials, without retaining raw model output or raw
source text. Unrecognized source values are invalid evidence and cause
abstention.

The adapter sends one loopback request with zero retries. HTTPX allows
2 seconds to connect and 20 seconds of read inactivity while waiting for
response headers or the next response chunk. A separate 30-second
cooperative deadline covers the entire async request and response read.
Ollama returns a single JSON response, so model loading and generation
can exhaust the read timeout before headers arrive. A canceled request
may leave inference running. The request disables thinking and caps
generation at 128 tokens. The route schema constrains model output.
Trusted validation independently rejects extra fields, authority claims, unknown decisions
and outputs exceeding 512 UTF-8 bytes. The phase permits at most two
fixture reads per incident. Evaluated model behavior remains separate
from mocked transport and frozen deterministic evidence.
One Agent, typed Python adapters and a CLI keep review and operation small.
Multiple agents, MCP and a network service would add authorities or
operational surface without improving this slice. Actual Git or system log
access is outside the synthetic profile.

The typed proposal is intent. The accepted hardened submission API requires
the configured Agent UID and scoped grant. Approval, reservation, dispatch
and historical inspection remain separate accepted operations. The report
contains no execution authority, protected dispatch ID or controller/store
configuration. The read-only CLI does not submit, approve or execute actions.

## Storage continuity

Fresh trusted provisioning is the only eligible state for a new positive
Stage 7 mutation demonstration. Same-node replacement with verified original
backing files is a continuity case bounded by the accepted deployment
contract. Missing stores, stale but valid SQLite snapshots, rollback of
Target claims, mixed Controller/Target/audit generations, interrupted start
and uncertain continuity require operator escalation and no mutation
resumption. A schema, checksum, inode, Pod UID, PVC or marker stored in the
same rollback domain supplies no independent generation anchor. Preserve
UNKNOWN and retained evidence. Separately authorized read-only inspection
still requires its accepted lease, scope, trusted source and durable audit.

Post-restore mutation would require trusted generation evidence held outside
the Controller, Target and audit rollback domain. This profile introduces
no recovery credential, restoration input or generation anchor. The accepted
Stage 7.N run 46182797179 applies only to its fresh disposable fixture and
does not cover this adaptive routing revision or post-restore mutation.

No new native workflow was authorized by this contract. Existing privileged
source allowlists do not include this CLI. A fresh integrated distinct-UID
demonstration requires owner authorization of a reviewed staging profile.
