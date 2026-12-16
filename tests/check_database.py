"""Check a disposable, empty database. This writes two sample rows."""

import os
import time
from collections.abc import Callable
from contextlib import closing
from typing import TYPE_CHECKING, cast

import sqlalchemy as sa
from sqlalchemy.exc import IntegrityError

from pcdm import databricks, drivers
from pcdm._dbapi import Connection
from pcdm.deploy import deploy
from pcdm.targets import TARGETS, resolve

if TYPE_CHECKING:
    from clickhouse_connect.driver.client import Client
    from firebirdsql.fbcore import Connection as FirebirdConnection

Result = tuple[object, ...] | None
DBAPI = {"h2", "hsqldb", "db2", "fabric", "monetdb", "redshift"}


def check(query: Callable[[str], Result], target: str, url: sa.URL) -> None:
    if target == "clickhouse":
        counts = (
            "SELECT countDistinct(table), count() FROM system.columns "
            "WHERE database = currentDatabase()"
        )
        keys = None
    elif target == "firebird":
        counts = (
            "SELECT count(DISTINCT RDB$RELATION_NAME), count(*) FROM RDB$RELATION_FIELDS "
            "WHERE RDB$SYSTEM_FLAG = 0"
        )
        keys = (
            "SELECT count(*) FROM RDB$RELATION_CONSTRAINTS WHERE RDB$CONSTRAINT_TYPE='FOREIGN KEY'"
        )
    elif target == "bigquery":
        (dataset,) = drivers.google_path(target, url)
        views = f"`{url.host}.{dataset}`.INFORMATION_SCHEMA"
        counts = f"SELECT COUNT(DISTINCT table_name), COUNT(*) FROM {views}.COLUMNS"
        keys = f"SELECT COUNT(*) FROM {views}.TABLE_CONSTRAINTS WHERE constraint_type='FOREIGN KEY'"
    elif target == "oracle":
        counts = "SELECT COUNT(DISTINCT table_name), COUNT(*) FROM user_tab_columns"
        keys = "SELECT COUNT(*) FROM user_constraints WHERE constraint_type='R'"
    elif target == "db2":
        counts = (
            "SELECT COUNT(DISTINCT TABNAME), COUNT(*) FROM SYSCAT.COLUMNS "
            "WHERE TABSCHEMA = CURRENT SCHEMA"
        )
        keys = "SELECT COUNT(*) FROM SYSCAT.REFERENCES WHERE TABSCHEMA = CURRENT SCHEMA"
    else:
        schema = {
            "postgresql": "current_schema()",
            "cockroachdb": "current_schema()",
            "monetdb": "current_schema",
            "h2": "'PUBLIC'",
            "hsqldb": "'PUBLIC'",
            "redshift": "current_schema()",
            "fabric": "'dbo'",
            "spanner": "''",
            "mssql": "SCHEMA_NAME()",
            "databricks": "current_schema()",
        }.get(url.get_backend_name(), "database()")
        counts = (
            "SELECT count(DISTINCT table_name), count(*) FROM information_schema.columns "
            f"WHERE table_schema = {schema}"
        )
        keys = (
            "SELECT count(*) FROM information_schema.table_constraints "
            f"WHERE table_schema = {schema} AND constraint_type = 'FOREIGN KEY'"
        )
    if query(counts) != (0, 0):
        raise ValueError("Use a disposable, empty database")
    deploy(url, target=target)
    assert query(counts) == (256, 756)
    if not TARGETS[target].analytical:
        expected = 296 if target in ("databricks", "bigquery") else 297
        assert keys is not None
        assert query(keys) == (expected,)
    if target == "citus":
        for kind, count in (("reference", 74), ("distributed", 182)):
            placed = query(
                "SELECT count(*) FROM citus_tables JOIN pg_class ON pg_class.oid = table_name "
                f"WHERE citus_table_type = '{kind}' AND relnamespace = current_schema()::regnamespace"
            )
            assert placed == (count,), placed
    if target == "mssql":
        query("INSERT INTO claim DEFAULT VALUES")
        query("INSERT INTO claim_coverage (claim_id) VALUES (1)")
        try:
            query("INSERT INTO claim_coverage (claim_id) VALUES (2)")
        except IntegrityError:
            pass
        else:
            raise AssertionError("SQL Server accepted an orphaned claim reference")
    else:
        query("INSERT INTO claim (claim_id) VALUES (1)")
        query("INSERT INTO claim_coverage (claim_coverage_id, claim_id) VALUES (1, 1)")
        if target in ("cockroachdb", "monetdb", "h2", "hsqldb", "oracle", "db2", "spanner"):
            try:
                query("INSERT INTO claim_coverage (claim_coverage_id, claim_id) VALUES (2, 2)")
            except Exception as error:
                if not any(
                    x in str(error).lower()
                    for x in ("foreign key", "referential", "parent key", "23503", "23506")
                ):
                    raise
            else:
                raise AssertionError(f"{target} accepted an orphaned claim reference")
    deploy(url, target=target)
    assert query(counts) == (256, 756)
    assert query(
        "SELECT count(*) FROM claim c JOIN claim_coverage cc "
        "ON cc.claim_id = c.claim_id WHERE c.claim_id = 1"
    ) == (1,)
    print(f"{target} passed schema, repeat deployment and join checks")


