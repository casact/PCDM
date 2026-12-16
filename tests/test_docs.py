"""Checks for the schema export and the Claim-to-Policy walkthrough."""

from collections import Counter
from copy import deepcopy
from itertools import combinations, pairwise

import pytest
import sqlalchemy as sa
import yaml

from docs._extensions.diagram import ConceptualModel, concept_fallback, conceptual_model
from docs._extensions.dictionary import area_page, domain_summary, table_page
from docs._extensions.schema_exporter import DOCS, Domain, TableInfo, build_schema, unique_columns
from pcdm.schema import load_metadata


@pytest.fixture(scope="module")
def domains() -> dict[str, Domain]:
    return yaml.safe_load((DOCS / "domains.yaml").read_text())


@pytest.fixture(scope="module")
def tables(domains: dict[str, Domain]) -> dict[str, TableInfo]:
    definitions = yaml.safe_load((DOCS / "definitions.yaml").read_text())
    return build_schema(domains, definitions)["tables"]


def test_documented_tables_match_deployment(tables: dict[str, TableInfo]) -> None:
    assert tables.keys() == load_metadata().tables.keys()


def test_baseline_and_ownership(domains: dict[str, Domain], tables: dict[str, TableInfo]) -> None:
    assert len(domains) == 13
    assert len(tables) == 256
    assert tables["claim"]["domain"] == "claim"
    assert tables["claim"]["source"] == "pcdm/party.py"
    assert tables["policy"]["domain"] == "policy"
    assert tables["policy"]["source"] == "pcdm/account.py"


def test_invalid_editorial_data(domains: dict[str, Domain]) -> None:
    invalid = deepcopy(domains)
    invalid["party"]["tables"].append("claim")
    with pytest.raises(ValueError, match="Duplicate.*claim"):
        build_schema(invalid, {})
    invalid["claim"]["tables"].remove("claim")
    invalid["party"]["tables"].remove("claim")
    invalid["party"]["tables"].append("typo")
    with pytest.raises(ValueError, match="Unassigned.*claim.*Unknown.*typo"):
        build_schema(invalid, {})
    with pytest.raises(ValueError, match="claim.typo"):
        build_schema(domains, {"claim.typo": "Unknown field"})
    invalid = deepcopy(domains)
    invalid["party"]["start"] = "claim"
    with pytest.raises(ValueError, match="Invalid starting table for party"):
        build_schema(invalid, {})


def test_subject_area_guides_and_indexes(
    domains: dict[str, Domain], tables: dict[str, TableInfo], subtests: pytest.Subtests
) -> None:
    overview = domain_summary(domains)
    dictionary = domain_summary(domains, dictionary=True)
    for slug, domain in domains.items():
        with subtests.test(area=slug):
            guide = (DOCS / "model" / f"{slug}.md").read_text()
            assert f":domain: {slug}\n" in guide
            assert f"**{domain['start']}**" in guide
            assert f"../dictionary/areas/{slug}.rst" in guide
            assert f"</model/{slug}>" in overview
            assert f"</dictionary/areas/{slug}>" in dictionary
            index = area_page(slug, domain, tables)
            for name in domain["tables"]:
                assert f":doc:`../{name}`" in index


def test_dictionary_coverage(tables: dict[str, TableInfo], subtests: pytest.Subtests) -> None:
    for name, table in tables.items():
        with subtests.test(table=name):
            assert table["definition"]
            page = table_page(table, [])
            assert f":diagram:`{name}`" in page
            assert f":doc:`areas/{table['domain']}`" in page
            for field in table["fields"]:
                assert field["definition"], field["id"]
                assert field["definition"] in page
                for ref in field["references"]:
                    assert f":doc:`{ref} <{ref.split('.')[0]}>`" in page


