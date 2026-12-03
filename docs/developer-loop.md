# Supervised engineering and publication

The [repository instructions](../AGENTS.md), [security rules](../SECURITY.md),
and [approved architecture](architecture/stage4-local.md) define the
boundaries. The [Stage 4 campaign contract](campaigns/stage4-autonomous-completion.md)
was a bounded authorization for the completed Stage 4 campaign; it is **closed**.
Its unused native dispatch allowance does not carry to Stage 5.
Future merges and privileged native execution require their own approved scope,
independent review, and specific owner authorization. The owner retains formal milestone acceptance.
Runtime human approval for Control Plane mutations remains mandatory.
Production remains NO-GO.

## Current operating mode

Phase 1 is Owner accepted and closed. Learning & Demonstration Mode is
active. The supervised process below describes the verified P8.6 workflow
and applies to future work only under a separately authorized task contract.
The `docs/campaigns/stage8-progress.md` identifies the accepted
runtime baseline. Documentation maintenance leaves its evidence attribution
unchanged.

## Task contracts

Before editing, record the approved base SHA, objective, file allowlist,
required verification, and the specific publication actions authorized by
the owner. Check the current remote base with approved read access. Resolve
approval provenance and architecture conflicts before changing files.
[Stage 4.1 accepted scope](stage4-native-acceptance.md) ·
[Stage 4.2 task contract](tasks/stage4/4.2-scoped-delegation-contract.md)

Run the read-only doctor from the isolated worktree before editing.

```bash
python3 scripts/devloop_doctor.py --expected-base <verified-base-sha>
```

The full check requires a clean linked worktree at the specified base and
checks local origin configuration and cached refs. It blocks object
replacement and partial clones and disables Git transport. It does not verify
an owner's identity, inspect sandbox enforcement, or certify that local refs
are current. Use `--docs-only` to validate the required
documents, their inline links, and status metadata while editing or in a
detached CI checkout without running Git checks. External links are
checked as references, with live verification left to the Builder.
A blocked result requires investigation before relying on the affected gate.

## Build, review, validate, and hand off

D1 unattended automation is conditional and paused pending separate authorization.
The supervised Builder prepares and verifies an isolated candidate. The
independent advisory Reviewer inspects the exact tree and returns Security
and Correctness verdicts. Reviewer write isolation and credential-free
Builder isolation are unverified. Missing independent review blocks
publication. The trusted Owner publication context runs the established
publisher only after explicit authorization, preserving exact-tree review,
effective branch protection, mandatory CI, and protected merge gates.

Continue ordinary authorized work through candidate freeze and advisory review.
Diagnose blockers using current official documentation and exact remote
metadata before requesting Owner action. Reuse eligible checks and avoid
redundant CI runs. Record metadata-only recovery with base, tree and patch
correspondence. Carry nonblocking debt forward. Preserve mandatory CI,
exact-tree independent review and separate Owner acceptance.
Stop the affected path at an authorization, security, infrastructure or
exhausted-repair gate. Campaign authority cannot expand privileges, authorize
production, resume mutation after untrusted restoration, or retry an
uncertain dispatch.

1. **Builder:** Create one isolated worktree at the verified base. Implement only the allowlisted changes. Run focused and full unprivileged regressions as applicable. Include actual commands and results.
2. **Independent Reviewer:** Inspect the exact diff against the approved base, contract, security assumptions, and test evidence. Return severity, file and line, impact, remediation, and a GO or NO-GO verdict. The advisory Reviewer is instructed to stay read-only.
3. **Repair and local CI:** Use at most two repair cycles total across review and CI. Keep repairs within scope, repeat affected checks, and ask the same independent Reviewer to assess material changes. Never reuse an earlier verdict for a materially different diff.
4. **Publication and GitHub CI:** When the Owner separately authorizes publication, the trusted Owner publisher commits and pushes only the reviewed files and opens one PR. Its standard CI starts on the PR event. Check that the PR base and head, published patch, and commit tree match the reviewed base and diff. Verify completed GitHub CI and job evidence for that exact published revision. Post the attributed review and evidence only within the granted publication authority.
5. **Merge gate:** Require verified scope, matching reviewed and tested trees, passing CI, independent review PASS, and resolution of blocking findings. Squash merge when the task's owner-granted merge authority and all applicable gates allow it. Disclose residual risks in the evidence record.
6. **Native evidence:** When required, apply the active task's authorized native dispatch gates, including exact merged SHA, verified owner identity, approved runner and workflow, spending policy and the dispatch budget. Require the actual job and marker evidence and independent verification before progression.

