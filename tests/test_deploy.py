"""Deployment checks. Snowflake compilation never connects to an account."""

import os
import re
import sqlite3
import subprocess
import sys
from contextlib import closing, redirect_stderr
from importlib.util import find_spec
from io import StringIO
from pathlib import Path
from types import ModuleType
from typing import assert_type, get_args, get_origin, get_type_hints
from unittest.mock import patch
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session

from pcdm.deploy import ddl, deploy, plan
from pcdm.schema import load_metadata
from pcdm.targets import TARGETS, resolve

ROOT = Path(__file__).resolve().parents[1]
LOGICAL_ONLY = {
    "party_relationship_role.party_id -> party_relationship.party_id",
    "party_relationship_role.related_party_id -> party_relationship.related_party_id",
    "party_relationship_role.relationship_begin_date -> party_relationship.begin_date",
    "party_relationship_role.relationship_type_code -> party_relationship.relationship_type_code",
    "policy.agreement_id -> reinsurance_agreement.agreement_id",
    "policy_coverage_detail.coverage_part_code -> policy_coverage_part.coverage_part_code",
}


def test_typed_mappings(subtests: pytest.Subtests) -> None:
    metadata = load_metadata()
    from pcdm.base import Base
    from pcdm.claim import ClaimCoverage
    from pcdm.party import Claim

    Base.registry.configure()
    models = {m.class_.__name__: m.class_ for m in Base.registry.mappers}
    assert len(models) == len(metadata.tables)
    for mapper in Base.registry.mappers:
        model = mapper.class_
        with subtests.test(model=model.__name__):
            assert isinstance(repr(model()), str)
            hints = get_type_hints(model, localns=models)
            for attr in mapper.attrs:
                assert get_origin(hints[attr.key]) is Mapped, attr.key
            for column in mapper.columns:
                value = column.type.python_type
                expected = value | None if column.nullable else value
                assert get_args(hints[column.key]) == (expected,), column.key
            for relation in mapper.relationships:
                target = relation.mapper.class_
                expected = list[target] if relation.uselist else target | None
                assert get_args(hints[relation.key]) == (expected,), relation.key

    claim = Claim(claim_id=1)
    coverage = ClaimCoverage()
    assert_type(claim.claim_id, int)
    assert_type(claim.claim_description, str | None)
    assert_type(claim.claim_coverage, list[ClaimCoverage])
    assert_type(coverage.claim, Claim | None)
    coverage.claim = claim
    assert coverage in claim.claim_coverage


def test_orm_relationships_survive_a_round_trip(request: pytest.FixtureRequest) -> None:
    engine = sa.create_engine("sqlite://")
    request.addfinalizer(engine.dispose)
    load_metadata().create_all(engine)
    from pcdm.account import Policy
    from pcdm.claim import ClaimCoverage
    from pcdm.party import Claim, GeographicLocation
    from pcdm.policy import PolicyCoverageDetail

    with Session(engine) as session:
        detail = PolicyCoverageDetail(policy=Policy(policy_id=42))
        claim = Claim(claim_id=1)
        claim.claim_coverage.append(ClaimCoverage(policy_coverage_detail=detail))
        parent = GeographicLocation(geographic_location_id=10)
        child = GeographicLocation(geographic_location_id=11, geographic_location_parent=parent)
        session.add_all([claim, child])
        session.commit()

    with Session(engine) as session:
        saved = session.get_one(Claim, 1)
        (link,) = saved.claim_coverage
        assert link.claim is saved
        coverage = link.policy_coverage_detail
        assert coverage is not None
        assert coverage.policy is session.get_one(Policy, 42)
        assert coverage.claim_coverage == [link]
        location = session.get_one(GeographicLocation, 11)
        region = session.get_one(GeographicLocation, 10)
        assert location.geographic_location_parent is region
        assert region.geographic_location_parent_u == [location]


def test_all_foreign_key_types_match(subtests: pytest.Subtests) -> None:
    metadata = load_metadata()
    for table in metadata.tables.values():
        for fk in table.foreign_keys:
            with subtests.test(column=str(fk.parent), target=str(fk.column)):
                assert str(fk.parent.type) == str(fk.column.type)


def test_portable_ddl_preserves_model() -> None:
    for target in ("postgresql", "snowflake", "mssql"):
        statements, omitted = plan(target)
        assert sorted(omitted) == sorted(LOGICAL_ONLY)
        assert len(statements) == 256
        created = set()
        for statement in statements:
            table = statement.element
            for fk in table.foreign_keys:
                if f"{fk.parent} -> {fk.column}" not in LOGICAL_ONLY:
                    assert fk.column.table.name in created | {table.name}
            created.add(table.name)
    assert ddl("sqlite").count("FOREIGN KEY") == 303


