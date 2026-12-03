# Phase 1 release readiness

The Owner accepted and closed bounded nonproduction Phase 1 on 2026-12-03.
Learning & Demonstration Mode is active. The accepted source version is
`0.2.0rc1`. Reserve `0.2.0` for a separately authorized stable release.
The historical Stage 1 v0.1.1 label identifies a design revision.
[Python version specification](https://packaging.python.org/en/latest/specifications/version-specifiers/)

## Completed source gates

- [x] Independent Security GO, Correctness GO and artifact integrity PASS on the exact candidate.
- [x] Owner authorized source-only publication under existing licensing terms.
- [x] Mandatory [PR CI](https://github.com/Iliya-Tsvibel/adaptive-agentops/actions/runs/47080081940/job/144161411449) passed with 1,989 tests and one warning. [PR #65](https://github.com/Iliya-Tsvibel/adaptive-agentops/pull/65) was squash-merged under protection and its tree was verified.
- [x] Owner accepted P8.6 and Phase 1 for the demonstrated scope.

The [Phase 1 baseline](../campaigns/stage8-progress.md) retains the accepted
runtime revision and evidence. Later documentation revisions record the
acceptance without extending runtime coverage.

## Remaining distribution gates

- [ ] Confirm rights and choose any future project license and distribution terms. Verify notices and other obligations for each proposed artifact.
- [ ] Remediate or explicitly disposition dependency findings and verify the resolved installs and image contents.
- [ ] Obtain separate Owner authorization for version, tag, channel and assets, with checksums and review evidence.

The source PR added no project license. Public visibility permits viewing and
forking under GitHub terms. Tags, GitHub Releases, package uploads and OCI
distribution remain unauthorized.
[GitHub licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)

## Packaging scope

The product demo uses the source checkout and deployment scripts. The
Python wheel packages Python modules. The audit records artifact hashes
and packaging verification separately. Runtime dependency ranges live in
pyproject.toml. Demo and CI use a pinned Python base and hash-pinned wheels.
Review direct and transitive license/notice obligations before distributing
wheels, and review base image and OS package obligations for any OCI image.

## Dependency release review

The P8.6 scan of the pinned PyPI set found four distinct advisories after
deduplicating aliases. These findings block promotion to general distribution
pending remediation or an explicit profile-specific disposition.

| Pin | Advisory and reviewed-profile relevance |
| --- | --- |
| certifi 2026.7.22 | [GHSA-6q48-6c7w-9gw2](https://github.com/advisories/GHSA-6q48-6c7w-9gw2). Demo service TLS and Kubernetes API TokenReview use explicit profile trust roots. Review other client/build paths before distribution. |
| opentelemetry-api 1.45.1 | [GHSA-mf5v-w3w3-f6cg](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg). FastAPI has a transitive trace-context extraction path when tracing is configured. The accepted profiles leave tracing unconfigured. Review broader instrumentation and carriers before distribution. |
| setuptools 82.0.1 | [GHSA-h35f-9h28-mq5c](https://github.com/advisories/GHSA-h35f-9h28-mq5c) and [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w). The private wheel validation used Linux and trusted project source and did not build a macOS sdist or install untrusted wheels on Windows. |

Runtime pins remain at the accepted profile versions in this candidate.
Changing shared Docker build inputs can alter the exact reviewed runtime
and needs fresh applicability and evidence review. The PyPI scan does not
cover the base OS, container images, host packages or unpublished advisories.

## Backlog

| Priority | Item | Evidence and rationale |
| --- | --- | --- |
| Release gate | Dependency disposition, licensing, notices and explicit release authorization | The completed source gates do not clear these distribution decisions. |
| Optional demo | Browser interaction and Passport download if unverified | API and harness verification cover Passport data. Interactive download is a separate test. |
| Phase 2 | Enforced network isolation and live token lifetime, expiry and rotation | Reachable denial demonstrates authorization. Kubelet's requested lifetime is not an issued lifetime measurement. |
| Phase 2 | Durable audit and trusted restoration | Integrated audit is ephemeral. Post-restore mutation remains NO-GO. |
| Deferred DevLoop | Reviewer write and credential-free Builder isolation | Trusted Owner publication and advisory review are demonstrated; isolation is unverified. D1 remains paused. |
| Nonblocking diagnostics | Delayed CI, historical approval-window/expired approval failures and native abstention | Preserve their logs and limitations. Use provider status to guide CI recovery. |

See the [campaign ledger](../campaigns/stage8-progress.md) for evidence on
the exact P8.4 and P8.5 revisions. Phase 2 cloud/commercial expansion is deferred.
