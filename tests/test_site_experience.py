from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_URL", raising=False)
    monkeypatch.setenv("FCCE_DB_PATH", str(tmp_path / "site.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_homepage_has_editorial_hero_featured_work_and_leadership(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Engineering a <span class=\"accent\">greener future</span> for Malawi." in response.text
    assert 'fetchpriority="high"' in response.text
    assert response.text.count('class="featured-project reveal"') == 3
    assert response.text.count('class="leader-preview reveal"') == 2


def test_project_portfolio_renders_all_projects_with_filter_accessibility(client):
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.text.count('class="project-card reveal') == 16
    assert response.text.count("project-card-featured") == 3
    assert 'data-filter="all" aria-pressed="true"' in response.text
    assert 'data-project-count aria-live="polite">16 projects' in response.text


def test_callback_form_keeps_the_request_simple_and_accessible(client):
    response = client.get("/contact")

    assert response.status_code == 200
    assert 'id="form-status" role="status" aria-live="polite"' in response.text
    assert 'aria-describedby="message-hint"' in response.text
    assert not re.search(r'name="(?:address|city|country)"', response.text)
