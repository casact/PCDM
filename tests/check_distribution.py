"""Inspect the release files produced by uv build without installing or publishing them."""

import argparse
import json
import tarfile
import tomllib
from email.parser import BytesParser
from pathlib import Path
from typing import TypedDict
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
LICENSE_FILES = ("LICENSE", "DISTRIBUTION.md")


Project = TypedDict(
    "Project",
    {
        "name": str,
        "version": str,
        "dependencies": list[str],
        "optional-dependencies": dict[str, list[str]],
    },
)


def check_metadata(data: bytes, project: Project) -> None:
    metadata = BytesParser().parsebytes(data)
    assert metadata["Name"] == "pcdm"
    assert metadata["Version"] == project["version"]
    assert metadata["License-Expression"] == "MPL-2.0"
    assert sorted(metadata.get_all("License-File", [])) == sorted(LICENSE_FILES)
    requirements = metadata.get_all("Requires-Dist", [])
    assert [req.casefold() for req in requirements if ";" not in req] == [
        req.casefold() for req in project["dependencies"]
    ]
    assert set(metadata.get_all("Provides-Extra", [])) == set(project["optional-dependencies"])
    assert all("extra ==" in req for req in requirements if ";" in req)


def check_artifacts(directory: Path, project: Project) -> None:
    notices = {name: (ROOT / name).read_bytes() for name in LICENSE_FILES}
    assert notices["LICENSE"].startswith(b"Mozilla Public License Version 2.0")
    package = f"pcdm-{project['version']}"
    sources = {p.relative_to(ROOT).as_posix() for p in (ROOT / "pcdm").glob("*.py")}
    sources.add("pcdm/py.typed")
    with ZipFile(directory / f"{package}-py3-none-any.whl") as wheel:
        info = f"{package}.dist-info"
        for name, content in notices.items():
            assert wheel.read(f"{info}/licenses/{name}") == content
        check_metadata(wheel.read(f"{info}/METADATA"), project)
        code = {
            f.filename
            for f in wheel.infolist()
            if not f.is_dir() and not f.filename.startswith(info + "/")
        }
        assert code == sources, code ^ sources
        for name in code:
            assert wheel.read(name) == (ROOT / name).read_bytes(), name

    with tarfile.open(directory / f"{package}.tar.gz") as source:
        for name, content in notices.items():
            notice = source.extractfile(f"{package}/{name}")
            assert notice is not None and notice.read() == content
        metadata = source.extractfile(f"{package}/PKG-INFO")
        assert metadata is not None
        check_metadata(metadata.read(), project)
        files = {f.name.removeprefix(package + "/") for f in source if f.isfile()}
        expected = sources | {*LICENSE_FILES, "PKG-INFO", "README.md", "pyproject.toml"}
        assert files == expected, files ^ expected
    print(
        f"Verified {package} wheel and source archive, MPL-2.0 text, distribution guide "
        "and separate optional drivers."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-pypi", action="store_true", help="Check version availability before release"
    )
    args = parser.parse_args()
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    version = project["version"]
    check_artifacts(ROOT / "dist", project)
    if args.check_pypi:
        with urlopen("https://pypi.org/pypi/pcdm/json", timeout=15) as response:
            if version in json.load(response)["releases"]:
                raise SystemExit(f"PCDM {version} is already on PyPI. Choose a new version.")
        print(f"PCDM {version} is unused on PyPI.")
