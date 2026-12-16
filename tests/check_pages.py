"""Validate the dirhtml artifact and exercise it at the GitHub Pages project path."""

import argparse
import json
import re
import sqlite3
import subprocess
from contextlib import closing
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

from playwright.sync_api import Page as BrowserPage
from playwright.sync_api import Response, expect, sync_playwright

from pcdm.ddl import ddl

SITE = Path(__file__).resolve().parents[1] / "docs/_build/dirhtml"
PREFIX = "/pcdm/"
PUBLIC_URL = "https://casact.github.io" + PREFIX


class Page(HTMLParser):
    def __init__(self, path: Path) -> None:
        super().__init__()
        self.links: set[str] = set()
        self.ids: set[str] = set()
        self.domain: str | None = None
        self.canonical: str | None = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value for key, value in attrs if value is not None}
        if "id" in values:
            self.ids.add(values["id"])
        if values.get("rel") == "canonical":
            self.canonical = values["href"]
        for key in ("href", "src"):
            if values.get(key):
                self.links.add(values[key])
        if "data-domain" in values:
            self.domain = values["data-domain"]
            for key in ("data-pages", "data-entries"):
                self.links.update(json.loads(values[key]).values())


def check_links() -> None:
    tables = json.loads((SITE / "_static/explorer/schema.json").read_text())["tables"]
    pages = {
        path.relative_to(SITE).parent.as_posix(): Page(path) for path in SITE.rglob("index.html")
    }
    errors: list[str] = []
    count = 0
    for name, page in pages.items():
        base = urljoin(PUBLIC_URL, name + "/")
        if not any(urljoin(base, href) == PUBLIC_URL + "licenses/" for href in page.links):
            errors.append(f"{name} has no link to the licenses page")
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
            if not path.startswith(PREFIX) or (
                target not in pages and not (SITE / target).is_file()
            ):
                errors.append(f"{name} has a broken link to {link}")
                continue
            fragment = unquote(url.fragment)
            # The explorer resolves table fragments after loading the schema.
            if (
                target in pages
                and fragment
                and fragment not in pages[target].ids
                and (fragment not in tables or tables[fragment]["domain"] != pages[target].domain)
            ):
                errors.append(f"{name} has a broken fragment in {link}")
    for name, table in tables.items():
        entry = pages[f"dictionary/{name}"]
        if not any(link.endswith(f"/model/{table['domain']}/#{name}") for link in entry.links):
            errors.append(f"{name} is missing its diagram link")
    if errors:
        raise AssertionError(f"{len(errors)} broken links\n" + "\n".join(errors[:10]))
    print(f"Checked {len(pages)} pages, {count} internal links and {len(tables)} diagram links.")


def check_sql_examples() -> None:
    schema = SITE / "_static/explorer/schema.json"
    queries = json.loads(
        subprocess.check_output(
            ["node", "examples.mjs", schema],
            cwd=SITE.parents[1] / "frontend",
        )
    )
    # Two examples per table and per direction of each relationship.
    # The geographic location self-reference has just one possible focus.
    assert len(queries) == 2 * (256 + 2 * 303 - 1)
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(ddl("sqlite"))
        db.execute("INSERT INTO claim (claim_id) VALUES (1), (2)")
        db.execute("INSERT INTO claim_coverage (claim_id) VALUES (1), (1)")
        db.execute("PRAGMA query_only = ON")
        claim_counts = None
        for query in queries:
            try:
                rows = db.execute(query).fetchall()
            except sqlite3.Error as error:
                raise AssertionError(f"Invalid explorer example\n{query}") from error
            if all(
                part in query
                for part in ("FROM claim AS a", "LEFT JOIN claim_coverage AS b", "AS matches")
            ):
                claim_counts = rows
        assert claim_counts == [(1, 2), (2, 0)], claim_counts
    print(f"Executed {len(queries)} explorer SQL examples against SQLite.")


