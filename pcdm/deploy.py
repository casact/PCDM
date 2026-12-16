"""Preview or create an empty PCDM schema."""

import argparse
import os
import sys
from collections.abc import Sequence
from contextlib import closing

import sqlalchemy as sa
from sqlalchemy import exc

from pcdm import databricks, drivers
from pcdm.ddl import Statement, compile_schema, ddl, omission_reason, plan
from pcdm.targets import TARGETS, ConfigurationError, resolve

__all__ = ["ddl", "deploy", "main", "plan"]


def _embedded(target: str, url: sa.URL, statements: Sequence[Statement]) -> None:
    if not url.database or url.host or url.username or url.password or url.port or url.query:
        raise ValueError("Use a local database file")
    if target == "duckdb":
        import duckdb

        connection = duckdb.connect(url.database)
    else:
        import libsql

        connection = libsql.connect(url.database)
    with closing(connection) as db:
        db.execute("BEGIN")
        try:
            for statement in statements:
                db.execute(statement.sql)
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise


def _firebird(url: sa.URL, statements: Sequence[Statement]) -> None:
    import firebirdsql

    with (
        closing(
            firebirdsql.connect(
                **url.translate_connect_args(username="user"), charset="UTF8", **url.query
            )
        ) as db,
        closing(db.cursor()) as cursor,
    ):
        cursor.execute("SELECT RDB$RELATION_NAME FROM RDB$RELATIONS")
        existing = {row[0].strip() for row in cursor.fetchall() or ()}
        for statement in statements:
            if statement.table.upper() not in existing:
                cursor.execute(statement.sql)
        db.commit()


def _analytical(target: str, url: sa.URL, statements: Sequence[Statement]) -> None:
    if target == "clickhouse":
        import clickhouse_connect

        with closing(
            clickhouse_connect.get_client(**url.translate_connect_args(), **url.query)
        ) as client:
            for statement in statements:
                client.command(statement.sql)
    else:
        # Doris and StarRocks speak the MySQL protocol, but do not implement
        # the MySQL dialect's server initialization queries.
        import pymysql

        with (
            pymysql.connect(
                **url.translate_connect_args(username="user"), autocommit=True, **url.query
            ) as db,
            db.cursor() as cursor,
        ):
            for statement in statements:
                cursor.execute(statement.sql)


def deploy(url: str | sa.URL, *, target: str | None = None, echo: bool = False) -> None:
    """Create missing tables without migrating existing tables or rows."""
    target, url = resolve(sa.engine.make_url(url), target)
    statements, omitted = compile_schema(target)
    if TARGETS[target].analytical:
        print(
            f"Analytical layout. Supply keys and validate all {len(omitted)} relationships "
            "during loading.",
            file=sys.stderr,
        )
        return _analytical(target, url, statements)
    for ref in omitted:
        print(f"Logical only ({omission_reason(ref)}): {ref}", file=sys.stderr)
    if target == "databricks":
        print(
            "Delta tables use explicit IDs and informational keys. Validate keys on load.",
            file=sys.stderr,
        )
        with closing(databricks.connect(url)) as db, closing(db.cursor()) as cursor:
            for statement in statements:
                cursor.execute(statement.sql)
        return
    if target in ("duckdb", "libsql"):
        return _embedded(target, url, statements)
    if target == "firebird":
        return _firebird(url, statements)
    if target in ("redshift", "bigquery", "fabric"):
        print("Supply IDs and validate informational keys on load.", file=sys.stderr)
    if target in ("spanner", "bigquery"):
        return drivers.apply_google(target, url, statements)
    if target in ("db2", "fabric", "redshift", "monetdb", "h2", "hsqldb"):
        return drivers.apply_dbapi(target, url, statements)

    options = {}
    if target in ("yugabytedb", "cockroachdb"):
        options["isolation_level"] = "AUTOCOMMIT"
    engine = sa.create_engine(url, echo=echo, **options)
    try:
        with engine.begin() as connection:
            for statement in statements:
                connection.exec_driver_sql(statement.sql)
    finally:
        engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true", help="Show targets and required extras")
    mode.add_argument("--ddl", choices=TARGETS, help="Print SQL without connecting")
    mode.add_argument(
        "--apply",
        action="store_true",
        help="Create tables using PCDM_DATABASE_URL or local pcdm.db with --target sqlite",
    )
    parser.add_argument(
        "--target", choices=TARGETS, help="Select a compatible database target for --apply"
    )
    args = parser.parse_args()
    if args.target and not args.apply:
        parser.error("--target requires --apply")
    if args.list:
        for name, config in TARGETS.items():
            extra = f"--extra {config.extra}" if config.extra else "built in"
            layout = "analytical" if config.analytical else "relational"
            print(f"{name:14} {layout:12} {extra}")
        return
    target = args.ddl or args.target
    try:
        if args.ddl:
            print(ddl(args.ddl))
        else:
            url = os.environ.get("PCDM_DATABASE_URL")
            if not url:
                if target != "sqlite":
                    parser.error("Set PCDM_DATABASE_URL or use --target sqlite for local pcdm.db.")
                url = "sqlite:///pcdm.db"
            target = target or sa.engine.make_url(url).get_backend_name()
            deploy(url, target=target)
    except ConfigurationError as error:
        parser.error(str(error))
    except (exc.NoSuchModuleError, ImportError):
        if target == "mssql":
            parser.error(
                "Install the mssql extra, an ODBC driver manager and the SQL Server ODBC driver."
            )
        if target in ("db2", "fabric", "redshift"):
            parser.error(
                "Install the odbc extra, an ODBC driver manager and the vendor ODBC driver."
            )
        config = TARGETS.get(target)
        if config and config.extra:
            parser.error(f"Install the driver with uv sync --extra {config.extra}.")
        parser.error("Database driver unavailable. Check the URL scheme.")
    except (ValueError, exc.ArgumentError):
        parser.error("Check PCDM_DATABASE_URL and the supported targets: " + ", ".join(TARGETS))


if __name__ == "__main__":
    main()