def connect(url: sa.URL, target: str) -> "Connection | FirebirdConnection | sa.Connection | Client":
    if target in DBAPI:
        return drivers.connect(target, url)
    if target == "databricks":
        return databricks.connect(url)
    if target == "clickhouse":
        import clickhouse_connect

        return clickhouse_connect.get_client(**url.translate_connect_args())
    if target == "firebird":
        import firebirdsql

        return firebirdsql.connect(**url.translate_connect_args(username="user"), charset="UTF8")
    if target in ("doris", "starrocks"):
        import pymysql

        return pymysql.connect(**url.translate_connect_args(username="user"), autocommit=True)
    engine = sa.create_engine(url, isolation_level="AUTOCOMMIT")
    return engine.connect()


def main() -> None:
    target, url = resolve(sa.engine.make_url(os.environ["PCDM_TEST_DATABASE_URL"]))
    if target == "spanner":
        from google.cloud import spanner

        instance, database = drivers.google_path(target, url)
        with closing(spanner.Client(project=url.host)) as client:
            spanner_db = client.instance(instance).database(database)

            def query_spanner(sql: str) -> Result:
                if sql.startswith("SELECT"):
                    with spanner_db.snapshot() as snapshot:
                        return tuple(next(iter(snapshot.execute_sql(sql))))
                spanner_db.run_in_transaction(lambda txn: txn.execute_update(sql))

            check(query_spanner, target, url)
        return
    if target == "bigquery":
        from google.cloud import bigquery

        with closing(bigquery.Client(project=url.host)) as client:
            config = bigquery.QueryJobConfig(default_dataset=f"{url.host}.{url.database}")

            def query_bigquery(sql: str) -> Result:
                rows = client.query(sql, job_config=config).result()
                if sql.startswith("SELECT"):
                    return tuple(next(iter(rows)))

            check(query_bigquery, target, url)
        return
    for attempt in range(60):
        try:
            db = connect(url, target)
            break
        except Exception:
            if target in DBAPI or target == "databricks":
                raise
            if attempt == 59:
                raise
            time.sleep(2)
    with closing(db):

        def query(sql: str) -> Result:
            if target == "clickhouse":
                client = cast("Client", db)
                if sql.startswith("SELECT"):
                    row = client.query(sql).first_row
                    return tuple(row) if row is not None else None
                client.command(sql)
                return None
            if target in DBAPI or target in ("firebird", "doris", "starrocks", "databricks"):
                connection = cast("Connection | FirebirdConnection", db)
                with closing(connection.cursor()) as cursor:
                    try:
                        cursor.execute(sql)
                    except Exception:
                        if target in DBAPI and target != "fabric":
                            connection.rollback()
                        raise
                    row = cursor.fetchone() if sql.startswith("SELECT") else None
                    if target == "firebird" or (target in DBAPI and target != "fabric"):
                        connection.commit()
                    return tuple(row) if row is not None else None
            assert isinstance(db, sa.Connection)
            result = db.exec_driver_sql(sql)
            if result.returns_rows:
                return tuple(result.one())

        check(query, target, url)


if __name__ == "__main__":
    main()