def test_fields_survive_without_definitions(domains: dict[str, Domain]) -> None:
    tables = build_schema(domains, {})["tables"]
    fields = {f["id"]: f for table in tables.values() for f in table["fields"]}
    assert len(fields) == 756
    assert sum(len(f["references"]) for f in fields.values()) == 303
    assert fields["claim.claim_id"]["definition"] is None
    assert fields["claim.claim_id"]["primary_key"]
    assert not fields["claim.claim_id"]["nullable"]
    assert fields["policy.agreement_id"]["references"] == [
        "agreement.agreement_id",
        "reinsurance_agreement.agreement_id",
    ]
    for field in fields.values():
        for target in field["references"]:
            assert target in fields


def test_coverage_links(tables: dict[str, TableInfo]) -> None:
    table = tables["claim_coverage"]
    page = table_page(table, [])
    for name in ("claim", "policy_coverage_detail"):
        field = next(f for f in table["fields"] if f["name"] == name + "_id")
        target = f"{name}.{name}_id"
        assert field["references"] == [target]
        assert field["nullable"]
        assert not field["unique"]
        assert f":doc:`{target} <{name}>`" in page


def test_single_column_uniqueness() -> None:
    table = sa.Table(
        "example",
        sa.MetaData(),
        sa.Column("a", sa.Integer, primary_key=True),
        sa.Column("b", sa.Integer, primary_key=True),
        sa.Column("c", sa.Integer, unique=True),
        sa.Column("d", sa.Integer, unique=True, index=True),
        sa.Column("e", sa.Integer),
        sa.UniqueConstraint("b", "e"),
    )
    assert unique_columns(table) == {table.c.c, table.c.d}


def test_cardinality_inputs(tables: dict[str, TableInfo]) -> None:
    fields = {f["id"]: f for t in tables.values() for f in t["fields"]}
    preference = fields["party_preference.party_id"]
    assert preference["unique"]
    assert not preference["nullable"]
    assert fields["party.party_id"]["unique"]
    # The same source field points to two targets with different maxima.
    targets = fields["policy.agreement_id"]["references"]
    assert [fields[target]["unique"] for target in targets] == [True, False]


def test_conceptual_model(tables: dict[str, TableInfo]) -> None:
    model = conceptual_model(tables)
    concepts = model["concepts"]
    assert len(concepts) == 20
    pairs = {frozenset(link["entities"]) for link in model["relationships"]}
    assert len(pairs) == 30
    assert set().union(*pairs) == concepts.keys()
    assert frozenset(("claim", "policy_coverage_detail")) in pairs
    assert "claim_coverage" in concepts["claim"]["tables"]
    assert concepts["claim"]["description"] == tables["claim"]["definition"]
    fallback = concept_fallback(model)
    assert "<strong>Version 4f</strong>" in fallback
    assert model["overview"] in fallback
    assert fallback.count("<details>") == len(concepts)
    assert fallback.count("<li>") == 2 * len(pairs)


def test_concepts_require_known_tables(tables: dict[str, TableInfo]) -> None:
    incomplete = tables.copy()
    del incomplete["claim_coverage"]
    with pytest.raises(ValueError, match="Unknown tables.*claim_coverage"):
        conceptual_model(incomplete)


def test_concept_layout_clearance(tables: dict[str, TableInfo], subtests: pytest.Subtests) -> None:
    model = conceptual_model(tables)
    check_clearance(model)
    for layout, junction in (("grid", 392), ("category", 408)):
        with subtests.test(layout=layout):
            for item in model["concepts"].values():
                item["box"] = item["grid_box"] if layout == "grid" else item["category_box"]
            for link in model["relationships"]:
                link["points"] = (
                    link["grid_points"] if layout == "grid" else link["category_points"]
                )
                if "label" in link:
                    link["label_at"] = (
                        link["grid_label_at"] if layout == "grid" else link["category_label_at"]
                    )
            check_clearance(model)
            check_connectors(model, junction)


