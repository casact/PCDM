"""Build small Sphinx sites in isolation and check the files served to readers."""

import json
import shutil
import subprocess
import sys
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pytest
import yaml
from sphinx.errors import ExtensionError
from sphinx.testing.util import SphinxTestApp

from docs._extensions import diagram, dictionary, notices, schema_exporter
from docs._extensions.schema_exporter import DOCS


@pytest.fixture
def src(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "_static/explorer").mkdir(parents=True)
    for module in (schema_exporter, dictionary, diagram, notices):
        monkeypatch.setattr(module, "DOCS", tmp_path)
    for name in ("domains.yaml", "definitions.yaml", "concepts.yaml"):
        shutil.copyfile(DOCS / name, tmp_path / name)
    return tmp_path


def build(src: Path, content: str, *, errors: bool = False) -> str:
    (src / "conf.py").write_text(
        "extensions = ['docs._extensions.diagram', 'docs._extensions.notices']\n"
        "exclude_patterns = ['_build', 'dictionary']\n"
        "html_static_path = ['_static']\n"
    )
    (src / "index.rst").write_text("Model\n=====\n\n" + content)
    warnings = StringIO()
    app = SphinxTestApp(buildername="dirhtml", srcdir=src, warning=warnings)
    try:
        app.build()
        if errors:
            return warnings.getvalue()
        assert warnings.getvalue() == ""
        return (app.outdir / "index.html").read_text()
    finally:
        app.cleanup()


def test_text_fallback_dictionary_and_downloads(src: Path) -> None:
    shutil.copy(DOCS / "conceptual-model-preview.png", src)
    html = build(
        src,
        ":diagram:`claim`\n\n"
        ".. pcdm-diagram::\n   :domain: conceptual\n   :static:\n\n"
        ".. pcdm-diagram::\n   :domain: conceptual\n\n"
        ".. pcdm-diagram::\n   :domain: claim\n   :height: 520\n",
    )
    assert 'href="model/claim/#claim"' in html
    assert 'src="_images/conceptual-model-preview.png"' in html
    assert "Expand a concept" in html
    assert "Browse the Claim tables" in html
    assert "--diagram-height:520px" in html
    assert "explorer/app.js" not in html
    assert "explorer/app.css" not in html
    page = (src / "dictionary/claim.rst").read_text()
    assert "Referenced by" in page
    assert "claim_coverage.claim_id" in page
    downloads = src / "_build/notices"
    assert "Sphinx" in (downloads / "third-party-notices.txt").read_text()
    with ZipFile(downloads / "pcdm-source.zip") as archive:
        for name in ("pcdm/py.typed", "pcdm/claim.py", "docs/frontend/src/Diagram.tsx"):
            assert archive.read(name) == (DOCS.parent / name).read_bytes()


def test_interactive_assets_and_rendered_preview(src: Path) -> None:
    assets = src / "_static/explorer"
    (src / "frontend/node_modules/vite").mkdir(parents=True)
    (assets / "app.css").touch()
    (assets / "app.js").touch()
    name, version = (notices.NOTICES / "elkjs.txt").read_text().splitlines()[0].split()
    manifest = [{"name": name, "version": version, "identifier": "EPL-2.0", "text": "License body"}]
    (assets / "licenses.json").write_text(json.dumps(manifest))
    fonts = assets.parent / "fonts"
    fonts.mkdir()
    (fonts / "example-LICENSE.txt").write_text("Example font terms")
    with (
        patch("shutil.which", return_value="/bin/node"),
        patch("subprocess.check_output", return_value="<svg id='preview'></svg>") as render,
    ):
        html = build(
            src,
            ".. pcdm-diagram::\n   :domain: conceptual\n   :static:\n\n"
            ".. pcdm-diagram::\n   :domain: claim\n",
        )
    assert render.call_args.args[0] == ["node", "preview.mjs"]
    assert json.loads(render.call_args.kwargs["input"])["version"] == "4f"
    assert "<svg id='preview'>" in html
    assert "explorer/app.css" in html
    assert "explorer/app.js" in html
    text = (src / "_build/notices/third-party-notices.txt").read_text()
    assert "License body" in text
    assert "Example font terms" in text


def test_invalid_directives_show_the_author_what_to_fix(src: Path) -> None:
    warnings = build(
        src,
        ".. pcdm-diagram::\n   :domain: invalid\n\n"
        ".. pcdm-diagram::\n   :domain: party\n   :static:\n",
        errors=True,
    )
    assert "Unknown subject area: invalid" in warnings
    assert "Static previews require the conceptual model" in warnings


def test_unknown_relationship_endpoint(src: Path) -> None:
    path = src / "concepts.yaml"
    model = yaml.safe_load(path.read_text())
    model["relationships"][0]["entities"][1] = "unknown"
    path.write_text(yaml.safe_dump(model))
    schema = schema_exporter.export_schema()
    with pytest.raises(ValueError, match="Unknown concept in relationship .*unknown"):
        diagram.conceptual_model(schema["tables"])


def test_missing_definitions_are_reported_and_resolved(src: Path) -> None:
    definitions = src / "definitions.yaml"
    definitions.write_text("")
    schema = schema_exporter.export_schema()
    dictionary.generate_pages(schema)
    report = src / "_build/missing-definitions.txt"
    assert "claim.claim_id" in report.read_text().splitlines()
    assert "Field definitions" not in (src / "dictionary/claim.rst").read_text()
    assert "None" not in (src / "dictionary/areas/claim.rst").read_text()
    shutil.copyfile(DOCS / "definitions.yaml", definitions)
    schema_exporter.export_schema()
    assert report.read_text() == ""
    with patch.object(Path, "write_text") as write:
        schema_exporter.export_schema()
        write.assert_not_called()


def test_incomplete_explorer_notices_block_publication(src: Path) -> None:
    assets = src / "_static/explorer"
    (assets / "app.js").touch()
    with pytest.raises(ExtensionError, match="Missing explorer notices"):
        list(notices.explorer_notices(assets))
    manifest = assets / "licenses.json"
    manifest.write_text("[]")
    with pytest.raises(ExtensionError, match="elkjs"):
        list(notices.explorer_notices(assets))
    name, version = (notices.NOTICES / "elkjs.txt").read_text().splitlines()[0].split()
    manifest.write_text(json.dumps([{"name": name, "version": version, "text": " "}]))
    with pytest.raises(ExtensionError, match="Missing license text for elkjs"):
        list(notices.explorer_notices(assets))


def test_missing_license_or_outdated_theme_notice_blocks_publication(src: Path) -> None:
    with patch.object(notices, "distribution") as dist:
        dist.return_value.files = None
        with pytest.raises(ExtensionError, match="Missing distribution license for Sphinx"):
            list(notices.site_notices())
    (src / "theme.txt").write_text("old theme")
    with (
        patch.object(notices, "NOTICES", src),
        pytest.raises(ExtensionError, match="Review theme.txt"),
    ):
        list(notices.site_notices())


def test_schema_export_command() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "docs._extensions.schema_exporter"],
        cwd=DOCS.parent,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "13 domains, 256 tables, 0 missing definitions" in result.stdout
    schema = json.loads((DOCS / "_static/explorer/schema.json").read_text())
    assert schema["tables"]["claim"]["domain"] == "claim"
