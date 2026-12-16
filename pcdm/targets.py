"""Deployment names, compatible URL schemes and optional driver packages."""

from dataclasses import dataclass

from sqlalchemy import URL


class ConfigurationError(ValueError):
    """A connection setting the CLI can report without displaying credentials."""


@dataclass(frozen=True)
class Target:
    dialect: str
    extra: str | None
    analytical: bool = False


MYSQL = Target("mysql", "mysql")
POSTGRES = Target("postgresql", "postgresql")
OLAP = Target("mysql", "mysql", analytical=True)

TARGETS: dict[str, Target] = {
    "sqlite": Target("sqlite", None),
    "postgresql": POSTGRES,
    "mysql": MYSQL,
    "mariadb": MYSQL,
    "duckdb": Target("postgresql", "duckdb"),
    "percona": MYSQL,
    "firebird": Target("firebird", "firebird"),
    "libsql": Target("sqlite", "libsql"),
    "dolt": MYSQL,
    "yugabytedb": POSTGRES,
    "tidb": MYSQL,
    "citus": POSTGRES,
    "clickhouse": Target("clickhouse", "clickhouse", analytical=True),
    "doris": OLAP,
    "starrocks": OLAP,
    "mssql": Target("mssql", "mssql"),
    "databricks": Target("databricks", "databricks"),
    "snowflake": Target("snowflake", "snowflake"),
    "cockroachdb": Target("postgresql", "cockroachdb"),
    "oracle": Target("oracle", "oracle"),
    "db2": Target("db2", "odbc"),
    "bigquery": Target("bigquery", "bigquery"),
    "redshift": Target("redshift", "odbc"),
    "fabric": Target("fabric", "odbc"),
    "monetdb": Target("monetdb", "monetdb"),
    "spanner": Target("spanner", "spanner"),
    "h2": Target("h2", "jdbc"),
    "hsqldb": Target("hsqldb", "jdbc"),
}


def resolve(url: URL, target: str | None = None) -> tuple[str, URL]:
    """Allow native names or an explicit target with a compatible wire protocol."""
    scheme = url.get_backend_name()
    name = target or scheme
    if name not in TARGETS:
        raise ValueError(f"Unsupported database {name!r}")
    config = TARGETS[name]
    compatible = scheme == config.dialect and (config.extra == scheme or name == "cockroachdb")
    if scheme != name and not compatible:
        raise ValueError(f"Incompatible URL for {name}")
    if name == "cockroachdb":
        return name, url.set(drivername="cockroachdb+psycopg")
    if name == "oracle":
        return name, url.set(drivername="oracle+oracledb")
    if url.drivername == "mssql":
        url = url.set(drivername="mssql+pyodbc")
    if url.drivername == "mssql+pyodbc" and url.host and url.database and "driver" not in url.query:
        url = url.update_query_dict({"driver": "ODBC Driver 18 for SQL Server"})
    if config.dialect in ("postgresql", "mysql") and name != "duckdb":
        default = "psycopg" if config.dialect == "postgresql" else "pymysql"
        driver = url.drivername.partition("+")[2] or default
        url = url.set(drivername=f"{config.dialect}+{driver}")
    return name, url
