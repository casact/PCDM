"""Export documentation data without connecting to a database."""

import json
from importlib import import_module
from pathlib import Path

import yaml
from sqlalchemy import PrimaryKeyConstraint, UniqueConstraint

from pcdm.base import Base

DOCS = Path(__file__).resolve().parents[1]
# Keep in sync with deploy_sqlite.py. Importing that script creates pcdm.db.
MODULES = (
    "party", "account", "policy", "claim", "assessment", "agreementrole",
    "claimrole", "staffing", "partyst", "insurable", "money", "event", "product",
)


def unique_columns(table):
    """Identify fields that can match at most one row on their own."""
    keys = [
        key for key in table.constraints
        if isinstance(key, (PrimaryKeyConstraint, UniqueConstraint))
    ]
    keys.extend(index for index in table.indexes if index.unique)
    return {
        next(iter(key.columns)) for key in keys if len(key.columns) == 1
    }


def build_schema(domains, definitions):
    for module in MODULES:
        import_module(f"pcdm.{module}")

    tables = Base.metadata.tables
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
    }
    exported = {}
    identifiers = set(tables)
    for name, table in sorted(tables.items()):
        fields = []
        unique = unique_columns(table)
        for column in table.columns:
            field_id = f"{name}.{column.name}"
            identifiers.add(field_id)
            # Resolving .column checks both the target table and the target column.
            targets = sorted(
                f"{key.column.table.name}.{key.column.name}"
                for key in column.foreign_keys
            )
            fields.append({
                "id": field_id,
                "name": column.name,
                "type": str(column.type),
                "nullable": column.nullable,
                "primary_key": column.primary_key,
                "unique": column in unique,
                "references": targets,
                "definition": definitions.get(field_id),
            })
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


def write_if_changed(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")


def export_schema():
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
    write_if_changed(DOCS / "_build/missing-definitions.txt", "".join(f"{key}\n" for key in missing))
    print(f"{len(schema['domains'])} domains, {len(schema['tables'])} tables, "
          f"{len(missing)} missing definitions (docs/_build/missing-definitions.txt)")
    return schema


if __name__ == "__main__":
    export_schema()
