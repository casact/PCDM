"""Sphinx integration for the static dictionary and interactive diagrams."""

import json
import shutil
import subprocess
from html import escape
from types import MappingProxyType
from typing import NotRequired, TypedDict
from weakref import WeakKeyDictionary

import yaml
from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective, SphinxRole

from .dictionary import generate_pages
from .schema_exporter import DOCS, Schema, TableInfo, export_schema


class Concept(TypedDict):
    name: str
    kind: str
    description: str
    tables: list[str]
    box: list[int]
    grid_box: list[int]
    category_box: list[int]


class Link(TypedDict):
    entities: list[str]
    description: str
    color: str
    ends: list[str]
    points: list[list[int]]
    grid_points: list[list[int]]
    category_points: list[list[int]]
    dashed: NotRequired[bool]
    label: NotRequired[str]
    label_at: NotRequired[list[int]]
    grid_label_at: NotRequired[list[int]]
    category_label_at: NotRequired[list[int]]


class ConceptualModel(TypedDict):
    version: str
    overview: str
    concepts: dict[str, Concept]
    relationships: list[Link]


_schemas: WeakKeyDictionary[Sphinx, Schema] = WeakKeyDictionary()


def initialize(app: Sphinx) -> None:
    schema = export_schema()
    _schemas[app] = schema
    generate_pages(schema)


def conceptual_model(tables: dict[str, TableInfo]) -> ConceptualModel:
    model = yaml.safe_load((DOCS / "concepts.yaml").read_text(encoding="utf-8"))
    concepts = model["concepts"]
    for key, concept in concepts.items():
        unknown = set(concept["tables"]) - tables.keys()
        if unknown:
            raise ValueError(f"Unknown tables for {key}: {sorted(unknown)}")
        if "description" not in concept:
            concept["description"] = tables[key]["definition"]
    for link in model["relationships"]:
        source, target = link["entities"]
        if source not in concepts or target not in concepts:
            raise ValueError(f"Unknown concept in relationship {source} — {target}")
    return model


def concept_fallback(model: ConceptualModel) -> str:
    """Keep the same concepts and relationships available without JavaScript."""
    sections = [
        (
            f"<strong>Version {escape(model['version'])}</strong>"
            f"<p>{escape(model['overview'])}</p>"
            "<p>Expand a concept to read its definition and relationships.</p>"
        )
    ]
    for key, concept in model["concepts"].items():
        links = "".join(
            f"<li>{escape(link['description'])}</li>"
            for link in model["relationships"]
            if key in link["entities"]
        )
        sections.append(
            f"<details><summary>{escape(concept['name'])}</summary>"
            f"<p>{escape(concept['description'])}</p><ul>{links}</ul></details>"
        )
    return "".join(sections)


class DiagramLink(SphinxRole):
    def run(self) -> tuple[list[nodes.Node], list[nodes.system_message]]:
        builder = self.env.app.builder
        schema = _schemas[self.env.app]
        domain = schema["tables"][self.text]["domain"]
        url = builder.get_relative_uri(self.env.docname, f"model/{domain}")
        label = f"View in {schema['domains'][domain]['name']} diagram"
        return [nodes.reference(self.rawtext, label, refuri=f"{url}#{self.text}")], []


class Diagram(SphinxDirective):
    option_spec = MappingProxyType(
        {
            "domain": directives.unchanged_required,
            "height": directives.length_or_percentage_or_unitless,
            "static": directives.flag,
        }
    )

    def preview(self, model: ConceptualModel) -> list[nodes.Node]:
        frontend = DOCS / "frontend"
        for source in (
            "preview.mjs",
            "src/ConceptDrawing.tsx",
            "src/Cardinality.tsx",
            "src/conceptLayout.ts",
        ):
            self.env.note_dependency(f"frontend/{source}")
        # Use the saved explorer preview for builds without the frontend.
        if not (
            shutil.which("node")
            and (frontend / "node_modules/vite").is_dir()
            and (DOCS / "_static/explorer/app.css").is_file()
        ):
            return [nodes.image(uri="conceptual-model-preview.png", alt=model["overview"])]
        html = subprocess.check_output(
            ["node", "preview.mjs"], cwd=frontend, input=json.dumps(model), encoding="utf-8"
        )
        self.env.metadata[self.env.docname]["pcdm_preview"] = True
        return [nodes.raw("", html, format="html")]

    def run(self) -> list[nodes.Node]:
        domain = self.options.get("domain")
        schema = _schemas[self.env.app]
        domains = schema["domains"]
        if domain != "conceptual" and domain not in domains:
            raise self.error(f"Unknown subject area: {domain}")
        if "static" in self.options and domain != "conceptual":
            raise self.error("Static previews require the conceptual model")
        self.env.note_dependency("domains.yaml")
        for asset in ("app.js", "app.css", "schema.json"):
            self.env.note_dependency(f"_static/explorer/{asset}")
        builder = self.env.app.builder
        urls = {
            slug: builder.get_relative_uri(self.env.docname, f"model/{slug}") for slug in domains
        }
        model_attr = ""
        if domain == "conceptual":
            self.env.note_dependency("concepts.yaml")
            self.env.note_dependency("definitions.yaml")
            model = conceptual_model(schema["tables"])
            if "static" in self.options:
                return self.preview(model)
            model_attr = f'data-model="{escape(json.dumps(model))}" '
            fallback = concept_fallback(model)
            entries_for = {
                name for concept in model["concepts"].values() for name in concept["tables"]
            }
        else:
            dictionary = builder.get_relative_uri(self.env.docname, f"dictionary/areas/{domain}")
            fallback = f'<a href="{escape(dictionary)}">Browse the {escape(domains[domain]["name"])} tables</a>'
            entries_for = domains[domain]["tables"]
        self.env.metadata[self.env.docname]["pcdm_diagram"] = True
        entries = {
            name: builder.get_relative_uri(self.env.docname, f"dictionary/{name}")
            for name in sorted(entries_for)
        }
        height = self.options.get("height", "640px")
        if height.isdigit():
            height += "px"
        html = (
            f'<div class="pcdm-diagram" data-domain="{domain}" {model_attr}'
            f'data-entries="{escape(json.dumps(entries))}" '
            f'data-pages="{escape(json.dumps(urls))}" style="--diagram-height:{height}">'
            f"{fallback}</div>"
        )
        return [nodes.raw("", html, format="html")]


def add_assets(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, object],
    doctree: nodes.document | None,
) -> None:
    metadata = app.env.metadata.get(pagename, {})
    interactive = metadata.get("pcdm_diagram") and (DOCS / "_static/explorer/app.js").is_file()
    if interactive or metadata.get("pcdm_preview"):
        app.add_css_file("explorer/app.css")
    if interactive:
        app.add_js_file("explorer/app.js", type="module")


def setup(app: Sphinx) -> dict[str, bool]:
    app.connect("builder-inited", initialize)
    app.connect("html-page-context", add_assets)
    app.add_directive("pcdm-diagram", Diagram)
    app.add_role("diagram", DiagramLink())
    return {"parallel_read_safe": True, "parallel_write_safe": True}
