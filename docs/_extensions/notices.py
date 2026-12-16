"""Collect notices and corresponding first-party source for the Pages artifact."""

import json
from collections.abc import Iterator
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sphinx.application import Sphinx
from sphinx.errors import ExtensionError

DOCS = Path(__file__).resolve().parents[1]
ROOT = DOCS.parent
NOTICES = DOCS / "_notices"


def explorer_notices(assets: Path) -> Iterator[str]:
    """Use the modules actually bundled by Vite, including transitive imports."""
    if not (assets / "app.js").exists():
        return  # The text-only documentation does not require a JS build.
    manifest = assets / "licenses.json"
    if not manifest.exists():
        raise ExtensionError("Missing explorer notices. Run npm run build --prefix docs/frontend.")
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    elk = (NOTICES / "elkjs.txt").read_text(encoding="utf-8")
    versions = {entry["name"]: entry["version"] for entry in entries}
    if elk.splitlines()[0] != f"elkjs {versions.get('elkjs')}":
        raise ExtensionError("Check the elkjs notices and source links against the new worker.")
    yield elk
    for entry in entries:
        if not entry.get("text", "").strip():
            raise ExtensionError(f"Missing license text for {entry['name']}")
        yield f"{entry['name']} {entry['version']} ({entry['identifier']})\n\n{entry['text']}"


def site_notices() -> Iterator[str]:
    yield from explorer_notices(DOCS / "_static/explorer")
    theme = (NOTICES / "theme.txt").read_text(encoding="utf-8")
    for package in ("Sphinx", "pydata-sphinx-theme", "Pygments"):
        dist = distribution(package)
        if package == "pydata-sphinx-theme" and not theme.startswith(
            f"PyData Sphinx Theme {dist.version} "
        ):
            raise ExtensionError(
                "Review theme.txt against the installed theme's browser dependencies."
            )
        license_file = next(
            (
                f
                for f in dist.files or ()
                if f.name in ("LICENSE.rst", "LICENSE") and ".dist-info/" in str(f)
            ),
            None,
        )
        if license_file is None:
            raise ExtensionError(f"Missing distribution license for {package}")
        yield f"{package} {dist.version}\n\n{license_file.read_text(encoding='utf-8')}"
    yield theme
    for font in sorted((DOCS / "_static/fonts").glob("*-LICENSE.txt")):
        yield f"{font.stem}\n\n{font.read_text(encoding='utf-8')}"


def write_source(destination: Path) -> None:
    """Ship the inputs for the explorer and schema, even on untagged builds."""
    patterns = (
        "LICENSE",
        "README.md",
        "pyproject.toml",
        "uv.lock",
        ".python-version",
        "pcdm/*.py",
        "pcdm/py.typed",
        "typings/**/*.pyi",
        "DISTRIBUTION.md",
        "docs/_notices/*.txt",
        "docs/licenses.rst",
        "docs/_extensions/*.py",
        "docs/*.yaml",
        "docs/_static/*.js",
        "docs/_static/*.css",
        "docs/frontend/package.json",
        "docs/frontend/package-lock.json",
        "docs/frontend/preview.mjs",
        "docs/frontend/tsconfig.json",
        "docs/frontend/vite.config.ts",
        "docs/frontend/src/*.ts",
        "docs/frontend/src/*.tsx",
        "docs/frontend/src/*.css",
    )
    with ZipFile(destination, "w") as archive:
        for pattern in patterns:
            for path in sorted(ROOT.glob(pattern)):
                # Stable member times keep unchanged builds byte-identical.
                name = path.relative_to(ROOT).as_posix()
                archive.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)


def prepare(app: Sphinx) -> None:
    output = DOCS / "_build/notices"
    output.mkdir(parents=True, exist_ok=True)
    text = ("\n\n" + "=" * 72 + "\n\n").join(site_notices())
    (output / "third-party-notices.txt").write_text(text, encoding="utf-8")
    write_source(output / "pcdm-source.zip")


def setup(app: Sphinx) -> dict[str, bool]:
    app.connect("builder-inited", prepare)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