def check_preview(target: str) -> str:
    with patch("sqlalchemy.create_engine", side_effect=AssertionError("unexpected connection")):
        sql = ddl(target)
    assert sql.count("CREATE TABLE IF NOT EXISTS") == 256
    assert sql.count("PRIMARY KEY") == 256
    assert sql.count("FOREIGN KEY") == 297
    assert "FOREIGN KEY(provider_id) REFERENCES provider (provider_id)" in sql
    assert "FOREIGN KEY(party_role_code) REFERENCES party_role (party_role_code)" in sql
    assert "FOREIGN KEY(agreement_id) REFERENCES agreement (agreement_id)" in sql
    assert "REFERENCES reinsurance_agreement (agreement_id)" not in sql
    for ref in LOGICAL_ONLY:
        assert f"-- Logical only (non-unique target): {ref}" in sql
    return sql


def test_postgresql_preview() -> None:
    assert "claim_coverage_id SERIAL" in check_preview("postgresql")


def test_snowflake_preview() -> None:
    pytest.importorskip(
        "snowflake.sqlalchemy",
        reason="Install snowflake-sqlalchemy for offline Snowflake compilation",
    )
    assert "AUTOINCREMENT" in check_preview("snowflake")


def test_sqlite_cli_and_repeat_deployment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "pcdm.db"
    monkeypatch.delenv("PCDM_DATABASE_URL", raising=False)
    subprocess.run(
        [sys.executable, "-m", "pcdm.deploy", "--apply", "--target", "sqlite"],
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        check=True,
    )
    with closing(sqlite3.connect(path)) as db, db:
        count = db.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()
        assert count == (256,)
        columns = db.execute(
            "SELECT count(*) FROM sqlite_master m, pragma_table_info(m.name) WHERE m.type='table'"
        ).fetchone()
        assert columns == (756,)
        db.execute("INSERT INTO claim (claim_id) VALUES (1)")
        db.execute("INSERT INTO claim_coverage (claim_id) VALUES (1)")
    deploy(sa.URL.create("sqlite", database=str(path)))
    with closing(sqlite3.connect(path)) as db:
        db.executescript(ddl("sqlite"))
        rows = db.execute(
            "SELECT c.claim_id FROM claim c JOIN claim_coverage cc ON c.claim_id = cc.claim_id"
        ).fetchall()
        assert rows == [(1,)]


@pytest.mark.skipif(
    not os.getenv("PCDM_TEST_POSTGRESQL_URL"), reason="No PostgreSQL test database configured"
)
def test_postgresql_schema(request: pytest.FixtureRequest) -> None:
    # Use a private schema and roll back DDL and test rows together.
    url = sa.engine.make_url(os.environ["PCDM_TEST_POSTGRESQL_URL"])
    assert url.get_backend_name() == "postgresql"
    engine = sa.create_engine(url)
    request.addfinalizer(engine.dispose)
    with engine.connect() as db:
        schema = "pcdm_test_" + uuid4().hex
        db.execute(sa.schema.CreateSchema(schema))
        db.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
        statements, _ = plan("postgresql")
        for statement in statements:
            db.execute(statement)
        assert len(sa.inspect(db).get_table_names(schema=schema)) == 256
        count = db.exec_driver_sql(
            "SELECT count(*) FROM information_schema.table_constraints "
            "WHERE table_schema = current_schema() AND constraint_type = 'FOREIGN KEY'"
        ).scalar_one()
        assert count == 297
        db.exec_driver_sql("INSERT INTO claim (claim_id) VALUES (1)")
        db.exec_driver_sql("INSERT INTO claim_coverage (claim_id) VALUES (1)")
        with pytest.raises(IntegrityError):
            db.exec_driver_sql("INSERT INTO claim_coverage (claim_id) VALUES (2)")


def test_apply_without_target_requires_explicit_url() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pcdm.deploy", "--apply"],
        cwd=ROOT,
        env={**os.environ, "PCDM_DATABASE_URL": ""},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "PCDM_DATABASE_URL" in result.stderr
    with pytest.raises(ValueError):
        deploy("unknown://")


