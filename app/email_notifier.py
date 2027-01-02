"""Send callback notifications through Resend, or the SMTP relay fallback."""
from __future__ import annotations
import html
import json
import os
import smtplib
import ssl
import urllib.error
import urllib.request
from datetime import datetime, timezone
from email.message import EmailMessage

class EmailNotificationError(RuntimeError):
    """The callback was saved, but its email notification could not be sent."""

class EmailConfigurationError(EmailNotificationError):
    """SMTP notification settings are missing or inconsistent."""

def _resend_configured() -> bool:
    return bool(
        os.environ.get("RESEND_API_KEY", "").strip()
        and os.environ.get("CONTACT_NOTIFY_TO", "").strip()
        and (os.environ.get("CONTACT_FROM", "").strip() or os.environ.get("CONTACT_NOTIFY_FROM", "").strip())
    )


def notification_configured() -> bool:
    if _resend_configured():
        return True
    return bool(
        os.environ.get("SMTP_HOST", "").strip()
        and os.environ.get("SMTP_FROM", "").strip()
        and os.environ.get("CONTACT_NOTIFY_TO", "").strip()
    )


def _send_resend_notification(*, submission_id: int, name: str, organisation: str, email: str,
                              phone: str, service: str, message: str) -> None:
    api_key = os.environ["RESEND_API_KEY"].strip()
    recipient = os.environ["CONTACT_NOTIFY_TO"].strip()
    sender = (os.environ.get("CONTACT_FROM") or os.environ.get("CONTACT_NOTIFY_FROM") or "").strip()
    submitted_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    rows = [
        ("Submission ID", str(submission_id)),
        ("Name", name),
        ("Email", email),
        ("Phone", phone or "Not provided"),
        ("Organisation", organisation or "Not provided"),
        ("Service", service or "Not specified"),
        ("Time", submitted_at),
        ("Message", message),
    ]
    text = "\n".join(f"{label}: {value}" for label, value in rows)
    html_rows = "".join(
        f"<tr><th align=\"left\">{html.escape(label)}</th><td>{html.escape(value).replace(chr(10), '<br>')}</td></tr>"
        for label, value in rows
    )
    payload = json.dumps({
        "from": sender,
        "to": [recipient],
        "reply_to": email,
        "subject": f"New FCCE callback request #{submission_id}",
        "text": text,
        "html": f"<table>{html_rows}</table>",
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        method="POST",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            if response.status >= 300:
                raise EmailNotificationError("Resend rejected the callback notification")
    except (OSError, urllib.error.URLError, TimeoutError) as exc:
        raise EmailNotificationError("Resend could not deliver the callback notification") from exc


def send_submission_notification(*, submission_id: int, name: str, organisation: str, email: str,
                                 phone: str, address: str, city: str, country: str,
                                 service: str, message: str) -> None:
    if _resend_configured():
        _send_resend_notification(
            submission_id=submission_id, name=name, organisation=organisation, email=email,
            phone=phone, service=service, message=message,
        )
        return
    host = os.environ.get("SMTP_HOST", "").strip()
    recipient = os.environ.get("CONTACT_NOTIFY_TO", "").strip()
    sender = os.environ.get("SMTP_FROM", "").strip()
    username = os.environ.get("SMTP_USERNAME", "").strip()
    password = os.environ.get("SMTP_PASSWORD", "")
    if not host or not recipient or not sender:
        raise EmailConfigurationError("Set SMTP_HOST, SMTP_FROM, and CONTACT_NOTIFY_TO to enable notifications")
    if any("\r" in value or "\n" in value for value in (recipient, sender)):
        raise EmailConfigurationError("SMTP_FROM and CONTACT_NOTIFY_TO must each be a single email address")
    if bool(username) != bool(password):
        raise EmailConfigurationError("SMTP_USERNAME and SMTP_PASSWORD must both be set or both be empty")
    body = [f"Submission ID: {submission_id}", f"Name: {name}", f"Organisation: {organisation or 'Not provided'}",
            f"Email: {email}", f"Phone: {phone or 'Not provided'}", f"Address: {address or 'Not provided'}",
            f"City: {city or 'Not provided'}", f"Country: {country or 'Not provided'}",
            f"Service: {service or 'Not specified'}", "", "Project details:", message]
    mail = EmailMessage()
    mail["Subject"] = f"New FCCE callback request #{submission_id}"
    mail["From"] = sender
    mail["To"] = recipient
    mail["Reply-To"] = email
    mail.set_content("\n".join(body))
    try:
        port = int(os.environ.get("SMTP_PORT", "587"))
    except ValueError as exc:
        raise EmailConfigurationError("SMTP_PORT must be a valid port number") from exc
    if not 1 <= port <= 65535:
        raise EmailConfigurationError("SMTP_PORT must be between 1 and 65535")
    use_ssl = os.environ.get("SMTP_USE_SSL", "").lower() in ("1", "true", "yes") or port == 465
    try:
        if use_ssl:
            with smtplib.SMTP_SSL(host, port, timeout=15, context=ssl.create_default_context()) as server:
                if username:
                    server.login(username, password)
                server.send_message(mail)
        else:
            with smtplib.SMTP(host, port, timeout=15) as server:
                server.ehlo()
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
                if username:
                    server.login(username, password)
                server.send_message(mail)
    except (OSError, smtplib.SMTPException, ValueError) as exc:
        raise EmailNotificationError("SMTP rejected or could not deliver the callback notification") from exc
