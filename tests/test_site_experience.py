from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.site_content import DELIVERABLES, SERVICES


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_URL", raising=False)
    monkeypatch.delenv("FCCE_SITE_URL", raising=False)
    monkeypatch.setenv("FCCE_DB_PATH", str(tmp_path / "site.db"))
    with TestClient(app) as test_client:
        yield test_client


NAV_ORDER = ["Home", "Services", "Projects", "About", "Contact us"]


def _nav_labels(html: str, marker: str) -> list[str]:
    block = html.split(marker, 1)[1].split("</ul>", 1)[0]
    return re.findall(r">\s*([^<]+?)\s*</a>", block)


def test_site_navigation_uses_the_requested_order(client):
    for path in ("/", "/about", "/services", "/projects", "/contact"):
        page = client.get(path)
        assert page.status_code == 200
        header_nav = page.text.split('id="site-nav"', 1)[1].split("</nav>", 1)[0]
        assert _nav_labels(page.text, 'class="nav-list"') == NAV_ORDER
        assert _nav_labels(page.text, 'class="footer-links"') == NAV_ORDER
        assert ">Contact<" not in header_nav
        assert "Start a project" not in header_nav
        assert 'class="nav-link btn btn-primary nav-cta' in header_nav
        assert header_nav.count("Contact us") == 1
    contact = client.get("/contact")
    contact_nav = contact.text.split('id="site-nav"', 1)[1].split("</nav>", 1)[0]
    assert 'class="nav-link btn btn-primary nav-cta is-active"' in contact_nav
    assert 'aria-current="page"' in contact_nav
    assert "Start a project" in client.get("/").text


