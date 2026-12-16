"""Compile the shared SQLAlchemy model without opening a database connection."""

from collections.abc import Iterable
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

import sqlalchemy as sa

from pcdm import analytical, databricks, relational
from pcdm.schema import load_metadata, unique_keys
from pcdm.targets import TARGETS


def _references_key(constraint: sa.ForeignKeyConstraint) -> bool:
    columns = tuple(fk.column for fk in constraint.elements)
    return columns in unique_keys(constraint.referred_table)


def omission_reason(ref: str) -> str:
    if (
        ref
        == "geographic_location.parent_geographic_location_id -> geographic_location.geographic_location_id"
    ):
        return "BigQuery self-reference"
    if ref == databricks.DUPLICATE_REFERENCE:
        return "duplicate Databricks foreign key columns"
    return "non-unique target"


def _physical_tables(target: str) -> Iterable[sa.Table]:
    model = load_metadata()
    if TARGETS[target].dialect not in ("mysql", "mssql") and target not in (
        "duckdb",
        "firebird",
        "citus",
    ):
        return model.tables.values()

    # Copy the graph as a unit. Table.to_metadata() recreates foreign keys
    # from an unordered set, producing different scripts across processes.
    physical = deepcopy(model)
    for table in physical.tables.values():
        if target == "duckdb":
            generated = table.autoincrement_column
            if generated is not None:
                sequence = sa.Sequence(f"{table.name}_seq")
                generated.default = sequence
                generated.server_default = sa.DefaultClause(sequence.next_value())
            continue
        for col in table.c:
            if target == "mssql":
                if isinstance(col.type, sa.String):
                    col.type = sa.Unicode(128 if col.primary_key or col.foreign_keys else None)
                elif isinstance(col.type, sa.Date):
                    col.type = sa.DATE()
                elif isinstance(col.type, sa.Time):
                    col.type = sa.TIME()
            elif target == "citus":
                # Leave room for sequences on separate workers and match FK types.
                if isinstance(col.type, sa.Integer) and (col.primary_key or col.foreign_keys):
                    col.type = sa.BigInteger()
            elif isinstance(col.type, sa.String):
                col.type = sa.String(128) if col.primary_key or col.foreign_keys else sa.Text()
            elif isinstance(col.type, sa.Float) and target != "firebird":
                col.type = sa.Double()
    return physical.tables.values()


def plan(target: str) -> tuple[list[sa.schema.CreateTable], list[str]]:
    """Return dependency-ordered tables and references kept only in comments."""
    config = TARGETS[target]
    if target == "sqlite" or config.analytical:
        tables = load_metadata().tables.values()
        # Preserve the original SQLite declarations, including forward references.
        keys = [] if config.analytical else None
        statements = [
            sa.schema.CreateTable(t, if_not_exists=True, include_foreign_key_constraints=keys)
            for t in tables
        ]
        omitted = []
        if config.analytical:
            omitted = sorted(f"{fk.parent} -> {fk.column}" for t in tables for fk in t.foreign_keys)
        return statements, omitted

    def logical_only(key: sa.ForeignKeyConstraint) -> bool:
        if target == "bigquery" and key.table is key.referred_table:
            return True
        if target == "databricks" and any(
            f"{fk.parent} -> {fk.column}" == databricks.DUPLICATE_REFERENCE for fk in key.elements
        ):
            return True
        return not _references_key(key)

    ordered = sa.schema.sort_tables_and_constraints(
        _physical_tables(target), filter_fn=lambda key: True if logical_only(key) else None
    )
    statements = []
    omitted = []
    for table, keys in ordered:
        if table is not None:
            statements.append(
                sa.schema.CreateTable(
                    table,
                    if_not_exists=target not in ("firebird", "mssql"),
                    include_foreign_key_constraints=list(keys),
                )
            )
            continue
        for key in keys:
            if not logical_only(key):
                raise ValueError(f"Unexpected circular dependency on {key.table.name}")
            for fk in key.elements:
                omitted.append(f"{fk.parent} -> {fk.column}")
    return statements, sorted(omitted)