def check_notices() -> None:
    root = Path(__file__).resolve().parents[1]
    page = Page(SITE / "licenses/index.html")
    downloads = {
        Path(link).name: (SITE / "licenses" / link) for link in page.links if "_downloads/" in link
    }
    assert downloads["LICENSE"].read_bytes() == (root / "LICENSE").read_bytes()
    with ZipFile(downloads["pcdm-source.zip"]) as archive:
        assert archive.testzip() is None
        for name in (
            "LICENSE",
            "docs/frontend/package-lock.json",
            "docs/frontend/src/Diagram.tsx",
            "docs/frontend/vite.config.ts",
            "pcdm/schema.py",
        ):
            assert archive.read(name) == (root / name).read_bytes(), name
    text = downloads["third-party-notices.txt"].read_text(encoding="utf-8")
    explorer = SITE / "_static/explorer"
    entries = json.loads((explorer / "licenses.json").read_text(encoding="utf-8"))
    assert {"react", "elkjs", "@xyflow/react", "d3-ease"} <= {p["name"] for p in entries}
    for entry in entries:
        assert entry["text"] and entry["text"] in text, entry["name"]
    for marker in (
        "Kiel University",
        "github.com/kieler/elkjs/tree/",
        "github.com/eclipse-elk/elk/tree/",
        "Sphinx team",
        "PyData Sphinx Theme",
        "Font Awesome Free",
        "Bootstrap",
        "@popperjs/core",
        "© 2023 Adobe",
        "Reserved Font Name",
        "Montserrat Project Authors",
    ):
        assert marker.lower() in text.lower(), marker
    assert "MPL-2.0" in (explorer / "app.js").read_text(encoding="utf-8")
    print(f"Checked {len(entries)} explorer license texts, site notices and source downloads.")


