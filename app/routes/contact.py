"""Contact form submission endpoint."""

from __future__ import annotations

import logging
import re

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from app import contact_store, email_notifier

router = APIRouter()
logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MAX_LEN = 2000


def _clean(value: str | None, limit: int = MAX_LEN) -> str:
    return (value or "").strip()[:limit]


def _validate(name: str, email: str, message: str) -> list[str]:
    errors: list[str] = []
    if not name:
        errors.append("Please enter your full name.")
    if not email:
        errors.append("Please enter your email address.")
    elif not EMAIL_RE.match(email):
        errors.append("Please enter a valid email address.")
    if not message:
        errors.append("Please tell us a little about your project.")
    return errors


def _wants_json(request: Request) -> bool:
    accept = request.headers.get("accept", "")
    requested_with = request.headers.get("x-requested-with", "")
    return "application/json" in accept or requested_with.lower() == "fetch"


@router.post("/contact")
async def submit_contact(
    request: Request,
    name: str = Form(""),
    organisation: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    address: str = Form(""),
    city: str = Form(""),
    country: str = Form(""),
    service: str = Form(""),
    message: str = Form(""),
    website: str = Form(""),
):
    name = _clean(name, 200)
    organisation = _clean(organisation, 200)
    email = _clean(email, 254)
    phone = _clean(phone, 50)
    address = _clean(address, 300)
    city = _clean(city, 100)
    country = _clean(country, 100)
    service = _clean(service, 100)
    message = _clean(message)
    website = _clean(website, 200)

    if website:
        errors = ["Submission rejected."]
        if _wants_json(request):
            return JSONResponse({"ok": False, "errors": errors}, status_code=422)
        return RedirectResponse(url="/contact?error=1#callback", status_code=303)

    client_ip = request.client.host if request.client else None
    if contact_store.is_rate_limited(client_ip):
        errors = ["Too many requests. Please wait 15 minutes before trying again."]
        if _wants_json(request):
            return JSONResponse({"ok": False, "errors": errors}, status_code=429)
        return RedirectResponse(url="/contact?rate_limited=1#callback", status_code=303)

    errors = _validate(name, email, message)
    if errors:
        if _wants_json(request):
            return JSONResponse({"ok": False, "errors": errors}, status_code=422)
        return RedirectResponse(url="/contact?error=1#callback", status_code=303)

    submission_id = contact_store.save_submission(
        name=name,
        email=email,
        message=message,
        organisation=organisation,
        phone=phone,
        service=service,
        address=address,
        city=city,
        country=country,
    )

    if email_notifier.notification_configured():
        try:
            email_notifier.send_submission_notification(submission_id=submission_id, name=name,
                organisation=organisation, email=email, phone=phone, address=address, city=city,
                country=country, service=service, message=message)
        except email_notifier.EmailConfigurationError:
            logger.error("Callback submission %s was stored but email notification is not configured", submission_id)
        except email_notifier.EmailNotificationError:
            logger.exception("Callback submission %s was stored but email delivery failed", submission_id)

    if _wants_json(request):
        return JSONResponse(
            {
                "ok": True,
                "id": submission_id,
                "message": "Thank you — your request has been received. We’ll be in touch within one working day.",
            },
            status_code=201,
        )

    return RedirectResponse(url="/contact?sent=1#callback", status_code=303)