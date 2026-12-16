"""Export documentation data without connecting to a database."""

import json
from pathlib import Path
from typing import Any, TypedDict

import yaml
from sqlalchemy import Column, Table

from pcdm.base import Base
from pcdm.schema import load_metadata, unique_keys

DOCS = Path(__file__).resolve().parents[1]


class Domain(TypedDict):
    name: str
    description: str
    start: str
    tables: list[str]


class FieldInfo(TypedDict):
    id: str
    name: str
    type: str
    nullable: bool
    primary_key: bool
    unique: bool
    references: list[str]
    definition: str | None


class TableInfo(TypedDict):
    id: str
    domain: str
    source: str
    definition: str | None
    fields: list[FieldInfo]


class Schema(TypedDict):
    domains: dict[str, Domain]
    tables: dict[str, TableInfo]


def unique_columns(table: Table) -> set[Column[Any]]:
    """Identify fields that can match at most one row on their own."""
    return {key[0] for key in unique_keys(table) if len(key) == 1}


def build_schema(domains: dict[str, Domain], definitions: dict[str, str]) -> Schema:
    tables = load_metadata().tables
    owners = {}
    for domain, info in domains.items():
        for name in info["tables"]:
            if name in owners:
                raise ValueError(f"Duplicate domain assignment for {name}")
            owners[name] = domain
    if owners.keys() != tables.keys():
        raise ValueError(
            f"Unassigned tables: {sorted(tables.keys() - owners.keys())}. "
            f"Unknown tables: {sorted(owners.keys() - tables.keys())}."
        )
    for slug, info in domains.items():
        if info["start"] not in info["tables"]:
            raise ValueError(f"Invalid starting table for {slug}: {info['start']}")

    sources = {
        mapper.local_table.name: mapper.class_.__module__.replace(".", "/") + ".py"
        for mapper in Base.registry.mappers
        if isinstance(mapper.local_table, Table)
    }
    exported: dict[str, TableInfo] = {}
    identifiers = set(tables)
    for name, table in sorted(tables.items()):
        fields: list[FieldInfo] = []
        unique = unique_columns(table)
        for column in table.columns:
            field_id = f"{name}.{column.name}"
            identifiers.add(field_id)
            # Resolving .column checks both the target table and the target column.
            targets = sorted(
                f"{key.column.table.name}.{key.column.name}" for key in column.foreign_keys
            )
            fields.append(
                {
                    "id": field_id,
                    "name": column.name,
                    "type": str(column.type),
                    "nullable": column.nullable,
                    "primary_key": column.primary_key,
                    "unique": column in unique,
                    "references": targets,
                    "definition": definitions.get(field_id),
                }
            )
        exported[name] = {
            "id": name,
            "domain": owners[name],
            "source": sources[name],
            "definition": definitions.get(name),
            "fields": fields,
        }
    unknown = definitions.keys() - identifiers
    if unknown:
        raise ValueError(f"Unknown definition keys: {sorted(unknown)}")
    return {"domains": domains, "tables": exported}


def write_if_changed(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")


def export_schema() -> Schema:
    domains = yaml.safe_load((DOCS / "domains.yaml").read_text(encoding="utf-8"))
    definitions = yaml.safe_load((DOCS / "definitions.yaml").read_text(encoding="utf-8"))
    schema = build_schema(domains, definitions or {})
    write_if_changed(
        DOCS / "_static/explorer/schema.json",
        json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    )
    missing = [
        item["id"]
        for table in schema["tables"].values()
        for item in [table, *table["fields"]]
        if not item["definition"]
    ]
    write_if_changed(
        DOCS / "_build/missing-definitions.txt", "".join(f"{key}\n" for key in missing)
    )
    print(
        f"{len(schema['domains'])} domains, {len(schema['tables'])} tables, "
        f"{len(missing)} missing definitions (docs/_build/missing-definitions.txt)"
    )
    return schema


if __name__ == "__main__":
    export_schema()