def render_preview(root: str) -> None:
    """Refresh the documentation fallback from the site's own renderer."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=2)
        page.goto(root)
        preview = page.locator(".pcdm-preview")
        expect(preview.locator(".pcdm-concept").first).to_be_visible()
        page.evaluate("document.fonts.ready")
        preview.screenshot(
            path=SITE.parents[1] / "conceptual-model-preview.png", animations="disabled"
        )
        browser.close()


class QuietHandler(SimpleHTTPRequestHandler):
    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        if str(code).isdigit() and int(code) >= 400:
            super().log_request(code, size)


def check_layouts(page: BrowserPage) -> None:
    selector = page.get_by_role("combobox", name="Layout", exact=True)
    expect(selector.locator("option")).to_have_text(["Relationships", "Grid", "By category"])

    def switch(layout: str) -> None:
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


def check_table_navigation(page: BrowserPage) -> None:
    active = page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")
    claim = page.locator('.react-flow__node[data-id="claim"]')
    folder = page.locator('.react-flow__node[data-id="claim_folder"]')
    occurrence = page.locator('.react-flow__node[data-id="occurrence"]')
    edge = page.locator('.react-flow__edge[data-id^="claim.occurrence_id->"]')
    expect(active).to_have_text("claim_coverage")
    expect(claim).to_be_in_viewport()
    expect(claim).not_to_have_class(re.compile("pcdm-distant"))
    expect(folder).to_have_class(re.compile("pcdm-distant"))
    expect(occurrence).to_have_class(re.compile("pcdm-distant"))
    expect(edge).to_have_class(re.compile("pcdm-distant"))
    edge.press("Enter")
    expect(occurrence).not_to_have_class(re.compile("pcdm-distant"))
    views = page.get_by_role("group", name="Side panel view")
    views.get_by_role("button", name="SQL").click()
    query = page.locator(".pcdm-query pre").first
    expect(query).to_contain_text("FROM claim AS a")
    expect(query).to_contain_text("LEFT JOIN occurrence AS b")
    views.get_by_role("button", name="Fields").click()
    edge.press("Escape")
    expect(occurrence).to_have_class(re.compile("pcdm-distant"))
    row = folder.locator(".pcdm-row").first
    origin = folder.evaluate("node => node.style.transform")
    row.hover()
    box = row.bounding_box()
    assert box is not None
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] / 2 + 24, box["y"] + box["height"] / 2, steps=6)
    page.mouse.up()
    position = folder.evaluate("node => node.style.transform")
    assert position != origin
    expect(active).to_have_text("claim_coverage")
    row.click()
    expect(active).to_have_text("claim_folder")
    expect(page.locator(".pcdm-toolbar select")).to_have_value("claim_folder")
    expect(page.locator(".pcdm-tables aside strong")).to_have_text("claim_folder")
    expect(folder).not_to_have_class(re.compile("pcdm-distant"))
    assert folder.evaluate("node => node.style.transform") == position
    claim.locator("header small").click()
    expect(active).to_have_text("claim")
    expect(occurrence).not_to_have_class(re.compile("pcdm-distant"))
    expect(edge).not_to_have_class(re.compile("pcdm-distant"))
    page.go_back()
    expect(active).to_have_text("claim_folder")
    page.go_back()
    expect(active).to_have_text("claim_coverage")


def check_table_transitions(page: BrowserPage, root: str) -> None:
    # "claim" is both a table and a page heading. Activating the card must
    # leave the document in place, even when the diagram is scrolled up.
    explorer = page.locator(".pcdm-explorer")
    explorer.evaluate("el => el.scrollIntoView({behavior: 'instant'})")

    def explorer_top() -> float:
        box = explorer.bounding_box()
        assert box is not None
        return box["y"]

    top = explorer_top()
    original = explorer.element_handle()
    assert original is not None
    active = page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")

    def check_focus(table: str) -> None:
        expect(active).to_have_text(table)
        expect(page.locator(".pcdm-layer")).to_have_count(1)
        assert original.evaluate("el => el.isConnected")
        assert abs(explorer_top() - top) < 2

    page.locator('.pcdm-card a[href="#claim"]').click()
    check_focus("claim")
    page.locator('.react-flow__node[data-id="policy_coverage_detail"] .pcdm-row').first.click()
    check_focus("policy_coverage_detail")
    expect(page).to_have_url(root + "model/policy/#policy_coverage_detail")
    expect(page.locator(".bd-breadcrumbs .active")).to_have_text("Policy")
    expect(page.locator("article h1")).to_contain_text("Policy")
    expect(page.get_by_role("link", name="Open dictionary entry")).to_have_attribute(
        "href", "../../dictionary/policy_coverage_detail/"
    )
    page.go_back()
    check_focus("claim")
    page.go_forward()
    check_focus("policy_coverage_detail")
    page.locator('.pcdm-card a[href$="#claim_coverage"]').click()
    check_focus("claim_coverage")


def check_related_areas(page: BrowserPage, root: str) -> None:
    trigger = page.get_by_role("button", name="Related areas")
    menu = page.get_by_role("navigation", name="Related subject areas")
    trigger.click()
    expect(menu.locator("b")).to_have_text(
        ["Policy", "Assessment", "Insurable Object", "Money", "Party"]
    )
    menu.get_by_role("link", name="Policy policy_coverage_detail").press("Escape")
    expect(trigger).to_be_focused()
    expect(menu).not_to_be_visible()
    trigger.press("Enter")
    menu.get_by_role("link", name="Policy policy_coverage_detail").click()
    expect(page).to_have_url(root + "model/policy/#policy_coverage_detail")
    expect(page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")).to_have_text(
        "policy_coverage_detail"
    )
    trigger.click()
    menu.get_by_role("link", name="Claim claim_coverage").click()
    expect(page).to_have_url(root + "model/claim/#claim_coverage")
    trigger.click()
    menu.locator("summary", has_text="Money").click()
    menu.get_by_role("link", name="claim_payment").click()
    expect(page).to_have_url(root + "model/money/#claim_payment")
    expect(page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")).to_have_text(
        "claim_payment"
    )
    page.go_back()
    expect(page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")).to_have_text(
        "claim_coverage"
    )


def check_navigation(root: str) -> None:
    errors: list[str] = []

    def check_response(response: Response) -> None:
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
        page.get_by_role("link", name="Licenses", exact=True).click()
        expect(page).to_have_url(root + "licenses/")
        expect(page.get_by_role("link", name="Download third-party notices")).to_be_visible()
        page.goto(root)
        page.get_by_role("button", name="Dark mode").click()
        page.locator(".pcdm-tile").get_by_text("Data model", exact=True).click()
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        expect(page.locator('aside[aria-label="Concept details"]')).to_be_visible()
        details = page.locator('aside[aria-label="Relationship details"]')
        page.locator('a[href="#relationship-policy-claim"] text').click()
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        expect(details.locator(".pcdm-count")).to_have_text(
            ["Zero or one per Claim", "Zero or more per Policy"]
        )
        check_layouts(page)
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        details.get_by_role("link", name="Claim", exact=True).click()
        expect(page).to_have_url(root + "model/#concept-claim")
        page.go_back()
        expect(details.locator("strong")).to_have_text("Policy — Claim")
        page.get_by_role("link", name="Event — Activity").click()
        expect(details).to_contain_text("An event can lead to several activities.")
        page.get_by_role("link", name="Agreement subtypes").press("Enter")
        expect(details.locator(".pcdm-field small")).to_have_text(
            ["Supertype", "Subtype", "Subtype"]
        )
        details.get_by_role("link", name="All concepts").click()
        expect(page.locator('aside[aria-label="Concept details"] strong')).to_contain_text(
            "Version"
        )
        page.locator("#subject-areas").get_by_role("link", name="Claim", exact=True).click()
        expect(page.locator(".pcdm-card.active")).to_be_visible()
        check_table_navigation(page)
        check_table_transitions(page, root)
        check_related_areas(page, root)
        expect(page.locator(".pcdm-layer")).to_have_count(1)
        views = page.get_by_role("group", name="Side panel view")
        fields = views.get_by_role("button", name="Fields")
        sql = views.get_by_role("button", name="SQL")
        expect(fields).to_have_attribute("aria-pressed", "true")
        sql.click()
        queries = page.locator(".pcdm-query pre")
        expect(queries.first).to_contain_text("FROM claim_coverage")
        expect(queries.nth(1)).to_contain_text("GROUP BY claim_id")
        edge = page.locator('.react-flow__edge[data-id*="->policy_coverage_detail."]')
        edge.click()
        expect(sql).to_have_attribute("aria-pressed", "true")
        expect(queries.first).to_contain_text("LEFT JOIN policy_coverage_detail AS b")
        expect(queries.nth(1)).to_contain_text("GROUP BY a.claim_coverage_id")
        fields.click()
        expect(queries).to_have_count(0)
        expect(details.locator(".pcdm-field a")).to_have_text(
            [
                "claim_coverage.policy_coverage_detail_id",
                "policy_coverage_detail.policy_coverage_detail_id",
            ]
        )
        details.get_by_role("button", name="Back to claim_coverage").click()
        edge.press("Enter")
        expect(details).to_be_visible()
        edge.press("Escape")
        expect(page.locator('aside[aria-label="Table details"]')).to_be_visible()
        page.locator(
            ".pcdm-field a", has_text="policy_coverage_detail.policy_coverage_detail_id"
        ).click()
        policy = root + "model/policy/#policy_coverage_detail"
        expect(page).to_have_url(policy)
        expect(page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")).to_have_text(
            "policy_coverage_detail"
        )
        page.get_by_role("link", name="Open dictionary entry").click()
        expect(page).to_have_url(root + "dictionary/policy_coverage_detail/")
        page.get_by_role("link", name="View in Policy diagram").click()
        expect(page).to_have_url(policy)
        sql.click()
        expect(queries.first).to_contain_text("FROM policy_coverage_detail")
        page.locator(".pcdm-toolbar select").select_option("policy")
        expect(page).to_have_url(root + "model/policy/#policy")
        expect(queries.first).to_contain_text("ORDER BY policy_id")
        page.reload()
        expect(page.locator(".pcdm-layer:not([inert]) .pcdm-card.active a")).to_have_text("policy")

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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--render-preview", action="store_true", help="Regenerate docs/conceptual-model-preview.png"
    )
    args = parser.parse_args()
    check_links()
    check_sql_examples()
    check_notices()
    with TemporaryDirectory() as folder:
        (Path(folder) / PREFIX.strip("/")).symlink_to(SITE, target_is_directory=True)
        handler = partial(QuietHandler, directory=folder)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                root = f"http://127.0.0.1:{server.server_port}{PREFIX}"
                if args.render_preview:
                    render_preview(root)
                check_navigation(root)
            finally:
                server.shutdown()
