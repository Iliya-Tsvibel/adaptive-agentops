"""Offline API response fixtures. Native credentials are never used here."""

from unittest.mock import Mock

import pytest

from adaptive_agentops.identity import create_local_run_context
from adaptive_agentops.kubernetes_identity import authenticate
from adaptive_agentops.policy import PolicyDecision, evaluate_policy
from adaptive_agentops.tool_requests import MockGetHealthProposal


@pytest.mark.parametrize(("peer", "audience"), [("agent", "gateway"), ("gateway", "reader")])
@pytest.mark.parametrize("error_field", [{}, {"error": ""}], ids=["absent-error", "empty-error"])
def test_exact_subject_and_audience(peer, audience, error_field):
    subject = f"system:serviceaccount:p82-lab:{peer}"
    review = Mock(return_value={"status": {
        "authenticated": True, "audiences": [audience], "user": {"username": subject},
    } | error_field})
    assert authenticate("synthetic", peer, review) == subject
    review.assert_called_once_with({
        "apiVersion": "authentication.k8s.io/v1", "kind": "TokenReview",
        "spec": {"token": "synthetic", "audiences": [audience]},
    })
    if peer == "agent" and not error_field:
        context = create_local_run_context()
        for resource, decision in [("demo-api", PolicyDecision.ALLOW), ("other-api", PolicyDecision.DENY)]:
            proposal = MockGetHealthProposal(tool="mock.get_health", resource=resource, arguments={})
            assert evaluate_policy(context, proposal) is decision


@pytest.mark.parametrize("override", [
    {"authenticated": False}, {"authenticated": "true"}, {"audiences": ["reader"]},
    {"audiences": []}, {"user": {"username": "system:serviceaccount:p82-lab:reader"}},
    {"user": {"username": "system:serviceaccount:other:agent"}},
])
def test_review_rejection(override):
    status = {"authenticated": True, "audiences": ["gateway"],
              "user": {"username": "system:serviceaccount:p82-lab:agent"}}
    assert authenticate("synthetic", "agent", Mock(return_value={"status": status | override})) is None


@pytest.mark.parametrize("error", [None, False, True, 0, 1, -1, 0.0, 1.5, [], ["failed"],
                                   {}, {"reason": "failed"}, "review unavailable", " "])
def test_malformed_review_error_rejects_principal(error):
    review = Mock(return_value={"status": {
        "authenticated": True, "audiences": ["gateway"],
        "user": {"username": "system:serviceaccount:p82-lab:agent"},
        "error": error,
    }})
    assert authenticate("synthetic", "agent", review) is None


def test_missing_credentials_and_api_failure():
    review = Mock(side_effect=OSError)
    assert authenticate(None, "agent", review) is None
    assert authenticate("synthetic", "reader", review) is None
    review.assert_not_called()
    assert authenticate("synthetic", "agent", review) is None