def test_homepage_has_editorial_hero_and_services(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Engineering a sustainable future for all" in response.text
    assert "Wherever our clients work" in response.text
    assert "Across Africa" not in response.text
    assert "across Africa" not in response.text
    assert "Electric Power. Energy. Environment." in response.text
    assert "Electrical power... energy... environment" not in response.text
    for path in ("/", "/about", "/services", "/projects", "/contact"):
        page = client.get(path)
        assert page.status_code == 200
        assert "Electric Power. Energy. Environment." in page.text
        assert 'class="header-tagline"' in page.text
        assert "Electric Power" in page.text
        assert ">Energy<" in page.text
        assert "Environment" in page.text
    assert 'fetchpriority="high"' in response.text
    assert 'data-hero-rotator' in response.text
    assert response.text.count("data-hero-slide") == 4
    assert response.text.count('src="/static/img/media/hero/') == 4
    assert "Planning &amp; assessment" in response.text
    assert "ESIA" in response.text
    assert "Start a project" in response.text
    assert "Call +265 992 770 811" in response.text
    assert 'href="tel:+265992770811"' in response.text
    assert "888 107 134" not in response.text
    assert "/static/css/styles.css?v=" in response.text
    assert "/static/js/main.js?v=" in response.text
    script = client.get("/static/js/main.js")
    styles = client.get("/static/css/styles.css")
    assert ".compact-grid" in styles.text
    assert ".compact-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }" in styles.text
    assert ".compact-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }" in styles.text
    assert script.status_code == 200
    assert "reducedMotion ? 8000 : 3000" in script.text
    assert "5000" not in script.text
    assert "5600" not in script.text
    assert 'document.addEventListener("visibilitychange"' in script.text
    assert "transition: opacity 0.9s" in styles.text
    assert "Planning, ESIA, design and delivery." not in response.text
    assert "Have a project in mind?" not in response.text
    assert "Established in Malawi" not in response.text
    assert "Years combined expertise" not in response.text
    assert "FCCE focuses on" not in response.text
    assert "Registered practice" not in response.text
    assert "A registered consulting firm with an international outlook." not in response.text
    assert "Engineering that moves essential projects forward." not in response.text
    assert "Technical leadership behind the advice." not in response.text
    assert 'class="featured-project reveal"' not in response.text
    assert 'class="leader-preview reveal"' not in response.text


def test_site_copy_does_not_limit_the_firm_to_africa(client):
    home = client.get("/")
    about = client.get("/about")
    services = client.get("/services")
    service = client.get("/services/design-development")
    projects = client.get("/projects")

    assert "across Africa" not in home.text
    assert "Across Africa" not in home.text
    assert "across Africa" not in about.text
    assert "wherever our clients work" in about.text
    assert "across Malawi and the region" not in services.text
    assert "wherever our clients work" in services.text
    assert '"areaServed"' not in home.text
    assert '"areaServed"' not in service.text
    assert "A track record across" in projects.text
    assert "Malawi and Southern Africa." in projects.text
    assert "Practical Action Southern Africa" in projects.text


def test_about_page_says_founded_by_not_led_by(client):
    about = client.get("/about")

    assert about.status_code == 200
    assert "partnership company founded by Eng. Mr. Fredrick Munthali and Eng. Dr. Collen Zalengera" in about.text
    assert "Founded by principal engineers." in about.text
    assert "led by" not in about.text.lower()
    assert "Eng. Fredrick Munthali" in about.text
    assert "Eng. Dr. Collen Zalengera" in about.text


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


def test_projects_page_lists_work_without_a_location_map(client):
    response = client.get("/projects")

    assert response.status_code == 200
    assert "data-map-pin" not in response.text
    assert "project-map" not in response.text
    assert "Named places in the record" not in response.text
    assert "Recorded without a town" not in response.text
    assert 'href="/projects/design-of-an-80-kw-solar-photovoltaic-microgrid-for-sitolo-village"' in response.text
    assert response.text.count('class="project-card reveal') == 16
    assert "project-image" not in response.text
    catalogue = response.text.split('id="project-results"', 1)[1].split("</section>", 1)[0]
    assert "<img" not in catalogue


def test_project_portfolio_renders_all_projects_without_filter_chrome(client):
    response = client.get("/projects")

    assert response.status_code == 200
    assert response.text.count('class="project-card reveal') == 16
    assert response.text.count("project-card-featured") == 3
    assert "data-filter=" not in response.text
    assert "data-project-search" not in response.text
    assert "data-project-category" not in response.text
    assert "projects-hero-card" not in response.text
    assert 'data-category="Solar microgrid"' in response.text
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
    assert "Illustrative image;" not in response.text
    assert "project-profile-image" not in response.text
    assert "project-image" not in response.text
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


def test_contact_page_shows_map_and_single_phone_number(client):
    response = client.get("/contact")
    homepage = client.get("/")

    assert response.status_code == 200
    assert "Our location" in response.text
    assert "Our offices" not in response.text
    assert "<title>Contact us | FC Consulting Engineers</title>" in response.text
    assert 'class="eyebrow reveal">Contact us</p>' in response.text
    assert 'Get in <span class="accent">touch.</span>' in response.text
    assert "Let’s talk about" not in response.text
    assert "Based at Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi. Call, email, WhatsApp us" not in response.text
    assert "contact-hero-facts" not in response.text
    contact_main = response.text.split("<main", 1)[1].split("</main>", 1)[0]
    assert contact_main.count('href="tel:+265992770811"') == 1
    assert contact_main.count('href="https://wa.me/265992770811"') == 1
    assert contact_main.count('href="mailto:info@fcceconsultingmw.com"') == 1
    assert contact_main.count("Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi") == 2
    assert "Find FC Consulting Engineers in Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi." in contact_main
    assert 'title="Map of FC Consulting Engineers at Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi"' in contact_main
    assert 'src="https://www.google.com/maps?q=-13.865918,33.760748&amp;z=16&amp;output=embed"' in response.text
    assert 'loading="lazy"' in response.text
    assert 'title="Map of FC Consulting Engineers at Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi"' in response.text
    assert 'referrerpolicy="no-referrer-when-downgrade"' in response.text
    assert 'href="https://maps.app.goo.gl/GD1DAmowbcDApueGA"' in response.text
    assert "Open in Google Maps" in response.text
    assert "+265 992 770 811" in response.text
    assert 'href="tel:+265992770811"' in response.text
    assert 'href="https://wa.me/265992770811"' in response.text
    assert "Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi" in response.text
    assert '"streetAddress": "Area 25 Sector 4, Ufulu Street"' in response.text
    assert '"addressLocality": "Lilongwe"' in response.text
    homepage_footer = homepage.text
    assert "Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi" in homepage_footer
    assert "https://fcceconsultingmw.com" not in response.text
    assert "https://fcceconsultingmw.com" not in homepage.text
    assert "Webmail" not in homepage.text
    for page in (response.text, homepage.text):
        assert "888 107 134" not in page
        assert "888107134" not in page
        assert "Plot No. 43/793" not in page
        assert "Area 43" not in page
        assert "Crisis Nursery Road" not in page
        assert "Mzuzu" not in page
        assert "PostalAddress" in page
        assert "31208" not in page
    assert '"latitude": -13.865918' in response.text
    assert '"longitude": 33.760748' in response.text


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
    service_response = client.get("/services/design-development")
    contact_response = client.get("/contact?service=design-development")

    assert 'href="/contact?service=design-development#callback"' in service_response.text
    assert '<option value="design-development" selected>Design development</option>' in contact_response.text


def test_services_catalogue_uses_summaries_esia_and_detail_pages(client):
    listing = client.get("/services")
    homepage = client.get("/")
    esia = client.get("/services/environmental-social-impact-assessment")
    redirected = client.get("/services/environmental-assessments", follow_redirects=False)
    sitemap = client.get("/sitemap.xml")

    assert listing.status_code == 200
    assert len(SERVICES) == 16
    assert listing.text.count('class="compact-card service-summary reveal') == 16
    assert "Tangible outputs you can act on." in listing.text
    assert 'class="compact-grid deliverable-list"' in listing.text
    assert listing.text.count('class="compact-card reveal"') == len(DELIVERABLES)
    for item in DELIVERABLES:
        assert item in listing.text
    detail = client.get("/services/design-development")
    assert "Tangible outputs you can act on." not in detail.text
    assert "<h3>Deliverables</h3>" in detail.text
    assert "esia-feature" not in listing.text
    assert "data-service-filter" not in listing.text
    assert "service-groups" not in listing.text
    for service in SERVICES:
        assert service["title"] in listing.text
        assert service["body"] in listing.text
        assert f'href="/services/{service["slug"]}"' in listing.text
        detail = client.get(f"/services/{service['slug']}")
        assert detail.status_code == 200
        assert service["detail"] in detail.text
    assert "Environmental and Social Impact Assessment (ESIA)" in listing.text
    assert "Featured service" in listing.text
    assert "Planning studies, investigations and assessments" in listing.text
    assert "prosecution" not in listing.text.lower()
    assert "Fatsani" not in listing.text
    assert 'href="/services"' in homepage.text
    assert 'data-hero-card' in homepage.text
    assert esia.status_code == 200
    assert "developing project briefs and submitting them to the environmental regulatory authority" in esia.text
    assert "Terms of Reference" in esia.text
    assert "Typical stages" in esia.text
    assert "Deliverables" in esia.text
    assert redirected.status_code == 301
    assert redirected.headers["location"] == "/services/environmental-social-impact-assessment"
    assert "<loc>http://testserver/services/environmental-social-impact-assessment</loc>" in sitemap.text
    assert client.get("/services/not-a-real-service").status_code == 404


def test_inner_page_heroes_use_subtle_themed_backgrounds(client):
    from app.site_content import PAGE_HERO_IMAGES, SERVICES

    pages = {
        "/services": PAGE_HERO_IMAGES["services"],
        "/projects": PAGE_HERO_IMAGES["projects"],
        "/about": PAGE_HERO_IMAGES["about"],
        "/missing-page": PAGE_HERO_IMAGES["not_found"],
    }
    for path, image in pages.items():
        response = client.get(path)
        assert response.status_code in {200, 404}
        assert f'class="page-hero-bg" src="{image}"' in response.text
        assert 'fetchpriority="high"' in response.text

    contact = client.get("/contact")
    assert contact.status_code == 200
    assert "page-hero-bg" not in contact.text
    assert "contact-dusk-lines.webp" not in contact.text

    esia = client.get("/services/environmental-social-impact-assessment")
    design = client.get("/services/design-development")
    planning = client.get("/services/planning-studies")
    project = client.get("/projects/" + client.get("/projects").text.split('href="/projects/', 1)[1].split('"', 1)[0])
    assert PAGE_HERO_IMAGES["environment"] in esia.text
    assert PAGE_HERO_IMAGES["energy"] in design.text
    assert PAGE_HERO_IMAGES["power"] in planning.text
    assert PAGE_HERO_IMAGES["projects"] in project.text
    assert {service["hero_image"] for service in SERVICES} <= set(PAGE_HERO_IMAGES.values())