## Review evidence

Preserve the independent reviewer's original report or a clearly revisioned,
attributed copy. Record the reviewer identity or agent context, its separation
from the Builder, the read-only restrictions used, and any limitations.
Distinguish independent reviewer reports from submitted GitHub review objects
and platform approvals. Do not reconstruct missing historical artifacts or
claim a review, signature, approval or test execution without evidence.

Bind each report to the exact base and candidate tree. Stage the complete
candidate, record its tree with `git write-tree`, and hash the bytes from
`git diff --cached --binary --no-ext-diff --no-textconv --no-renames --no-color <base>`
with SHA-256. The Reviewer independently records the same identifiers and
fingerprint from the candidate. After publication, record the head SHA and
compare the tree and the corresponding base-to-head diff using the same
options. Include findings, severity, disposition and repair history, with a
new report revision for every changed candidate. Record actual local commands
and results, CI run and job links, the tested checkout SHA and tree, and the
merged SHA and tree. Retain an immutable or revisioned artifact, such as a
commit-addressed report or a separately preserved report per review revision.
A patch ID alone cannot verify the reviewed tree. Stop on unresolved
mismatches or unverifiable gates.

## Post-merge retrospective

After each merge, record the task and PR, reviewed base and head, merge SHA,
review and CI evidence, repair count, failures or retries, human interventions,
remaining risks and deferred acceptance work. After each native run, record
its actual outcome, revision, markers and usage in the active task's evidence record.
The [Stage 4 campaign ledger](campaigns/stage4-progress.md) is a historical example.
Leave a resumable checkpoint when interrupted. Keep credentials and private logs
out of repository evidence.

## Ordinary GitHub CI

The **CI** workflow runs on pull requests into `main` and on manual dispatch.
A squash merge alone does not trigger post-merge CI. Compare the tree
actually tested by the PR job with the merged tree. Once GitHub registers
`workflow_dispatch` from the default branch, use **Actions → CI → Run workflow**
for a manual run. A newer run cancels an older run for the same ref. The test
job has a 10-minute timeout. This public repository uses standard GitHub-hosted
runners. Apply the established zero-spend policy before opening a PR,
which can start CI. Stop for evidence of changed spending risk.

The runner checks out the code with read-only repository access and disables
credential persistence. Setup pulls the pinned Python 3.12 image and downloads
the pinned wheels. The project install and sequential pytest run take place in
a disposable, non-root Docker container with only loopback networking. Git
metadata stays available for the evaluator tests, and port 8001 stays private to
the container. CI uses mocked model transports and requires no provider keys.

From a Git checkout with an existing Python 3.12 test environment, run:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q --tb=short
```

Keep loopback port 8001 free for local runs. For a missing required check, inspect public provider status and the incident
timeline first. Then inspect the PR head and synthetic merge check suites,
workflow settings, event type, pending approval and app identity. Preserve
timestamps and reuse an eligible run if one appears. A manual dispatch
does not satisfy the mandatory PR check. The P8.5 delayed runs followed a
reported [Actions and Webhooks incident](https://stspg.io/1vhl5mtky7g3).
The incident is the strongest explanation; per-event causation was not
established. For a CI failure, open the job
summary and the first failed step. To rerun a failed test, append its pytest
node ID to the command above. CI keeps diagnostics in the job log and uploads
no artifacts.

When project dependencies change, update the exact versions and SHA-256 hashes
for the Linux x86-64 Python 3.12 wheels in `.github/ci-requirements.txt`.
Review additions and removals in the workflow's package allowlist, including
transitive and build dependencies. The download step accepts only approved
hashed wheel pins from PyPI.
Review the upstream release and its exact commit before updating the checkout
action pin.