def check_clearance(model: ConceptualModel) -> None:
    boxes = {}
    for name, concept in model["concepts"].items():
        x, y, width, height = concept["box"]
        boxes[name] = (x, y, x + width, y + height)

    def separated(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
        return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]

    for a, b in combinations(boxes, 2):
        assert separated(boxes[a], boxes[b]), f"{a} overlaps {b}"
    for link in model["relationships"]:
        # Orthogonal connectors may touch a box edge but never pass through a box.
        for (x, y), (u, v) in pairwise(link["points"]):
            segment = (min(x, u), min(y, v), max(x, u), max(y, v))
            for name, box in boxes.items():
                assert separated(segment, box), f"{link['entities']} crosses {name}"


def test_version_4f_notation(tables: dict[str, TableInfo]) -> None:
    model = conceptual_model(tables)
    links = {tuple(r["entities"]): r for r in model["relationships"]}
    assert sum(bool(r.get("dashed")) for r in links.values()) == 14
    assert sum("label" in r for r in links.values()) == 28
    assert Counter(r["color"] for r in links.values()) == {"blue": 11, "red": 6, "black": 13}
    assert links["policy", "claim"]["color"] == "blue"
    assert links["coverage", "policy_coverage_detail"]["color"] == "red"
    assert links["policy_coverage_detail", "claim"]["color"] == "black"
    assert links["policy", "claim"]["ends"] == ["optional-one", "optional-many"]
    assert links["policy", "claim"]["label"] == "attachment initially identified"
    assert links["product", "product_coverage"]["ends"] == ["one", "optional-many"]
    assert links["policy_coverage_detail", "claim"]["ends"] == ["many", "many"]
    check_connectors(model, 366)


def check_connectors(model: ConceptualModel, junction_y: int) -> None:
    for link in model["relationships"]:
        source, target = link["entities"]
        assert ("label" in link) == ("label_at" in link)
        if "label" in link:
            x, y = link["label_at"]
            for concept in model["concepts"].values():
                left, top, width, height = concept["box"]
                assert not (left <= x <= left + width and top <= y <= top + height), (
                    f"{source} — {target} label inside {concept['name']}"
                )
        points = link["points"]
        for a, b in pairwise(points):
            assert a[0] == b[0] or a[1] == b[1], (source, target)
        for name, end, (x, y), (next_x, next_y) in zip(
            (source, target),
            link["ends"],
            (points[0], points[-1]),
            (points[1], points[-2]),
            strict=True,
        ):
            if end == "subtype":
                assert (name, x, y) == ("agreement", 446, junction_y)
                continue
            # Reserve a 30-unit symbol at each end and 6 units for each bend.
            if end != "plain":
                required = 60 if len(points) == 2 else 36
                assert abs(x - next_x) + abs(y - next_y) >= required, name
            left, top, width, height = model["concepts"][name]["box"]
            right, bottom = left + width, top + height
            assert (x in (left, right) and top <= y <= bottom) or (
                y in (top, bottom) and left <= x <= right
            ), f"Disconnected {name} end of {source} — {target}"


def test_getting_started_query() -> None:
    guide = (DOCS / "getting-started.md").read_text()
    sql = guide.split("```sql\n")[1].split("```")[0]
    engine = sa.create_engine("sqlite://")
    with engine.begin() as db:
        load_metadata().create_all(db)
        db.exec_driver_sql("INSERT INTO claim (claim_id) VALUES (1), (2)")
        db.exec_driver_sql("INSERT INTO policy (policy_id, policy_number) VALUES (3, 100)")
        db.exec_driver_sql(
            "INSERT INTO policy_coverage_detail "
            "(policy_coverage_detail_id, policy_id) VALUES (4, 3), (5, 3)"
        )
        db.exec_driver_sql(
            "INSERT INTO claim_coverage (claim_id, policy_coverage_detail_id) VALUES (1, 4), (1, 5)"
        )
        results = db.exec_driver_sql(sql)
        assert Counter((r.claim_id, r.policy_number) for r in results) == {
            (1, 100): 2,
            (2, None): 1,
        }
