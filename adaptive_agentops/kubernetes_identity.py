"""TokenReview response boundary for the nonproduction identity profile."""

from collections.abc import Callable

_PROFILE_NAMESPACE = "p82-lab"
_AUDIENCE = {"agent": "gateway", "gateway": "reader"}


def authenticate(
    token: str | None, peer: str, review: Callable[[dict], object], *,
    namespace: str = _PROFILE_NAMESPACE, audience: str | None = None,
) -> str | None:
    """Return the exact allowed KSA subject after a trusted API server review.

    The caller supplies the expected peer from trusted routing configuration.
    The review transport must authenticate the API server and keep request
    bodies out of logs. Resource policy runs separately after authentication.
    """
    if not isinstance(token, str) or not token.strip():
        return None
    if audience is None:
        audience = _AUDIENCE.get(peer)
    if not audience:
        return None
    subject = f"system:serviceaccount:{namespace}:{peer}"
    return subject if review_subject(token, audience, review) == subject else None


def review_subject(token: str, audience: str, review: Callable[[dict], object]) -> str | None:
    """Return the authenticated subject for an exact audience from a trusted review."""
    try:
        response = review({
            "apiVersion": "authentication.k8s.io/v1",
            "kind": "TokenReview",
            "spec": {"token": token, "audiences": [audience]},
        })
    except Exception:
        return None
    if not isinstance(response, dict):
        return None
    status = response.get("status")
    if not isinstance(status, dict) or status.get("authenticated") is not True:
        return None
    error = status.get("error", "")
    if not isinstance(error, str) or error != "":
        return None
    user = status.get("user")
    if status.get("audiences") != [audience] or not isinstance(user, dict):
        return None
    username = user.get("username")
    return username if isinstance(username, str) and username else None


PRODUCT_NAMESPACE = "p85-lab"
PRODUCT_LINKS = {
    "operator-agent": ("operator", "agent"),
    "operator-gateway": ("operator", "gateway"),
    "agent-gateway": ("agent", "gateway"),
    "gateway-reader": ("gateway", "reader"),
}
