"""Physical layouts for append-oriented analytical engines."""

from typing import Any

import sqlalchemy as sa


def _type(column: sa.Column[Any], target: str) -> str:
    clickhouse = target == "clickhouse"
    if isinstance(column.type, sa.Integer):
        return "Int32" if clickhouse else "INT"
    if isinstance(column.type, sa.Float):
        return "Float64" if clickhouse else "DOUBLE"
    if isinstance(column.type, sa.Date):
        return "Date32" if clickhouse else "DATE"
    if isinstance(column.type, sa.Time):
        return "String" if clickhouse else "VARCHAR(15)"
    if isinstance(column.type, sa.String):
        if clickhouse:
            return "String"
        if column.primary_key or column.foreign_keys:
            return "VARCHAR(128)"
        return "STRING" if target == "doris" else "VARCHAR(65533)"
    raise TypeError(f"Missing {target} mapping for {column}")


def create_table(table: sa.Table, target: str) -> str:
    # DUPLICATE KEY requires the sort key to be the leading columns.
    columns = sorted(table.c, key=lambda c: not c.primary_key)
    keys = ", ".join(f"`{c.name}`" for c in table.primary_key)
    fields = []
    for column in columns:
        kind = _type(column, target)
        if target == "clickhouse":
            if column.nullable:
                kind = f"Nullable({kind})"
        else:
            kind += " NULL" if column.nullable else " NOT NULL"
        fields.append(f"    `{column.name}` {kind}")
    sql = f"CREATE TABLE IF NOT EXISTS `{table.name}` (\n" + ",\n".join(fields) + "\n)"
    if target == "clickhouse":
        return f"{sql} ENGINE = MergeTree ORDER BY ({keys})"
    return (
        f"{sql} ENGINE=OLAP\nDUPLICATE KEY ({keys})\n"
        f"DISTRIBUTED BY HASH ({keys}) BUCKETS 1\n"
        'PROPERTIES ("replication_num" = "1")'
    )
