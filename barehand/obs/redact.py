"""Redaction re-exported in one place so log paths cannot forget it."""
from ..sandbox.secrets import redact, looks_secret


def safe(text):
    return redact(text or "")


def preview(text, limit=120):
    body = safe(text or "").replace("\n", " ")
    return body[:limit]
