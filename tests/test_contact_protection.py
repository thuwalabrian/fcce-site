from __future__ import annotations

import json
import os
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import contact_store, email_notifier
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_URL", raising=False)
    monkeypatch.setenv("FCCE_DB_PATH", str(tmp_path / "contact.db"))
    monkeypatch.setenv("RATE_LIMIT_SECRET", "test-only-secret")
    monkeypatch.setattr(email_notifier, "send_submission_notification", lambda **kwargs: None)
    with TestClient(app) as test_client:
        yield test_client


def _payload(**overrides):
    values = {"name": "Test User", "email": "test@example.com", "message": "Project enquiry"}
    values.update(overrides)
    return values


def test_contact_request_is_persisted(client):
    response = client.post("/contact", data=_payload(), headers={"accept": "application/json"})
    assert response.status_code == 201
    assert contact_store.count_submissions() == 1


def test_honeypot_submission_is_rejected_without_persistence(client):
    response = client.post("/contact", data=_payload(website="spam"), headers={"accept": "application/json"})
    assert response.status_code == 422
    assert contact_store.count_submissions() == 0


def test_contact_submission_rate_limit_is_persistent_and_hashed(client, tmp_path):
    responses = [client.post("/contact", data=_payload(email=f"person{index}@example.com"),
                             headers={"accept": "application/json"}) for index in range(6)]
    assert [response.status_code for response in responses] == [201, 201, 201, 201, 201, 429]
    assert contact_store.count_submissions() == 5
    db = sqlite3.connect(tmp_path / "contact.db")
    try:
        stored_ip_hash, = db.execute("SELECT ip_hash FROM contact_rate_limits").fetchone()
        assert len(stored_ip_hash) == 64
        assert stored_ip_hash != "testclient"
    finally:
        db.close()


def test_smtp_configuration_error_is_explicit(monkeypatch):
    for key in ("SMTP_HOST", "SMTP_FROM", "CONTACT_NOTIFY_TO"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(email_notifier.EmailConfigurationError):
        email_notifier.send_submission_notification(
            submission_id=1, name="A", organisation="", email="a@example.com", phone="",
            address="", city="", country="", service="", message="Test")


@pytest.fixture
def postgres_client(monkeypatch):
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("PostgreSQL integration test requires DATABASE_URL")
    monkeypatch.setenv("RATE_LIMIT_SECRET", "ci-only-rate-limit-secret")
    monkeypatch.setattr(email_notifier, "send_submission_notification", lambda **kwargs: None)
    with TestClient(app) as test_client:
        yield test_client


def test_postgres_contact_submission_is_persisted(postgres_client):
    before = contact_store.count_submissions()
    response = postgres_client.post("/contact", data=_payload(email="postgres@example.com"),
                                    headers={"accept": "application/json"})
    assert response.status_code == 201
    assert contact_store.count_submissions() == before + 1


def test_submission_remains_saved_if_smtp_is_unconfigured(client, monkeypatch):
    def fail_notification(**kwargs):
        raise email_notifier.EmailConfigurationError("SMTP is not configured")
    monkeypatch.setattr(email_notifier, "send_submission_notification", fail_notification)
    response = client.post("/contact", data=_payload(), headers={"accept": "application/json"})
    assert response.status_code == 201
    assert contact_store.count_submissions() == 1


def test_smtp_notification_uses_tls_and_addresses_submission(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_FROM", "site@example.com")
    monkeypatch.setenv("CONTACT_NOTIFY_TO", "team@example.com")
    sent = []

    class FakeSMTP:
        def __init__(self, host, port, timeout):
            assert (host, port, timeout) == ("smtp.example.com", 587, 15)
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def ehlo(self):
            pass
        def starttls(self, context):
            assert context is not None
        def send_message(self, message):
            sent.append(message)

    monkeypatch.setattr(email_notifier.smtplib, "SMTP", FakeSMTP)
    email_notifier.send_submission_notification(
        submission_id=12, name="A Client", organisation="FCCE", email="client@example.com",
        phone="", address="", city="", country="", service="system-design", message="Solar design")
    assert len(sent) == 1
    assert sent[0]["To"] == "team@example.com"
    assert sent[0]["Reply-To"] == "client@example.com"
    assert "Solar design" in sent[0].get_content()


def test_resend_notification_escapes_html_and_sets_reply_to(monkeypatch):
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("CONTACT_FROM", "FCCE Website <website@fcceconsulting.mw>")
    monkeypatch.setenv("CONTACT_NOTIFY_TO", "info@fcceconsulting.mw")
    captured = {}

    class FakeResponse:
        status = 200
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["body"] = request.data.decode("utf-8")
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(email_notifier.urllib.request, "urlopen", fake_urlopen)
    email_notifier.send_submission_notification(
        submission_id=4, name="Ada <script>", organisation="FCCE", email="ada@example.com",
        phone="123", address="", city="", country="", service="design", message="Need <b>help</b>",
    )
    assert captured["url"] == "https://api.resend.com/emails"
    assert '"reply_to": "ada@example.com"' in captured["body"]
    payload = json.loads(captured["body"])
    assert "Ada &lt;script&gt;" in payload["html"]
    assert "Need &lt;b&gt;help&lt;/b&gt;" in payload["html"]
    assert "<script>" not in payload["html"]
