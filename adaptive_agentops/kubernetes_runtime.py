"""Bounded CA-verified TokenReview transport for the disposable product profile."""

import ssl

import httpx

from adaptive_agentops.kubernetes_identity import PRODUCT_LINKS, PRODUCT_NAMESPACE, review_subject

TOKEN_REVIEW_URL = "https://kubernetes.default.svc/apis/authentication.k8s.io/v1/tokenreviews"


class ProjectedIdentity:
    def __init__(self, role, config):
        self.role = role
        self.config = config
        self.ca = (ssl.create_default_context(cafile=str(config / "api-ca.crt"))
                   if any(receiver == role for _, receiver in PRODUCT_LINKS.values()) else None)

    def outbound(self, link):
        sender, _ = PRODUCT_LINKS[link]
        if self.role != sender:
            raise ValueError("Invalid workload route")
        return (self.config / link).read_text("ascii").strip()

    def rejection_reason(self, headers, link):
        sender, receiver = PRODUCT_LINKS[link]
        if self.role != receiver or len(headers) != 1:
            return "invalid-credential"
        scheme, _, token = headers[0].partition(" ")
        if (scheme != "Bearer" or not token or len(token) > 8192
                or not token.isascii() or any(c.isspace() for c in token)):
            return "invalid-credential"
        subject = review_subject(token, f"aao-p85:{link}", self.review)
        if subject is None:
            return "tokenreview-rejected"
        if subject != f"system:serviceaccount:{PRODUCT_NAMESPACE}:{sender}":
            return "subject-mismatch"
        return None

    def review(self, proposal):
        credential = (self.config / "api-token").read_text("ascii").strip()
        with httpx.Client(verify=self.ca, trust_env=False, timeout=1.5) as client:
            response = client.post(TOKEN_REVIEW_URL, json=proposal,
                                   headers={"Authorization": "Bearer " + credential})
            response.raise_for_status()
            return response.json()
