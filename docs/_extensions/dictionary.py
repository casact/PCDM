"""Build the dictionary and subject area navigation from the explorer data."""

from .schema_exporter import DOCS, Domain, Schema, TableInfo, write_if_changed


def domain_summary(domains: dict[str, Domain], *, dictionary: bool = False) -> str:
    rows = [
        ".. list-table::",
        "   :header-rows: 1",
        "   :widths: 25 10 65",
        "",
        "   * - Subject area",
        "     - Tables",
        "     - Contents",
    ]
    prefix = "/dictionary/areas" if dictionary else "/model"
    for slug, domain in domains.items():
        rows.extend(
            [
                f"   * - :doc:`{domain['name']} <{prefix}/{slug}>`",
                f"     - {len(domain['tables'])}",
                f"     - {domain['description']}",
            ]
        )
    rows.extend(["", ".. toctree::", "   :hidden:", "   :maxdepth: 1", ""])
    rows.extend(f"   {prefix}/{slug}" for slug in domains)
    return "\n".join(rows) + "\n"


def field_link(field_id: str) -> str:
    table, _ = field_id.split(".")
    return f":doc:`{field_id} <{table}>`"


def table_page(table: TableInfo, incoming: list[str]) -> str:
    name = table["id"]
    source = table["source"]
    lines = [
        name,
        "=" * len(name),
        "",
        table["definition"] or "",
        "",
        (
            f":diagram:`{name}` · "
            f":doc:`areas/{table['domain']}` · "
            f"`{source} <https://github.com/casact/PCDM/blob/master/{source}>`_"
        ),
        "",
        ".. list-table::",
        "   :header-rows: 1",
        "   :class: pcdm-fields",
        "",
        "   * - Field",
        "     - Type",
        "     - Nullable",
        "     - Key",
        "     - References",
    ]
    for field in table["fields"]:
        keys = []
        if field["primary_key"]:
            keys.append("PK")
        if field["references"]:
            keys.append("FK")
        targets = [field_link(target) for target in field["references"]]
        lines.extend(
            [
                f"   * - ``{field['name']}``",
                f"     - {field['type']}",
                f"     - {'Yes' if field['nullable'] else 'No'}",
                f"     - {', '.join(keys)}",
                f"     - {', '.join(targets)}",
            ]
        )
    defined = [field for field in table["fields"] if field["definition"]]
    if defined:
        lines.extend(["", "Field definitions", "-----------------", ""])
        for field in defined:
            lines.extend([f"``{field['name']}``", f"   {field['definition']}", ""])
    if incoming:
        lines.extend(["", "Referenced by", "-------------", ""])
        lines.extend(f"* {field_link(ref)}" for ref in sorted(incoming))
    return "\n".join(lines) + "\n"


def area_page(slug: str, domain: Domain, tables: dict[str, TableInfo]) -> str:
    name = domain["name"]
    lines = [
        name,
        "=" * len(name),
        "",
        domain["description"],
        "",
        f":doc:`Explore the {name} diagram </model/{slug}>`",
        "",
        ".. toctree::",
        "   :hidden:",
        "   :maxdepth: 1",
        "",
        *(f"   ../{table}" for table in domain["tables"]),
        "",
    ]
    for table in domain["tables"]:
        lines.append(f":doc:`../{table}`")
        if tables[table]["definition"]:
            lines.append(f"   {tables[table]['definition']}")
        lines.append("")
    return "\n".join(lines)


def generate_pages(schema: Schema) -> None:
    domains, tables = schema["domains"], schema["tables"]
    write_if_changed(DOCS / "_build/domains.inc", domain_summary(domains))
    directory = DOCS / "dictionary"
    index = [
        "Data dictionary",
        "===============",
        "",
        (
            f"Browse {len(tables)} tables by subject area or search for a table or field name. "
            "PK marks a primary key and FK marks a foreign key. Follow a reference to "
            "the target table, or use **Referenced by** to find tables that point here."
        ),
        "",
        (
            "Types, keys, and nullability come from the SQLAlchemy models. The descriptions "
            "explain how to read those models. Examples of codes and categories are "
            "illustrative, and the database may accept other values."
        ),
        "",
        domain_summary(domains, dictionary=True),
    ]
    write_if_changed(directory / "index.rst", "\n".join(index))
    for slug, domain in domains.items():
        write_if_changed(directory / "areas" / f"{slug}.rst", area_page(slug, domain, tables))
    incoming: dict[str, list[str]] = {name: [] for name in tables}
    for table in tables.values():
        for field in table["fields"]:
            for target in field["references"]:
                name, _ = target.split(".")
                incoming[name].append(field["id"])
    for name, table in tables.items():
        write_if_changed(directory / f"{name}.rst", table_page(table, incoming[name]))
