from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from app.site_content import DELIVERABLES, PROJECT_CATALOGUE, SERVICE_REDIRECTS, SERVICES

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://fcce-site.pages.dev"


def _build(dist: Path) -> None:
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_static.py"), "--dist", str(dist), "--site-url", SITE_URL],
        check=True,
        cwd=ROOT,
    )


def test_static_build_writes_pages_assets_and_redirects(tmp_path):
    dist = tmp_path / "dist"
    _build(dist)

    expected = [
        dist / "index.html",
        dist / "about.html",
        dist / "services.html",
        dist / "projects.html",
        dist / "contact.html",
        dist / "404.html",
        dist / "sitemap.xml",
        dist / "robots.txt",
        dist / "_redirects",
        dist / "static" / "css" / "styles.css",
        dist / "static" / "js" / "main.js",
        dist / "static" / "img" / "favicon.png",
    ]
    expected.extend(dist / "services" / f"{service['slug']}.html" for service in SERVICES)
    expected.extend(dist / "projects" / f"{project['slug']}.html" for project in PROJECT_CATALOGUE)
    missing = [str(path.relative_to(dist)) for path in expected if not path.is_file()]
    assert missing == []

    home = (dist / "index.html").read_text(encoding="utf-8")
    contact = (dist / "contact.html").read_text(encoding="utf-8")
    about = (dist / "about.html").read_text(encoding="utf-8")
    nav_order = ["Home", "Services", "Projects", "About", "Contact us"]
    for page in (home, about, contact, (dist / "services.html").read_text(encoding="utf-8"), (dist / "projects.html").read_text(encoding="utf-8")):
        header_nav = page.split('class="nav-list"', 1)[1].split("</ul>", 1)[0]
        footer_nav = page.split('class="footer-links"', 1)[1].split("</ul>", 1)[0]
        site_nav = page.split('id="site-nav"', 1)[1].split("</nav>", 1)[0]
        assert [label.strip() for label in re.findall(r">\s*([^<]+?)\s*</a>", header_nav)] == nav_order
        assert [label.strip() for label in re.findall(r">\s*([^<]+?)\s*</a>", footer_nav)] == nav_order
        assert "Start a project" not in site_nav
        assert 'nav-cta' in header_nav
        assert "Contact us" in header_nav
    sitemap = (dist / "sitemap.xml").read_text(encoding="utf-8")
    robots = (dist / "robots.txt").read_text(encoding="utf-8")
    redirects = (dist / "_redirects").read_text(encoding="utf-8")
    not_found = (dist / "404.html").read_text(encoding="utf-8")

    assert 'data-hero-rotator' in home
    assert "Electric Power. Energy. Environment." in home
    assert "Electrical power... energy... environment" not in home
    assert "Across Africa" not in home
    assert "across Africa" not in home
    assert "Wherever our clients work" in home
    assert '"areaServed"' not in home
    assert "founded by Eng. Mr. Fredrick Munthali and Eng. Dr. Collen Zalengera" in about
    assert "Founded by principal engineers." in about
    assert "led by" not in about.lower()
    assert home.count("data-hero-slide") == 4
    assert "/static/css/styles.css?v=" in home
    assert "/static/js/main.js?v=" in home
    script = (dist / "static" / "js" / "main.js").read_text(encoding="utf-8")
    assert "reducedMotion ? 8000 : 3000" in script
    assert "5000" not in script
    assert "5600" not in script
    assert 'document.addEventListener("visibilitychange"' in script
    assert f'rel="canonical" href="{SITE_URL}/"' in home
    assert f'rel="canonical" href="{SITE_URL}/about"' in about
    assert 'action="/contact"' in contact
    assert 'method="post"' in contact
    assert "https://www.google.com/maps?q=-13.865918,33.760748" in contact
    assert "Open in Google Maps" in contact
    assert "+265 992 770 811" in contact
    assert "Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi" in contact
    assert "https://fcceconsultingmw.com" not in contact
    assert "https://fcceconsultingmw.com" not in home
    assert "Based at Area 25 Sector 4, Ufulu Street, Lilongwe, Malawi. Call, email, WhatsApp us" not in contact
    assert "contact-hero-facts" not in contact
    assert "contact-hero-facts" not in (dist / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert '"streetAddress": "Area 25 Sector 4, Ufulu Street"' in contact
    assert '"streetAddress": "Area 25 Sector 4, Ufulu Street"' in home
    assert SITE_URL in sitemap
    assert f"{SITE_URL}/services/{SERVICES[0]['slug']}" in sitemap
    assert f"Sitemap: {SITE_URL}/sitemap.xml" in robots
    assert "We couldn’t find" in not_found
    assert "/about/ /about 301" in redirects
    for old_slug, new_slug in SERVICE_REDIRECTS.items():
        assert f"/services/{old_slug} /services/{new_slug} 301" in redirects

    assert (dist / "static" / "css" / "styles.css").is_file()
    assert "/static/css/styles.css?v=" in about


def test_built_html_does_not_reference_old_contact_details(tmp_path):
    dist = tmp_path / "dist"
    _build(dist)
    banned = (
        "888 107 134",
        "888107134",
        "Plot No. 43/793",
        "Area 43",
        "P.O. Box 31208",
        "Crisis Nursery Road",
        "Chimaliro",
        "Mzuzu",
    )
    offenders = []
    for path in dist.rglob("*"):
        if path.suffix.lower() not in {".html", ".xml", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        hits = [item for item in banned if item in text]
        if hits:
            offenders.append(f"{path.relative_to(dist)}: {', '.join(hits)}")
    assert offenders == []


def test_built_services_pages_keep_every_service(tmp_path):
    dist = tmp_path / "dist"
    _build(dist)
    listing = (dist / "services.html").read_text(encoding="utf-8")
    detail_pages = sorted((dist / "services").glob("*.html"))

    assert len(SERVICES) == 16
    assert listing.count('class="compact-card service-summary reveal') == 16
    assert "service-summary-list" in listing
    assert "compact-grid" in listing
    assert "Tangible outputs you can act on." in listing
    assert listing.count('class="compact-card reveal"') == len(DELIVERABLES)
    for item in DELIVERABLES:
        assert item in listing
    styles = (dist / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert ".compact-grid" in styles
    assert "grid-template-columns: repeat(2, minmax(0, 1fr));" in styles
    assert ".compact-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }" in styles
    assert ".compact-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }" in styles
    assert "Featured service" in listing
    assert "esia-feature" not in listing
    assert "data-service-filter" not in listing
    assert "service-groups" not in listing
    assert len(detail_pages) == 16
    for service in SERVICES:
        assert service["title"] in listing
        assert service["body"] in listing
        assert f'href="/services/{service["slug"]}"' in listing
        detail = (dist / "services" / f"{service['slug']}.html").read_text(encoding="utf-8")
        assert service["title"] in detail
        assert service["detail"] in detail


def test_built_projects_pages_have_no_location_map(tmp_path):
    dist = tmp_path / "dist"
    _build(dist)
    remnants = (
        "project-map",
        "data-map-pin",
        "data-map-sheet",
        "data-map-jump",
        "map-board",
        "africa-overview",
        "Named places in the record",
        "Recorded without a town",
    )
    offenders = []
    for path in [dist / "projects.html", *sorted((dist / "projects").glob("*.html"))]:
        text = path.read_text(encoding="utf-8")
        hits = [item for item in remnants if item in text]
        if hits:
            offenders.append(f"{path.relative_to(dist)}: {', '.join(hits)}")
    assert offenders == []
    projects = (dist / "projects.html").read_text(encoding="utf-8")
    assert projects.count('class="project-card reveal') == 16
    assert "data-filter=" not in projects
    assert "projects-hero-card" not in projects
    assert "Previous projects" in projects
    assert "project-image" not in projects
    assert "project-profile-image" not in projects
    for path in sorted((dist / "projects").glob("*.html")):
        detail = path.read_text(encoding="utf-8")
        assert "project-profile-image" not in detail
        assert "Illustrative image;" not in detail


def test_custom_domain_build_uses_configured_identity(tmp_path, monkeypatch):
    dist = tmp_path / "dist-custom"
    monkeypatch.setenv("SITE_URL", "https://fcceconsulting.mw")
    monkeypatch.setenv("CONTACT_EMAIL", "info@fcceconsulting.mw")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_static.py"), "--dist", str(dist)],
        check=True,
        cwd=ROOT,
    )
    home = (dist / "index.html").read_text(encoding="utf-8")
    sitemap = (dist / "sitemap.xml").read_text(encoding="utf-8")
    robots = (dist / "robots.txt").read_text(encoding="utf-8")
    assert 'rel="canonical" href="https://fcceconsulting.mw/"' in home
    assert "https://fcceconsulting.mw/sitemap.xml" in robots
    assert "<loc>https://fcceconsulting.mw/</loc>" in sitemap
    assert "mailto:info@fcceconsulting.mw" in home
    offenders = []
    for path in dist.rglob("*"):
        if path.suffix.lower() not in {".html", ".xml", ".txt", ".js"}:
            continue
        text = path.read_text(encoding="utf-8")
        if "fcce-site.pages.dev" in text or "https://fcceconsultingmw.com" in text:
            offenders.append(str(path.relative_to(dist)))
    assert offenders == []


def test_built_html_does_not_reference_onrender(tmp_path):
    dist = tmp_path / "dist"
    _build(dist)
    offenders = []
    for path in dist.rglob("*"):
        if path.suffix.lower() not in {".html", ".xml", ".txt"}:
            continue
        if "onrender.com" in path.read_text(encoding="utf-8"):
            offenders.append(str(path.relative_to(dist)))
    assert offenders == []
