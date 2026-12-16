"""CLI behavior, including failures that must never expose connection secrets."""

import os
import sqlite3
import subprocess
import sys
from contextlib import closing, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy.exc import NoSuchModuleError

from pcdm.deploy import main
from pcdm.targets import ConfigurationError


def invoke(*args: str, url: str = "", status: int = 0) -> str:
    output = StringIO()
    with (
        patch.object(sys, "argv", ["pcdm-deploy", *args]),
        patch.dict(os.environ, PCDM_DATABASE_URL=url),
        redirect_stderr(output),
        redirect_stdout(output),
    ):
        if status:
            with pytest.raises(SystemExit) as error:
                main()
            assert error.value.code == status
        else:
            main()
    return output.getvalue()


def test_server_target_requires_url() -> None:
    message = invoke("--apply", "--target", "postgresql", status=2)
    assert "PCDM_DATABASE_URL" in message


@pytest.mark.parametrize("args", ((), ("--target", "sqlite")))
def test_apply_from_environment(tmp_path: Path, args: tuple[str, ...]) -> None:
    path = tmp_path / "claims.db"
    subprocess.run(
        [sys.executable, "-m", "pcdm.deploy", "--apply", *args],
        env={**os.environ, "PCDM_DATABASE_URL": f"sqlite:///{path}"},
        check=True,
    )
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT count(*) FROM claim").fetchone() == (0,)


def test_sqlite_target_rejects_server_url() -> None:
    message = invoke("--apply", "--target", "sqlite", url="postgresql://host/db", status=2)
    assert "Check PCDM_DATABASE_URL" in message


@pytest.mark.parametrize("mode", (("--list",), ("--ddl", "mysql")))
def test_target_requires_apply(mode: tuple[str, ...]) -> None:
    message = invoke(*mode, "--target", "mariadb", status=2)
    assert "--target requires --apply" in message


def test_target_is_forwarded_on_apply() -> None:
    with patch("pcdm.deploy.deploy") as deploy:
        invoke("--apply", "--target", "mariadb", url="mysql://host/db")
        deploy.assert_called_once_with("mysql://host/db", target="mariadb")


@pytest.mark.parametrize("url", ("private-value", "unknown://user:private-value@host/db"))
def test_malformed_or_incompatible_url_is_redacted(url: str) -> None:
    message = invoke("--apply", url=url, status=2)
    assert "Check PCDM_DATABASE_URL" in message
    assert "private-value" not in message


def test_configuration_guidance() -> None:
    with patch("pcdm.deploy.deploy", side_effect=ConfigurationError("Select a catalog.")):
        message = invoke("--apply", url="databricks://host", status=2)
        assert "Select a catalog." in message


@pytest.mark.parametrize(
    "target, hint",
    (
        ("mssql", "SQL Server ODBC driver"),
        ("fabric", "odbc extra"),
        ("db2", "odbc extra"),
        ("redshift", "odbc extra"),
        ("postgresql", "uv sync --extra postgresql"),
        ("sqlite", "Database driver unavailable"),
    ),
)
def test_driver_installation_guidance(target: str, hint: str) -> None:
    failure = NoSuchModuleError if target == "sqlite" else ImportError
    with patch("pcdm.deploy.deploy", side_effect=failure("private-value")):
        message = invoke("--apply", url=f"{target}://host", status=2)
    assert hint in message
    assert "private-value" not in message


def test_unavailable_preview_dialect() -> None:
    with patch("pcdm.deploy.ddl", side_effect=NoSuchModuleError()):
        message = invoke("--ddl", "snowflake", status=2)
        assert "uv sync --extra snowflake" in message
