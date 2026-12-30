from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_URL", raising=False)
    monkeypatch.delenv("FCCE_SITE_URL", raising=False)
    monkeypatch.setenv("FCCE_DB_PATH", str(tmp_path / "site.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_homepage_has_editorial_hero_featured_work_and_leadership(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Engineering a sustainable future for all" in response.text
    assert "Electrical power... energy... environment" in response.text
    assert 'fetchpriority="high"' in response.text
    assert 'data-hero-rotator' in response.text
    assert response.text.count("data-hero-slide") == 4
    assert "Energy &amp; power" in response.text
    assert "Renewable energy" in response.text
    assert response.text.count('class="featured-project reveal"') == 3
    assert response.text.count('class="leader-preview reveal"') == 2


def test_registration_wording_avoids_named_regulators(client):
    pages = ["/", "/about", "/services", "/projects", "/contact"]
    for path in pages:
        response = client.get(path)
        assert response.status_code == 200
        assert "NCIC" not in response.text
        assert "National Construction Industry Council" not in response.text
        assert "Registered with relevant regulatory bodies" in response.text
        assert "The future is green" not in response.text
        assert "greener future" not in response.text


def test_project_map_pins_named_places_and_lists_country_only_work(client):
    response = client.get("/projects")

    assert response.status_code == 200
    assert 'data-map-pin="sitolo"' in response.text
    assert "Likoma and Chizumulu Islands" in response.text
    assert "Recorded without a town" in response.text
    assert 'href="/projects/design-of-an-80-kw-solar-photovoltaic-microgrid-for-sitolo-village"' in response.text
    assert response.text.count('data-map-pin="') == 6


def test_project_portfolio_renders_all_projects_with_filter_accessibility(client):
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.text.count('class="project-card reveal') == 16
    assert response.text.count("project-card-featured") == 3
    assert 'data-filter="all" aria-pressed="true"' in response.text
    assert 'data-project-count aria-live="polite">16 projects' in response.text
    assert 'type="search" data-project-search' in response.text
    assert 'data-project-category aria-controls="project-results"' in response.text
    assert 'data-category="Solar microgrid"' in response.text
    assert 'data-no-projects hidden' in response.text
    assert 'href="/projects/design-of-an-80-kw-solar-photovoltaic-microgrid-for-sitolo-village"' in response.text


def test_project_profile_uses_catalogue_facts_and_is_in_sitemap(client):
    slug = "design-of-an-80-kw-solar-photovoltaic-microgrid-for-sitolo-village"
    response = client.get(f"/projects/{slug}")
    sitemap = client.get("/sitemap.xml")

    assert response.status_code == 200
    assert "Design of an 80 kW solar photovoltaic microgrid for Sitolo Village" in response.text
    assert "Community Energy Malawi" in response.text
    assert "Sitolo Village, Malawi" in response.text
    assert "Documented scope" in response.text
    assert "Environmental scoping study" in response.text
    assert "Illustrative image;" in response.text
    assert f"<loc>http://testserver/projects/{slug}</loc>" in sitemap.text
    assert client.get("/projects/not-a-real-project").status_code == 404


@pytest.mark.parametrize(
    ("slug", "scope_item"),
    [
        ("development-of-solar-power-plants-for-likoma-and-chizumulu-islands", "1 MW plant for Likoma Island"),
        ("development-of-a-10-mw-waste-to-energy-power-plant", "Support for Power Purchase Agreement negotiations"),
    ],
)
def test_featured_project_profiles_show_only_documented_scope(client, slug, scope_item):
    response = client.get(f"/projects/{slug}")

    assert response.status_code == 200
    assert scope_item in response.text


def test_callback_form_keeps_the_request_simple_and_accessible(client):
    response = client.get("/contact")

    assert response.status_code == 200
    assert 'id="form-status" role="status" aria-live="polite"' in response.text
    assert 'aria-describedby="message-hint"' in response.text
    assert not re.search(r'name="(?:address|city|country)"', response.text)
    assert response.text.count("data-form-step aria-labelledby=") == 2
    assert 'data-form-next hidden' in response.text
    assert 'data-form-submit' in response.text


def test_service_discussion_prefills_the_callback_service(client):
    service_response = client.get("/services/system-design")
    contact_response = client.get("/contact?service=system-design")

    assert 'href="/contact?service=system-design#callback"' in service_response.text
    assert '<option value="system-design" selected>System design</option>' in contact_response.text
