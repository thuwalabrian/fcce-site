"""Site identity shared by the FastAPI app and the static build."""

from __future__ import annotations

import os

DEFAULT_SITE_URL = "https://fcce-site.pages.dev"
DEFAULT_CONTACT_EMAIL = "info@fcceconsultingmw.com"


def _clean(value: str | None) -> str:
    return (value or "").strip()


def site_url() -> str:
    """Canonical public URL, without a trailing slash.

    SITE_URL wins. FCCE_SITE_URL remains an alias for existing deploys.
    An empty result means the caller should fall back to the request URL.
    """
    configured = _clean(os.environ.get("SITE_URL")) or _clean(os.environ.get("FCCE_SITE_URL"))
    return configured.rstrip("/")


def contact_email() -> str:
    return _clean(os.environ.get("CONTACT_EMAIL")) or DEFAULT_CONTACT_EMAIL
