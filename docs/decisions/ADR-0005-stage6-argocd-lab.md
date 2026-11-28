# ADR-0005 — Co-located Kubernetes and scoped Argo CD lab

**ACCEPTED for the documented disposable, single-node, nonproduction lab.
Production NO-GO.** The lab was tested on 2026-11-28. The
[owner decision](../campaigns/stage6-k8s-gitops-progress.md) records
the exact accepted implementation and assessed main.

The owner reopened Kubernetes and GitOps implementation after the
[earlier feasibility decision](ADR-0004-stage6-kubernetes-topology.md)
and [GitOps deferral](stage6-gitops-disposition.md). Those records retain
the rationale from the earlier campaign. This profile keeps rejected
cross-node UDS and host PID sharing outside scope.

Choose one single-node kind cluster and one Recreate Deployment with a
shared private PID namespace. Each role has a separate nonroot UID. Use
image-defined role groups and verify their runtime values. Mount only
role-required socket and state paths. The Agent receives only a read-only
proposal mount. Distinct requester, approver and inspector links retain
their native checks. Use the existing application paths and disposable
fixture wrappers. The test operator runs authenticated role commands
under their respective container identities.

The trusted node bootstrap provisions local PV/PVC bindings that Argo
cannot change. Replacement is supported with the original node, claim
bindings and backing files. Required missing state denies startup. This
configuration supplies no storage-generation anchor. Do not enable
mutation after uncertain storage restoration or rollback.

Use the pinned Argo CD namespace install and a dedicated AppProject.
Serve the reviewed lab Git source through a read-only smart HTTP
endpoint with no GitHub write credentials. Use a short-lived scoped
destination identity. After initial creation from an exact Git commit,
remove create permission and keep the Deployment spec immutable through
independent admission. Allow the Git-managed metadata demonstration
without permitting identity, mount, image, capabilities, or state changes.
Deployments and stores cannot be deleted by the reconciler.

This imposes a trusted disposable administrator and Git publisher,
co-locates roles on one node and rules out unattended recovery. It
separates workload identity, mutation approval and reconciliation without
introducing a new application identity protocol.

[Implementation contract](../tasks/stage6/k8s-gitops-acceptance.md) ·
[Technical assessment and limitations](../stage6-k8s-gitops-assessment.md)
