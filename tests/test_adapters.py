"""Exercise schema validation and driver behavior without remote databases."""

from contextlib import chdir, closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest
import sqlalchemy as sa
from sqlalchemy.engine import make_url

from pcdm import drivers
from pcdm.ddl import Statement, compile_schema
from pcdm.deploy import deploy
from pcdm.targets import ConfigurationError


@pytest.mark.parametrize("target", ("clickhouse", "databricks", "h2"))
def test_new_column_types_require_an_explicit_mapping(target: str) -> None:
    metadata = sa.MetaData()
    sa.Table(
        "sample",
        metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("payload", sa.LargeBinary),
    )
    with (
        patch("pcdm.ddl.load_metadata", return_value=metadata),
        pytest.raises(TypeError, match=r"sample\.payload"),
    ):
        compile_schema(target)


def test_rejects_unexpected_foreign_key_cycles() -> None:
    metadata = sa.MetaData()
    for child, parent in (("first", "second"), ("second", "first")):
        sa.Table(
            child,
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("other", sa.Integer, sa.ForeignKey(f"{parent}.id")),
        )
    with (
        patch("pcdm.ddl.load_metadata", return_value=metadata),
        pytest.raises(ValueError, match="Unexpected circular dependency on (first|second)"),
    ):
        compile_schema("postgresql")


def test_firebird_preserves_required_fields() -> None:
    metadata = sa.MetaData()
    sa.Table(
        "sample",
        metadata,
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("quantity", sa.Integer, nullable=False),
    )
    with patch("pcdm.ddl.load_metadata", return_value=metadata):
        statements, omitted = compile_schema("firebird")
    assert not omitted
    assert '"QUANTITY" INTEGER NOT NULL' in statements[0].sql


@pytest.mark.parametrize("url", ("libsql://host/db", "duckdb://", "libsql:///test.db?option=value"))
def test_embedded_targets_reject_remote_urls(url: str) -> None:
    with pytest.raises(ValueError, match="local database file"):
        deploy(url)


def test_failed_ddl_rolls_back_the_entire_transaction(tmp_path: Path) -> None:
    duckdb = pytest.importorskip("duckdb", reason="Install the duckdb extra")

    statements = [
        Statement("sample", "CREATE TABLE sample (id INTEGER)"),
        Statement("duplicate", "CREATE TABLE sample (id INTEGER)"),
    ]
    path = str(tmp_path / "rollback.duckdb")
    with (
        patch("pcdm.deploy.compile_schema", return_value=(statements, [])),
        pytest.raises(duckdb.CatalogException),
    ):
        deploy(sa.URL.create("duckdb", database=path))
    with closing(duckdb.connect(path)) as db:
        assert db.execute("SHOW TABLES").fetchall() == []


def test_firebird_skips_existing_padded_catalog_names() -> None:
    pytest.importorskip("firebirdsql", reason="Install the firebird extra")
    with patch("firebirdsql.connect") as connect:
        db = connect.return_value
        cursor = db.cursor.return_value
        cursor.fetchall.return_value = [("CLAIM   ",)]
        deploy("firebird://reader@host/book")
        connect.assert_called_once_with(user="reader", host="host", database="book", charset="UTF8")
        calls = [entry.args[0] for entry in cursor.execute.call_args_list]
        assert "RDB$RELATIONS" in calls[0]
        assert len(calls[1:]) == 255
        assert not any(sql.startswith('CREATE TABLE "CLAIM" (') for sql in calls)
        assert any(sql.startswith('CREATE TABLE "CLAIM_COVERAGE" (') for sql in calls)
        db.commit.assert_called_once_with()
        cursor.close.assert_called_once_with()
        db.close.assert_called_once_with()


def test_failed_sqlalchemy_execution_disposes_the_engine() -> None:
    with patch("sqlalchemy.create_engine") as create_engine:
        engine = create_engine.return_value
        transaction = engine.begin.return_value
        connection = transaction.__enter__.return_value
        connection.exec_driver_sql.side_effect = RuntimeError("write failed")
        with pytest.raises(RuntimeError, match="write failed"):
            deploy("sqlite://")
        connection.exec_driver_sql.assert_called_once()
        assert transaction.__exit__.call_args.args[0] is RuntimeError
        engine.dispose.assert_called_once_with()


def test_jdbc_startup_and_driver_selection(subtests: pytest.Subtests) -> None:
    pytest.importorskip("jpype", reason="Install the jdbc extra")
    with (
        patch("jpype.isJVMStarted", side_effect=[False, True]),
        patch("jpype.startJVM") as start,
        patch("jpype.JClass") as load,
        patch("jpype.dbapi2.connect") as connect,
    ):
        for target, driver, suffix in (
            ("h2", "org.h2.Driver", ""),
            ("hsqldb", "org.hsqldb.jdbc.JDBCDriver", ";shutdown=true"),
        ):
            with subtests.test(target=target):
                drivers.connect(target, make_url(f"{target}:///book"))
                load.assert_called_with(driver)
                connect.assert_called_with(
                    f"jdbc:{target}:file:{Path('book').resolve()}{suffix}",
                    driver=driver,
                    driver_args={"user": "SA", "password": ""},
                )
        start.assert_called_once_with()


def test_jdbc_path_and_classpath_errors() -> None:
    pytest.importorskip("jpype", reason="Install the jdbc extra")
    with (
        TemporaryDirectory(prefix="parent;") as folder,
        chdir(folder),
        pytest.raises(ConfigurationError, match="semicolons"),
    ):
        drivers.connect("h2", make_url("h2:///book"))
    with (
        patch("jpype.isJVMStarted", return_value=True),
        patch("jpype.JClass", side_effect=TypeError),
        pytest.raises(ConfigurationError, match="h2 JDBC jar to CLASSPATH"),
    ):
        drivers.connect("h2", make_url("h2:///book"))


@pytest.mark.parametrize("query", ("option=x", "tls=yes", "schema=a&schema=b"))
def test_monetdb_rejects_unrecognized_options_before_connecting(query: str) -> None:
    pytest.importorskip("pymonetdb", reason="Install the monetdb extra")
    with patch("pymonetdb.connect") as connect:
        with pytest.raises(ConfigurationError, match="MonetDB"):
            drivers.connect("monetdb", make_url(f"monetdb://host/book?{query}"))
        connect.assert_not_called()


def test_unknown_driver_has_no_fallback() -> None:
    with pytest.raises(ValueError, match="Missing driver for unknown"):
        drivers.connect("unknown", make_url("unknown://"))
