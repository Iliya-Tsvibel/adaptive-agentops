# Stage 7 Incident Investigation campaign

**OWNER ACCEPTED & CLOSED for the bounded Stage 7 profile. Production NO-GO.**

## Owner acceptance and closure · 2026-12-01

The Owner accepted and closed the bounded synthetic, nonproduction incident
investigation profile. It reads at most two fixture sources, validates the
source references, and can emit a typed simulated restart proposal. Optional
CPU-only local inference provides typed route advice under the evidence policy.
Production, mutation after restore, and privileged runs remain NO-GO. An
independent storage-generation anchor and broader model reliability remain
unverified.

[Implementation PR #58](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/58)
squash-merged at `739b110a248304c27f10975d334686ec8ad58d06`. The Owner supplied independent Security GO
and Correctness GO for the exact bounded candidate.

- Base `df9b29b10f489022fe0240e053a799dde74b9c98`
- Reviewed and merged tree `b678d7ddc7b6f551a61b331b3a37b1257af0da06`
- Frozen binary patch SHA-256 `f653c0efb0cabdafedbd612d91cfa4f98cd8828775b5f88e3553f08a43c1140b`
- Local evidence SHA-256 `3e66a609af34a0015ae8fb23600a02279a0fbb45922dcb17bf70484a1f650873`
- Local live probe SHA-256 `6c2e1b8cbb3a68f26432d62ab336d5cd21cd796a49a3e6fb1534e173b380959b`

The required [GitHub test check](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46620017307/job/142546981511)
passed on the reviewed tree. The unprivileged full local regression passed
1,931 tests with port 8001 available. The unchanged 36-case corpus scored 36/36
routing, 79/79 attribution, 36/36 dispositions, 36/36 denial decisions and
24/24 mandatory abstentions, with at most two reads.

With Ollama 0.40.14 and `qwen3.5:2b-q4_K_M` on CPU, healthy returned FINISH
in 1.764 s (NO_ACTION, one read) and stalled returned READ_LOGS in 1.950 s
(PROPOSE_RESTART, two reads). Missing health skipped inference (ABSTAIN, two
reads). CUDA warm-up stalled on the test host. The CPU profile uses the
existing 20-second HTTPX read timeout and 30-second cooperative deadline.

[Stage 7.N run 46182797179](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/46182797179)
succeeded at the candidate base. The Owner had accepted that evidence for
the fresh disposable native fixture. The closure used zero additional
privileged runs and zero additional spend.

## Historical campaign record

The entries below record the campaign before Owner closure.

The verified starting main was
`d861f2318b9536e303a84b35685c243970268e5b`, tree
`98070fe39f5889ee271231385d60d172c24a85ec`. The owner approved the bounded
Stage 7 campaign and English deliverables. The external canonical MasterBrief
and standalone Stage 1 contracts were unavailable in the repository.
The published accepted architecture and runtime contracts supply the
security baseline for the read-only profile. PR #55 is outside this package.

[Architecture and recovery contract](../tasks/stage7/incident-contract.md) ·
[Operator demo](../tasks/stage7/operator-demo.md)

### Review and evidence

A separately instantiated read-only architecture reviewer approved the
bounded fixture design conditionally and identified the native staging
limit. A separate reviewer verified 36 expected labels without executing
scoring. They identified premature acquisition timestamps and non-string
route handling. The repair timestamps each read independently and rejects
non-string or oversized requests before JSON parsing.

The frozen corpus SHA-256 is
`e1bf9e4f1f95883d6cccce20e3077873b2e0b8ac9852cdd2f287f065450aae71`.
One deterministic run scored 36/36 routing, 79/79 attribution checks,
36/36 dispositions, 36/36 denial decisions and 24/24 mandatory
abstentions. It issued 67 bounded fixture reads, at most two per incident,
with p50 0.094 ms and p95 0.132 ms for 36 in-process samples.
Route injection was tested by submitting instruction-bearing arguments and
forged authority fields. Model resistance to raw adversarial source text
was outside this normalized fixture profile.

A separate local run used Ollama 0.40.14 and installed
`qwen3.5:2b-q4_K_M` with cloud disabled. Three incident flows were run
once. Healthy and stalled returned model NO_ACTION. Missing health skipped
inference. The deterministic reports returned NO_ACTION, PROPOSE_RESTART,
and ABSTAIN respectively, with one, two, and two fixture reads. The two live
inference flows took 8.039 s and 0.477 s. The model did not add a read in
this small run. Mocked tests exercise the optional extra read and denial
boundary. This is no general model-routing accuracy claim.

The ordinary composition regression feeds the CLI proposal through
accepted Controller handling, issues and checks a separate approval,
commits one actual SQLite Target receipt and models the lost ACK. It
checks spent approval, repeat denial, historical UNKNOWN, correlated
historical lookup and durable inspection audit. IPC and peer checks in
that test are modeled. A read-only pre-effect SQLite copy passed integrity
checks while lacking the later claim. The test performs no restoration.

### Historical native acceptance gate

The following gate and proposed update describe the pre-acceptance checkpoint.
The Owner closure above records the later decision.

The existing native staging allowlists exclude Stage 7 source. A new or
materially changed privileged profile requires separate owner authorization
under the approved contract. No native run was dispatched. Usage **0/4**
and additional paid spending **$0**. Historical native evidence remains
historical. No restored state may resume mutation, and the read-only CLI
has no capability to make that decision or execute any action.

### Proposed MasterBrief delta

Record the implemented Stage 7 synthetic Incident Investigation CLI, its
two-source evidence mediation and typed proposal, the reviewed 36-case
deterministic result, and limited Ollama evaluation. Mark fresh native
integration pending and Production NO-GO. Preserve Stage 6 acceptance.

### Stage 7.N staging candidate

The [Stage 7.N contract](../tasks/stage7/native-contract.md) defines the
fresh-disposable fixture, permitted files, and expected native checks.
The new profile stages exact source files, with its own mode and workflow.
The positive submission is derived in the native probe from the actual
Stage 7 incident report under the Agent UID. The Stage 6.E fixture
provides separate approval, lost acknowledgement, replay denial and
audited historic inspection. Earlier workflow profiles retain their
original source lists and default fixture flow.

This package changes test staging and evidence only. No Stage 7.N
privileged workflow was dispatched. 0/4 runs used, $0 additional spend.
Stage 7 remains CONDITIONAL pending a separately authorized native run
and formal owner acceptance.