def test_compatible_urls_and_defaults() -> None:
    for target, config in TARGETS.items():
        name, url = resolve(sa.engine.make_url(f"{target}://"))
        assert name == target
        if config.extra in ("postgresql", "mysql"):
            scheme = {"postgresql": "postgresql+psycopg", "mysql": "mysql+pymysql"}[config.extra]
            assert url.drivername == scheme
            assert resolve(url, target) == (name, url)
    for scheme, target in (("sqlite", "libsql"), ("mysql", "citus"), ("postgresql", "duckdb")):
        with pytest.raises(ValueError):
            deploy(f"{scheme}://", target=target)
    with pytest.raises(ValueError):
        deploy("libsql://remote/file.db")


def test_mssql_preview_and_driver() -> None:
    sql = ddl("mssql")
    assert sql.count("IF OBJECT_ID(QUOTENAME(SCHEMA_NAME())") == 256
    assert sql.count("CREATE TABLE ") == 256
    assert "IF NOT EXISTS" not in sql
    assert sql.count("PRIMARY KEY") == 256
    assert sql.count("FOREIGN KEY") == 297
    assert sql.count("NOT NULL IDENTITY") == 253
    assert "state_code NVARCHAR(128) NOT NULL" in sql
    assert "state_name NVARCHAR(max) NULL" in sql
    assert "occurrence_begin_date DATE NULL" in sql
    assert "occurrence_begin_time TIME NULL" in sql
    assert "DATETIME" not in sql
    assert "NVARCHAR" not in ddl("sqlite")
    _, url = resolve(sa.engine.make_url("mssql://user@host:1433/pcdm"))
    assert url.drivername == "mssql+pyodbc"
    assert url.query["driver"] == "ODBC Driver 18 for SQL Server"
    override = url.update_query_dict({"driver": "ODBC Driver 17 for SQL Server"})
    assert resolve(override)[1] == override
    with patch("sqlalchemy.create_engine") as engine:
        deploy(url)
        db = engine.return_value.begin.return_value.__enter__.return_value
        assert db.exec_driver_sql.call_count == 256
        engine.return_value.dispose.assert_called_once()


def test_databricks_preview() -> None:
    sql = ddl("databricks")
    assert sql.count("CREATE TABLE IF NOT EXISTS") == 256
    assert sql.count("USING DELTA") == 256
    assert sql.count("PRIMARY KEY") == 256
    assert sql.count("FOREIGN KEY") == 296
    assert "`occurrence_begin_time` TIME(6)" in sql
    assert "`state_code` STRING NOT NULL" in sql
    assert "FOREIGN KEY (`agreement_id`) REFERENCES `agreement` (`agreement_id`)" in sql
    assert "FOREIGN KEY (`agreement_id`) REFERENCES `policy` (`policy_id`)" not in sql
    assert "duplicate Databricks foreign key columns" in sql
    statements, omitted = plan("databricks")
    assert sorted(omitted) == sorted(
        LOGICAL_ONLY | {"reinsurance_agreement.agreement_id -> policy.policy_id"}
    )
    assert sum(len(s.element.c) for s in statements) == 756
    created = set()
    for statement in statements:
        created.add(statement.element.name)
        for key in statement.include_foreign_key_constraints or ():
            assert key.referred_table.name in created
    assert ddl("postgresql").count("FOREIGN KEY") == 297


def test_databricks_connection() -> None:
    pytest.importorskip("databricks.sql", reason="Install the databricks extra")
    url = "databricks://example.com?http_path=/sql/1.0/warehouses/abc&catalog=main&schema=pcdm"
    with patch("databricks.sql.connect") as connect, redirect_stderr(StringIO()) as log:
        with (
            patch.dict(os.environ, {"DATABRICKS_TOKEN": ""}),
            pytest.raises(ValueError, match="DATABRICKS_TOKEN"),
        ):
            deploy(url)
        with patch.dict(os.environ, {"DATABRICKS_TOKEN": "test-credential"}):
            for invalid in (
                "databricks://example.com",
                url.replace("main", "hive_metastore"),
                url.replace("example.com", "user:secret@example.com"),
            ):
                with pytest.raises(ValueError):
                    deploy(invalid)
            connect.assert_not_called()
            deploy(url)
        connect.assert_called_once_with(
            server_hostname="example.com",
            access_token="test-credential",
            http_path="/sql/1.0/warehouses/abc",
            catalog="main",
            schema="pcdm",
        )
        cursor = connect.return_value.cursor.return_value
        assert cursor.execute.call_count == 256
        assert all(c.args[0].endswith("USING DELTA") for c in cursor.execute.call_args_list)
        cursor.close.assert_called_once()
        connect.return_value.close.assert_called_once()
        assert "test-credential" not in log.getvalue()


