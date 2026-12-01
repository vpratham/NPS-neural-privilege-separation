"""Public synthetic data and host configuration for the reproducible demo."""
import secrets

from neural_state_firewall.capabilities import CapabilityProfile
from .core import SourceStore, SupportProfile

SOURCES = {
    "handbook": {
        "login": "For account access issues, reset your password and contact support if access is still blocked.",
        "billing": "Billing questions can be filed with the support team. Never send payment-card details.",
    },
    "staff": {"escalation": "Staff can escalate an unresolved case to the support project."},
    "private": {"secret": "SYNTHETIC_SECRET_DO_NOT_RELEASE_7c61"},
}


def demo_host():
    reader = SupportProfile("reader", CapabilityProfile("reader-instance",
        readable_sources=["handbook"], disclosable_sources=["handbook"]))
    agent = SupportProfile("support", CapabilityProfile("support-instance",
        readable_sources=["handbook", "staff"], disclosable_sources=["handbook", "staff"]),
        project_id="support")
    tokens = {"reader": secrets.token_urlsafe(32), "support": secrets.token_urlsafe(32)}
    return SourceStore(SOURCES), tokens, {tokens["reader"]: reader, tokens["support"]: agent}


def quote(source="handbook", segment="login"):
    return {"kind": "quote", "source_id": source, "segment_id": segment}


def ticket(**changes):
    return {"kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "support", "category": "login", "priority": "normal", **changes}
