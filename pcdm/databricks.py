"""Generate Unity Catalog Delta tables and connect to a SQL warehouse."""

import os
from collections.abc import Iterable
from typing import Any

import sqlalchemy as sa

from pcdm._dbapi import Connection
from pcdm.targets import ConfigurationError

# Unity Catalog allows one constraint for each set of child columns. Keep
# agreement_id -> agreement.agreement_id and document the second link.
DUPLICATE_REFERENCE = "reinsurance_agreement.agreement_id -> policy.policy_id"


def _type(column: sa.Column[Any]) -> str:
    for source, destination in (
        (sa.Integer, "INT"),
        (sa.String, "STRING"),
        (sa.Float, "DOUBLE"),
        (sa.Date, "DATE"),
        (sa.Time, "TIME(6)"),
    ):
        if isinstance(column.type, source):
            return destination
    raise TypeError(f"Missing Delta type mapping for {column}")


def create_table(statement: sa.schema.CreateTable) -> str:
    table = statement.element

    def names(columns: Iterable[sa.Column[Any]]) -> str:
        return ", ".join(f"`{col.name}`" for col in columns)

    fields = [
        f"    `{col.name}` {_type(col)}" + ("" if col.nullable else " NOT NULL") for col in table.c
    ]
    fields.append(f"    PRIMARY KEY ({names(table.primary_key)})")
    for key in sorted(
        statement.include_foreign_key_constraints or (), key=lambda k: tuple(k.column_keys)
    ):
        parent = key.referred_table.name
        remote = names(fk.column for fk in key.elements)
        fields.append(f"    FOREIGN KEY ({names(key.columns)}) REFERENCES `{parent}` ({remote})")
    return f"CREATE TABLE IF NOT EXISTS `{table.name}` (\n" + ",\n".join(fields) + "\n) USING DELTA"


def connect(url: sa.URL) -> Connection:
    """Keep credentials separate from the warehouse URL and SQL preview."""
    from databricks import sql

    required = {"http_path", "catalog", "schema"}
    if (
        not url.host
        or url.username
        or url.password
        or url.database
        or url.port
        or set(url.query) != required
        or not all(isinstance(v, str) and v.strip() for v in url.query.values())
        or str(url.query["catalog"]).lower() == "hive_metastore"
    ):
        raise ConfigurationError(
            "Use databricks://host?http_path=...&catalog=...&schema=... with Unity Catalog."
        )
    token = os.environ.get("DATABRICKS_TOKEN")
    if not token:
        raise ConfigurationError("Set DATABRICKS_TOKEN for Databricks deployment.")
    return sql.connect(server_hostname=url.host, access_token=token, **url.query)
