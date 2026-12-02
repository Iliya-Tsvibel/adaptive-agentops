# P8.3 TokenReview verification

The verifier takes the expected peer from trusted routing configuration and
uses a trusted TokenReview transport. The transport must authenticate the API
server with the configured CA and use a preauthorized validation identity.
The verifier requires literal authenticated boolean true, the exact expected
audience, and the exact namespace-qualified service account subject. It
accepts an absent error field or an empty error string and rejects every
other error value. Review exceptions fail closed. This candidate installs
no runtime transport or role binding.

## Original native run

The Builder ran the archived native probe against the temporary Docker-backed
kind cluster `aao-stage8-p83` in context `kind-aao-stage8-p83`, with a dedicated
kubeconfig and the synthetic namespace `p82-lab`. The successful runner used
SHA-256-checked kind v0.33.0 and kubectl v1.37.0, and a digest-pinned
`kindest/node:v1.37.0` image. The review package records the runner, probe,
invocation, checksums, and results. The earlier loopback and missing-context
preflight records were superseded by this run.

The probe created the Agent, Gateway, and Reader service accounts with
automount disabled and a synthetic protected ConfigMap. It obtained credentials
directly through Kubernetes TokenRequest with a requested lifetime of 600
seconds. Issued lifetime, Pod projection, and rotation were unverified.
The Builder observed the original verifier accept the expected Agent and
Gateway subjects with audiences `gateway` and `reader`, respectively.
The API rejected the wrong-audience and invalid credentials. The API
authenticated an alternate Reader subject for audience `gateway`, and the
local verifier rejected the subject mismatch for Agent. The local verifier
also rejected a missing credential. The Builder used a separate Agent
TokenRequest credential for the default API audience and observed Forbidden
responses identifying the authenticated Agent for TokenReview creation and
the protected ConfigMap read.

The cleanup log records kind deleting its node and the subsequent Docker
check finding no cluster-labelled containers. Kubeconfig and temporary-file
cleanup were unverified by the retained evidence. The independent advisory
reviewer inspected the probe and results without independently running the
cluster tests.

## Repaired candidate

The native evidence applies to the original candidate. The repair was
tested offline using TokenReview response fixtures and the existing resource
policy. Gateway runtime integration, network isolation, and live GCP IAM
remain unverified.
