"""Optional drivers for engines outside the standard SQLAlchemy deployment path."""

import re
from collections.abc import Sequence
from contextlib import closing
from pathlib import Path

from sqlalchemy import URL

from pcdm._dbapi import Connection
from pcdm.ddl import Statement
from pcdm.targets import ConfigurationError


def _jdbc(target: str, url: URL) -> Connection:
    import jpype
    import jpype.dbapi2 as jdbc

    if (
        not url.database
        or url.host
        or url.username
        or url.password
        or url.port
        or url.query
        or ";" in url.database
    ):
        raise ConfigurationError("Use a local database file without JDBC options.")
    path = Path(url.database).resolve()
    if ";" in str(path):
        raise ConfigurationError("JDBC database paths cannot contain semicolons.")
    if not jpype.isJVMStarted():
        jpype.startJVM()
    driver = "org.h2.Driver" if target == "h2" else "org.hsqldb.jdbc.JDBCDriver"
    try:
        jpype.JClass(driver)
    except TypeError as error:
        raise ConfigurationError(f"Add the {target} JDBC jar to CLASSPATH.") from error
    shutdown = ";shutdown=true" if target == "hsqldb" else ""
    return jdbc.connect(
        f"jdbc:{target}:file:{path}{shutdown}",
        driver=driver,
        driver_args={"user": "SA", "password": ""},
    )


def connect(target: str, url: URL) -> Connection:
    if target in ("h2", "hsqldb"):
        return _jdbc(target, url)
    if target in ("db2", "fabric", "redshift"):
        import pyodbc

        if (
            not re.fullmatch(r"[\w .-]+", url.host or "")
            or url.port
            or url.database
            or url.query
            or url.username
            or url.password
        ):
            raise ConfigurationError(f"Use {target}://DSN with a configured ODBC data source.")
        return pyodbc.connect(f"DSN={url.host}", autocommit=target == "fabric")
    if target == "monetdb":
        import pymonetdb

        schema = url.query.get("schema")
        if (
            set(url.query) - {"schema", "tls"}
            or url.query.get("tls", "false") not in ("true", "false")
            or (schema is not None and not isinstance(schema, str))
        ):
            raise ConfigurationError("MonetDB accepts schema and tls=true or tls=false.")
        return pymonetdb.connect(
            **url.translate_connect_args(), schema=schema, tls=url.query.get("tls") == "true"
        )
    raise ValueError(f"Missing driver for {target}")


def apply_dbapi(target: str, url: URL, statements: Sequence[Statement]) -> None:
    with closing(connect(target, url)) as db, closing(db.cursor()) as cursor:
        existing = set()
        if target == "db2":
            cursor.execute("SELECT TABNAME FROM SYSCAT.TABLES WHERE TABSCHEMA = CURRENT SCHEMA")
            existing = {str(row[0]).rstrip() for row in cursor.fetchall()}
        for statement in statements:
            if statement.table.upper() not in existing:
                cursor.execute(statement.sql)
        if target != "fabric":
            db.commit()


def google_path(target: str, url: URL) -> list[str]:
    # Both clients use Application Default Credentials, never URL credentials.
    parts = url.database.split("/") if url.database else []
    if (
        not url.host
        or url.username
        or url.password
        or url.port
        or url.query
        or len(parts) != (1 if target == "bigquery" else 2)
        or not all(re.fullmatch(r"[\w-]+", part) for part in [url.host, *parts])
    ):
        raise ConfigurationError(
            "Use bigquery://project/dataset or spanner://project/instance/database."
        )
    return parts


def apply_google(target: str, url: URL, statements: Sequence[Statement]) -> None:
    parts = google_path(target, url)
    if target == "bigquery":
        from google.cloud import bigquery

        config = bigquery.QueryJobConfig(
            default_dataset=f"{url.host}.{parts[0]}", use_legacy_sql=False
        )
        script = ";\n".join(s.sql for s in statements) + ";"
        with closing(bigquery.Client(project=url.host)) as client:
            client.query(script, job_config=config).result()
    else:
        from google.cloud import spanner

        with closing(spanner.Client(project=url.host)) as client:
            db = client.instance(parts[0]).database(parts[1])
            db.update_ddl([s.sql for s in statements]).result()