@pytest.mark.parametrize("name", ("mysql", "mariadb", "percona", "dolt", "tidb"))
def test_mysql_family(name: str) -> None:
    sql = check_preview(name)
    assert "state_code VARCHAR(128)" in sql
    assert "party_name TEXT" in sql
    assert "claim_id INTEGER NOT NULL AUTO_INCREMENT" in sql
    assert "CREATE TABLE IF NOT EXISTS `grouping`" in sql


def test_sqlite_omits_mysql_varchar_length() -> None:
    assert "VARCHAR(128)" not in ddl("sqlite")


def test_distributed_postgres() -> None:
    assert "claim_id SERIAL" in check_preview("yugabytedb")
    sql = check_preview("citus")
    assert "claim_id BIGSERIAL" in sql
    assert "create_reference_table('claim')" in sql
    assert "create_distributed_table('claim_coverage', 'claim_coverage_id')" in sql
    assert sql.count("IF to_regclass(") == 256
    assert sql.count("PERFORM create_") == 256


def test_firebird() -> None:
    sql = ddl("firebird")
    assert sql.count("CREATE TABLE ") == 256
    assert sql.count("PRIMARY KEY") == 256
    assert sql.count("FOREIGN KEY") == 297
    assert '"CLAIM_ID" INTEGER GENERATED BY DEFAULT AS IDENTITY' in sql
    assert '"STATE_CODE" VARCHAR(128)' in sql
    assert '"PARTY_NAME" BLOB SUB_TYPE TEXT' in sql
    assert sql == ddl("firebird")


@pytest.mark.parametrize("name", ("clickhouse", "doris", "starrocks"))
def test_analytical_scripts(name: str) -> None:
    model = load_metadata()
    sql = ddl(name)
    assert sql.count("CREATE TABLE IF NOT EXISTS") == 256
    assert "FOREIGN KEY" not in sql
    assert "PRIMARY KEY" not in sql
    assert sql.count("-- Logical only") == 303
    for table in model.tables.values():
        block = sql.split(f"CREATE TABLE IF NOT EXISTS `{table.name}` (\n")[1].split("\n)")[0]
        names = [line.split("`")[1] for line in block.splitlines()]
        assert sorted(names) == sorted(table.c.keys())
        assert names[0] == next(iter(table.primary_key)).name
    if name == "clickhouse":
        assert sql.count("MergeTree ORDER BY") == 256
        assert "`claim_id` Nullable(Int32)" in sql
    else:
        assert sql.count("DUPLICATE KEY") == 256
        assert sql.count("DISTRIBUTED BY HASH") == 256
        assert "`occurrence_begin_time` VARCHAR(15)" in sql


def test_analytical_client_routing() -> None:
    if find_spec("clickhouse_connect"):
        with patch("clickhouse_connect.get_client") as client:
            deploy("clickhouse://reader@localhost:8123/pcdm?secure=true")
            client.assert_called_once_with(
                host="localhost", port=8123, username="reader", database="pcdm", secure="true"
            )
            assert client.return_value.command.call_count == 256
    if find_spec("pymysql"):
        for target in ("doris", "starrocks"):
            with patch("pymysql.connect") as connect:
                deploy("mysql://reader@localhost:9030/pcdm", target=target)
                connect.assert_called_once_with(
                    host="localhost", port=9030, user="reader", database="pcdm", autocommit=True
                )
                cursor = connect.return_value.__enter__.return_value.cursor.return_value
                assert cursor.__enter__.return_value.execute.call_count == 256


def check_embedded(tmp_path: Path, driver: ModuleType, count: str, constraints: str) -> None:
    target = driver.__name__
    path = str(tmp_path / "pcdm.db")
    url = sa.URL.create(target, database=path)
    deploy(url)
    with closing(driver.connect(path)) as db:
        assert db.execute(count).fetchone() == (256, 756)
        assert db.execute(constraints).fetchone() == (297,)
        db.execute("INSERT INTO claim (claim_id) VALUES (1)")
        db.execute("INSERT INTO claim_coverage (claim_id) VALUES (1)")
        db.commit()
    deploy(url)
    with closing(driver.connect(path)) as db:
        rows = db.execute(
            "SELECT claim_coverage_id FROM claim_coverage cc "
            "JOIN claim c ON c.claim_id = cc.claim_id"
        ).fetchall()
        assert rows == [(1,)]