def _firebird(statement: sa.schema.CreateTable) -> str:
    # Uppercase quoted names work with ordinary unquoted queries, including
    # identifiers that must be quoted in DDL. Firebird 4+ allows 63 characters.
    def ident(column: sa.Column[Any] | sa.Table) -> str:
        return f'"{column.name.upper()}"'

    table = statement.element
    fields = []
    for col in table.c:
        kind = str(col.type)
        if isinstance(col.type, sa.Text):
            kind = "BLOB SUB_TYPE TEXT"
        elif isinstance(col.type, sa.Float):
            kind = "DOUBLE PRECISION"
        if col is table.autoincrement_column:
            kind += " GENERATED BY DEFAULT AS IDENTITY"
        if col.primary_key:
            kind += " PRIMARY KEY"
        elif not col.nullable:
            kind += " NOT NULL"
        fields.append(f"    {ident(col)} {kind}")
    keys = sorted(
        statement.include_foreign_key_constraints or (),
        key=lambda k: (tuple(k.column_keys), k.referred_table.name),
    )
    for key in keys:
        local = ", ".join(ident(f.parent) for f in key.elements)
        remote = ", ".join(ident(f.column) for f in key.elements)
        fields.append(
            f"    FOREIGN KEY ({local}) REFERENCES {ident(key.referred_table)} ({remote})"
        )
    return f"CREATE TABLE {ident(table)} (\n" + ",\n".join(fields) + "\n)"


def _citus(table: sa.Table, sql: str, parents: set[str]) -> str:
    # A distributed child can reference a replicated parent. Place each new
    # parent before creating its children. Never redistribute an existing table.
    name = table.name
    if name in parents:
        placement = f"create_reference_table('{name}')"
    else:
        key = next(iter(table.primary_key)).name
        placement = f"create_distributed_table('{name}', '{key}')"
    return (
        f"DO $pcdm$ BEGIN\nIF to_regclass(quote_ident(current_schema()) || '.{name}') IS NULL THEN\n"
        f"{sql};\nPERFORM {placement};\nEND IF;\nEND; $pcdm$"
    )


@dataclass(frozen=True)
class Statement:
    table: str
    sql: str


def compile_schema(target: str) -> tuple[list[Statement], list[str]]:
    """Use identical SQL in exported scripts and live deployments."""
    config = TARGETS[target]
    tables, omitted = plan(target)
    if config.analytical:
        return [
            Statement(s.element.name, analytical.create_table(s.element, target)) for s in tables
        ], omitted
    if target == "firebird":
        return [Statement(s.element.name, _firebird(s)) for s in tables], omitted
    if target == "databricks":
        return [Statement(s.element.name, databricks.create_table(s)) for s in tables], omitted
    if target in relational.TYPES:
        return [
            Statement(s.element.name, relational.create_table(s, target)) for s in tables
        ], omitted

    dialect = sa.engine.make_url(f"{config.dialect}://").get_dialect()()
    if target == "citus":
        parents = {
            key.referred_table.name
            for s in tables
            for key in (s.include_foreign_key_constraints or ())
        }

    result = []
    for statement in tables:
        table = statement.element
        sql = str(statement.compile(dialect=dialect)).strip()
        sql = "\n".join(line.rstrip() for line in sql.splitlines())
        if target == "duckdb" and table.autoincrement_column is not None:
            sequence = table.autoincrement_column.default
            assert isinstance(sequence, sa.Sequence)
            seq = sa.schema.CreateSequence(sequence, if_not_exists=True)
            result.append(Statement(table.name, str(seq.compile(dialect=dialect))))
        if target == "citus":
            sql = _citus(table, sql, parents)
        if target == "mssql":
            # SQL Server uses the caller's default schema for unqualified CREATE.
            sql = (
                f"IF OBJECT_ID(QUOTENAME(SCHEMA_NAME()) + N'.[{table.name}]', N'U') IS NULL\n"
                f"BEGIN\n{sql};\nEND"
            )
        if target in ("mysql", "mariadb", "percona"):
            sql += " ENGINE=InnoDB"
        result.append(Statement(table.name, sql))
    return result, omitted


def ddl(target: str) -> str:
    statements, omitted = compile_schema(target)
    lines = [f"-- PCDM for {target} ({len(load_metadata().tables)} tables)"]
    if TARGETS[target].analytical:
        lines.append("-- Supply explicit keys. Uniqueness and foreign keys are not enforced.")
    if target == "databricks":
        lines.append(
            "-- Unity Catalog Delta tables. Supply IDs and validate informational keys on load."
        )
    if target == "firebird":
        lines.append("-- Run once in an empty Firebird 4+ database. --apply skips existing tables.")
    if target == "db2":
        lines.append("-- Run once in an empty Db2 schema. --apply skips existing tables.")
    if target in ("bigquery", "redshift", "fabric"):
        lines.append("-- Supply IDs and validate informational keys on load.")
    if target == "spanner":
        lines.append("-- GoogleSQL. Supply explicit IDs and encode times as HH:MM:SS.ffffff.")
    for ref in omitted:
        reason = "analytical layout" if TARGETS[target].analytical else omission_reason(ref)
        lines.append(f"-- Logical only ({reason}): {ref}")
    lines.extend("\n" + statement.sql + ";" for statement in statements)
    return "\n".join(lines)
