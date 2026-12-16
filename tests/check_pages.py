"""Validate the dirhtml artifact and exercise it at the GitHub Pages project path."""

import json
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import unquote, urljoin, urlsplit

from playwright.sync_api import expect, sync_playwright


SITE = Path(__file__).resolve().parents[1] / "docs/_build/dirhtml"
PREFIX = "/pcdm/"
PUBLIC_URL = "https://casact.github.io" + PREFIX


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = set()
        self.ids = set()
        self.domain = None
        self.canonical = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.add(attrs[key])
        if "data-domain" in attrs:
            self.domain = attrs["data-domain"]
            for key in ("data-pages", "data-entries"):
                self.links.update(json.loads(attrs[key]).values())


def check_links():
    tables = json.loads((SITE / "_static/explorer/schema.json").read_text())["tables"]
    pages = {
        path.relative_to(SITE).parent.as_posix(): Page(path)
        for path in SITE.rglob("index.html")
    }
    errors = []
    count = 0
    for name, page in pages.items():
        base = urljoin(PUBLIC_URL, name + "/")
        if page.canonical != base:
            errors.append(f"{name} has canonical URL {page.canonical}, expected {base}")
        for link in page.links:
            # The CAS logo points to the separate organization site.
            if link == "https://casact.github.io/":
                continue
            url = urlsplit(urljoin(base, link))
            if url.netloc != "casact.github.io":
                continue
            count += 1
            path = unquote(url.path)
            target = path.removeprefix(PREFIX).rstrip("/") or "."
            if not path.startswith(PREFIX) or (target not in pages and not (SITE / target).is_file()):
                errors.append(f"{name} has a broken link to {link}")
                continue
            fragment = unquote(url.fragment)
            if target in pages and fragment and fragment not in pages[target].ids:
                # The explorer resolves table fragments after loading the schema.
                if fragment not in tables or tables[fragment]["domain"] != pages[target].domain:
                    errors.append(f"{name} has a broken fragment in {link}")
    for name, table in tables.items():
        entry = pages[f"dictionary/{name}"]
        if not any(link.endswith(f"/model/{table['domain']}/#{name}") for link in entry.links):
            errors.append(f"{name} is missing its diagram link")
    if errors:
        raise AssertionError(f"{len(errors)} broken links\n" + "\n".join(errors[:10]))
    print(f"Checked {len(pages)} pages, {count} internal links and {len(tables)} diagram links.")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_request(self, code, size=None):
        if int(code) >= 400:
            super().log_request(code, size)


def check_layouts(page):
    selector = page.get_by_role("combobox", name="Layout", exact=True)
    expect(selector.locator("option")).to_have_text(["Relationships", "Grid", "By category"])

    def switch(layout):
        selector.select_option(layout)
        page.locator(f'.pcdm-canvas[data-layout="{layout}"][data-transitioning="false"]').wait_for()

    switch("category")
    regions = page.locator(".pcdm-regions")
    expect(regions).to_have_css("opacity", "1")
    expect(regions.locator("polygon")).to_have_count(6)
    assert regions.locator("polygon").evaluate_all(
        "areas => areas.every(area => { const opacity = +getComputedStyle(area).opacity; return opacity > 0 && opacity < 1; })"
    )
    # Card offsets and SVG points are both in the unscaled model coordinates.
    outside = page.locator(".pcdm-concept").evaluate_all("""cards => cards.filter(card => {
        const area = document.querySelector(`.pcdm-regions [data-kind="${card.dataset.kind}"] polygon`);
        const x = card.offsetLeft, y = card.offsetTop;
        return !area || [x, x + card.offsetWidth].some(left =>
            [y, y + card.offsetHeight].some(top => !area.isPointInFill(new DOMPoint(left, top))));
    }).map(card => card.textContent)""")
    if outside:
        raise AssertionError(f"Concepts outside their category regions: {outside}")
    card = page.locator('a.pcdm-concept[href="#concept-party"]')
    origin = card.evaluate("el => el.offsetLeft")
    card.press("Shift+ArrowRight")
    expect(card).to_have_css("left", f"{origin + 10}px")
    switch("grid")
    expect(regions).to_have_css("opacity", "0")
    reset = page.get_by_role("button", name="Reset layout")
    expect(reset).to_be_enabled()
    reset.click()
    switch("category")
    expect(card).to_have_css("left", f"{origin + 10}px")
    reset.click()
    expect(card).to_have_css("left", f"{origin}px")
    switch("relationships")


