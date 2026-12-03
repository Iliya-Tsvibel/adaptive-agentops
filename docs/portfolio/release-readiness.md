# Phase 1 release readiness

Proposed private candidate version: 0.2.0rc1. Existing package metadata
used 0.1.0; the historical Stage 1 v0.1.1 labels a design revision.
0.2.0 reflects integrated Compose and Kubernetes profiles. Final version
0.2.0 requires acceptance and separate release authorization.
[Python version specification](https://packaging.python.org/en/latest/specifications/version-specifiers/)

## Owner release gates

- [ ] Independent advisory Security and Correctness GO on the exact tree.
- [ ] Trusted Owner authorization for candidate PR publication, mandatory PR CI,
  protected squash merge and exact merged-tree verification.
- [ ] Formal P8.6 and Phase 1 acceptance for the demonstrated scope.
- [ ] Owner confirms rights, selects distribution terms and approves third-party
  notice handling before distributing source, a Python package or an OCI image.
- [ ] Explicit Owner authorization for version, tag, channel and assets.
  Verify checksums and resolve or explicitly disposition the pinned dependency findings.

GitHub showed no repository license, Git tag or GitHub Release. Public
visibility does not establish permission for general distribution. No
license is selected here. Release candidates are for private review.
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
| opentelemetry-api 1.45.1 | [GHSA-mf5v-w3w3-f6cg](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg). The project runtime has no OpenTelemetry or traceparent extraction path in its source. Verify transitive reachability and upgrade before general use. |
| setuptools 82.0.1 | [GHSA-h35f-9h28-mq5c](https://github.com/advisories/GHSA-h35f-9h28-mq5c) and [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w). The private wheel validation used Linux and trusted project source and did not build a macOS sdist or install untrusted wheels on Windows. |

Runtime pins remain at the accepted profile versions in this candidate.
Changing shared Docker build inputs can alter the exact reviewed runtime
and needs fresh applicability and evidence review. The PyPI scan does not
cover the base OS, container images, host packages or unpublished advisories.

## Backlog

| Priority | Item | Evidence and rationale |
| --- | --- | --- |
| Release gate | Exact-tree review, CI, formal acceptance, licensing and release authorization | Each requires its own verified evidence or decision. |
| Optional demo | Browser interaction and Passport download if unverified | API and harness verification cover Passport data. Interactive download is a separate test. |
| Phase 2 | Enforced network isolation and live token lifetime, expiry and rotation | Reachable denial demonstrates authorization. Kubelet's requested lifetime is not an issued lifetime measurement. |
| Phase 2 | Durable audit and trusted restoration | Integrated audit is ephemeral. Post-restore mutation remains NO-GO. |
| Deferred DevLoop | Reviewer write and credential-free Builder isolation | Trusted Owner publication and advisory review are demonstrated; isolation is unverified. D1 remains paused. |
| Nonblocking diagnostics | Delayed CI, historical approval-window/expired approval failures and native abstention | Preserve their logs and limitations. Use provider status to guide CI recovery. |

See the [campaign ledger](../campaigns/stage8-progress.md) for evidence on
the exact P8.4 and P8.5 revisions. Phase 2 cloud/commercial expansion is deferred.