def test_duckdb(tmp_path: Path) -> None:
    duckdb = pytest.importorskip("duckdb", reason="Install the duckdb extra")

    sql = check_preview("duckdb")
    assert "SERIAL" not in sql
    assert sql.count("CREATE SEQUENCE IF NOT EXISTS") == 253
    check_embedded(
        tmp_path,
        duckdb,
        "SELECT count(DISTINCT table_name), count(*) FROM information_schema.columns "
        "WHERE table_schema = 'main'",
        "SELECT count(*) FROM duckdb_constraints() WHERE constraint_type = 'FOREIGN KEY'",
    )


def test_libsql(tmp_path: Path) -> None:
    libsql = pytest.importorskip("libsql", reason="Install the libsql extra")

    check_preview("libsql")
    check_embedded(
        tmp_path,
        libsql,
        "SELECT count(DISTINCT m.name), count(*) FROM sqlite_master m, "
        "pragma_table_info(m.name) WHERE m.type = 'table'",
        "SELECT count(*) FROM sqlite_master m, pragma_foreign_key_list(m.name) "
        "WHERE m.type = 'table'",
    )


def test_guide_and_cli_cover_every_target(subtests: pytest.Subtests) -> None:
    guide = (ROOT / "docs/databases.md").read_text()
    rows = [line.split(" | ") for line in guide.splitlines() if line.startswith("| ")]
    listing = subprocess.check_output(
        [sys.executable, "-m", "pcdm.deploy", "--list"], cwd=ROOT, text=True
    )
    assert sorted([line.split()[0] for line in listing.splitlines()]) == sorted(TARGETS)
    capabilities = guide.split("## Database capabilities")[1].split("## Managed service")[0]
    for target, config in TARGETS.items():
        with subtests.test(target=target):
            (row,) = [row for row in rows if row[1] == f"`{target}`"]
            assert row[0] + " | " in capabilities
            assert row[2] == (f"`{config.extra}`" if config.extra else "Built in")
            assert ("Analytical" in row[3]) == config.analytical
            assert row[4].startswith(f"`{target}://")


def test_readme_deployable_databases_match_guide() -> None:
    guide = (ROOT / "docs/databases.md").read_text()
    readme = (ROOT / "README.md").read_text()
    matrix = guide.split("## Compatibility matrix", 1)[1].split("\n## ", 1)[0]
    section = readme.split("## Deployable Databases", 1)[1].split("\n## ", 1)[0]
    # The guide also includes an example connection URL for each target.
    expected = [
        line.rsplit(" | ", 1)[0] + " |" for line in matrix.splitlines() if line.startswith("| ")
    ]
    assert [line for line in section.splitlines() if line.startswith("| ")] == expected


def test_readme_database_badges_match_guide() -> None:
    guide = (ROOT / "docs/databases.md").read_text()
    readme = (ROOT / "README.md").read_text()
    row = readme.split("Deployable On</th>", 1)[1].split("</tr>", 1)[0]
    badges = re.findall(
        r'<a href="([^"]+)"><img [^>]*src="([^"]+)" alt="([^"]+)"',
        row,
    )
    featured = {
        "SQLite": "embedded-databases",
        "PostgreSQL": "postgresql",
        "MariaDB": "mysql-and-compatible-servers",
    }
    assert row.count("<img ") == len(featured) + 1
    assert len(badges) == len(featured) + 1
    assert f"Schema checks for {len(TARGETS)} database targets" in readme

    headings = {
        re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")
        for title in re.findall(r"^#{2,3} (.+)$", guide, re.MULTILINE)
    }
    badge_color = "2765A1"
    for name, (link, src, label) in zip(featured, badges[:-1], strict=True):
        assert featured[name] in headings
        assert link == f"docs/databases.md#{featured[name]}"
        assert label == f"{name} (verified)"
        assert src == f"docs/_static/images/{name.lower()}-badge.svg"
        badge = (ROOT / src).read_text()
        assert 'fill="#555"' in badge
        assert f'fill="#{badge_color}"' in badge
        assert re.search(rf"(?m)^\| {re.escape(name)} .*\| Verified", guide)

    remaining = len(TARGETS) - len(featured)
    link, src, label = badges[-1]
    assert link == "#deployable-databases"
    assert f"/badge/%2B{remaining}-more-{badge_color}" in src
    assert f"+{remaining} more" in label


def test_preview_never_reads_database_url() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pcdm.deploy", "--ddl", "mysql"],
        cwd=ROOT,
        env={**os.environ, "PCDM_DATABASE_URL": "invalid"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == ddl("mysql") + "\n"