def check_navigation(root):
    errors = []

    def check_response(response):
        if response.status >= 400:
            errors.append(f"{response.status} {response.url}")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", check_response)
        page.goto(root.rstrip("/"))
        expect(page).to_have_url(root)
        expect(page.locator(".pcdm-preview .pcdm-concept").first).to_be_visible()
        expect(page.locator(".pcdm-preview a")).to_have_count(0)
        page.get_by_role("button", name="Dark mode").click()
        page.locator(".pcdm-tile").get_by_text("Data model", exact=True).click()
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        expect(page.locator('aside[aria-label="Concept details"]')).to_be_visible()
        details = page.locator('aside[aria-label="Relationship details"]')
        page.locator('a[href="#relationship-policy-claim"] text').click()
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        expect(details.locator(".pcdm-count")).to_have_text(["Zero or one per Claim", "Zero or more per Policy"])
        check_layouts(page)
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        details.get_by_role("link", name="Claim", exact=True).click()
        expect(page).to_have_url(root + "model/#concept-claim")
        page.go_back()
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        page.get_by_role("link", name="Event — Activity").click()
        expect(details).to_contain_text("An event can lead to several activities.")
        page.get_by_role("link", name="Agreement subtypes").press("Enter")
        expect(details.locator(".pcdm-field small")).to_have_text(["Supertype", "Subtype", "Subtype"])
        details.get_by_role("link", name="All concepts").click()
        expect(page.locator('aside[aria-label="Concept details"] strong')).to_contain_text("Version")
        page.locator("#subject-areas").get_by_role("link", name="Claim", exact=True).click()
        expect(page.locator(".pcdm-card.active")).to_be_visible()
        page.locator(".pcdm-field a", has_text="policy_coverage_detail.policy_coverage_detail_id").click()
        policy = root + "model/policy/#policy_coverage_detail"
        expect(page).to_have_url(policy)
        expect(page.locator(".pcdm-card.active a")).to_have_text("policy_coverage_detail")
        page.get_by_role("link", name="Open dictionary entry").click()
        expect(page).to_have_url(root + "dictionary/policy_coverage_detail/")
        page.get_by_role("link", name="View in Policy diagram").click()
        expect(page).to_have_url(policy)
        page.locator(".pcdm-toolbar select").select_option("policy")
        expect(page).to_have_url(root + "model/policy/#policy")
        page.reload()
        expect(page.locator(".pcdm-card.active a")).to_have_text("policy")

        # Let Sphinx fetch the result summaries before navigating away.
        page.goto(root + "search/?q=policy_coverage_detail", wait_until="networkidle")
        results = page.locator("#search-results")
        results.get_by_role("link", name="policy_coverage_detail", exact=True).click()
        expect(page).to_have_url(root + "dictionary/policy_coverage_detail/")

        plain = browser.new_page(java_script_enabled=False)
        plain.on("response", check_response)
        plain.goto(root + "model/claim/")
        plain.locator(".pcdm-diagram a").click()
        expect(plain).to_have_url(root + "dictionary/areas/claim/")
        browser.close()
    if errors:
        raise AssertionError(errors)
    print("Checked diagram navigation, dictionary search, theme persistence and the text fallback.")


if __name__ == "__main__":
    check_links()
    with TemporaryDirectory() as folder:
        (Path(folder) / PREFIX.strip("/")).symlink_to(SITE, target_is_directory=True)
        handler = partial(QuietHandler, directory=folder)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                check_navigation(f"http://127.0.0.1:{server.server_port}{PREFIX}")
            finally:
                server.shutdown()
