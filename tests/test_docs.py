"""Checks for the schema export and the Claim-to-Policy walkthrough."""

import ast
import unittest
from copy import deepcopy
from itertools import combinations, pairwise

import sqlalchemy as sa
import yaml

from docs._extensions.diagram import concept_fallback, conceptual_model
from docs._extensions.dictionary import area_page, domain_summary, table_page
from docs._extensions.schema_exporter import DOCS, MODULES, Base, build_schema, unique_columns


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domains = yaml.safe_load((DOCS / "domains.yaml").read_text())
        cls.definitions = yaml.safe_load((DOCS / "definitions.yaml").read_text())
        cls.schema = build_schema(cls.domains, cls.definitions)
        cls.tables = cls.schema["tables"]

    def test_module_list_matches_deployment_without_running_it(self):
        script = ast.parse((DOCS.parent / "deploy_sqlite.py").read_text())
        modules = [
            alias.name
            for node in script.body
            if isinstance(node, ast.ImportFrom) and node.module == "pcdm"
            for alias in node.names
        ]
        self.assertCountEqual(MODULES, modules)

    def test_baseline_and_ownership(self):
        self.assertEqual(len(self.domains), 13)
        self.assertEqual(len(self.tables), 256)
        self.assertEqual(self.tables["claim"]["domain"], "claim")
        self.assertEqual(self.tables["claim"]["source"], "pcdm/party.py")
        self.assertEqual(self.tables["policy"]["domain"], "policy")
        self.assertEqual(self.tables["policy"]["source"], "pcdm/account.py")

    def test_invalid_editorial_data(self):
        domains = deepcopy(self.domains)
        domains["party"]["tables"].append("claim")
        with self.assertRaisesRegex(ValueError, "Duplicate.*claim"):
            build_schema(domains, {})
        domains["claim"]["tables"].remove("claim")
        domains["party"]["tables"].remove("claim")
        domains["party"]["tables"].append("typo")
        with self.assertRaisesRegex(ValueError, "Unassigned.*claim.*Unknown.*typo"):
            build_schema(domains, {})
        with self.assertRaisesRegex(ValueError, "claim.typo"):
            build_schema(self.domains, {"claim.typo": "Unknown field"})
        domains = deepcopy(self.domains)
        domains["party"]["start"] = "claim"
        with self.assertRaisesRegex(ValueError, "Invalid starting table for party"):
            build_schema(domains, {})

    def test_subject_area_guides_and_indexes(self):
        overview = domain_summary(self.domains)
        dictionary = domain_summary(self.domains, dictionary=True)
        for slug, domain in self.domains.items():
            with self.subTest(area=slug):
                guide = (DOCS / "model" / f"{slug}.md").read_text()
                self.assertIn(f":domain: {slug}\n", guide)
                self.assertIn(f"**{domain['start']}**", guide)
                self.assertIn(f"../dictionary/areas/{slug}.rst", guide)
                self.assertIn(f"</model/{slug}>", overview)
                self.assertIn(f"</dictionary/areas/{slug}>", dictionary)
                index = area_page(slug, domain, self.tables)
                for name in domain["tables"]:
                    self.assertIn(f":doc:`../{name}`", index)

    def test_dictionary_coverage(self):
        for name, table in self.tables.items():
            with self.subTest(table=name):
                self.assertTrue(table["definition"])
                page = table_page(table, [])
                self.assertIn(f":diagram:`{name}`", page)
                self.assertIn(f":doc:`areas/{table['domain']}`", page)
                for field in table["fields"]:
                    self.assertTrue(field["definition"], field["id"])
                    self.assertIn(field["definition"], page)
                    for ref in field["references"]:
                        self.assertIn(f":doc:`{ref} <{ref.split('.')[0]}>`", page)

    def test_fields_survive_without_definitions(self):
        tables = build_schema(self.domains, {})["tables"]
        fields = {f["id"]: f for table in tables.values() for f in table["fields"]}
        self.assertEqual(len(fields), 756)
        self.assertEqual(sum(len(f["references"]) for f in fields.values()), 303)
        self.assertIsNone(fields["claim.claim_id"]["definition"])
        self.assertTrue(fields["claim.claim_id"]["primary_key"])
        self.assertFalse(fields["claim.claim_id"]["nullable"])
        self.assertEqual(fields["policy.agreement_id"]["references"], [
            "agreement.agreement_id", "reinsurance_agreement.agreement_id",
        ])
        for field in fields.values():
            for target in field["references"]:
                self.assertIn(target, fields)

    def test_coverage_links(self):
        table = self.tables["claim_coverage"]
        page = table_page(table, [])
        for name in ("claim", "policy_coverage_detail"):
            field = next(f for f in table["fields"] if f["name"] == name + "_id")
            target = f"{name}.{name}_id"
            self.assertEqual(field["references"], [target])
            self.assertTrue(field["nullable"])
            self.assertFalse(field["unique"])
            self.assertIn(f":doc:`{target} <{name}>`", page)

    def test_single_column_uniqueness(self):
        table = sa.Table(
            "example", sa.MetaData(),
            sa.Column("a", sa.Integer, primary_key=True),
            sa.Column("b", sa.Integer, primary_key=True),
            sa.Column("c", sa.Integer, unique=True),
            sa.Column("d", sa.Integer, unique=True, index=True),
            sa.Column("e", sa.Integer),
            sa.UniqueConstraint("b", "e"),
        )
        self.assertEqual(unique_columns(table), {table.c.c, table.c.d})

    def test_cardinality_inputs(self):
        fields = {f["id"]: f for t in self.tables.values() for f in t["fields"]}
        preference = fields["party_preference.party_id"]
        self.assertTrue(preference["unique"])
        self.assertFalse(preference["nullable"])
        self.assertTrue(fields["party.party_id"]["unique"])
        # The same source field points to two targets with different maxima.
        targets = fields["policy.agreement_id"]["references"]
        self.assertEqual([fields[target]["unique"] for target in targets], [True, False])

    def test_conceptual_model(self):
        model = conceptual_model(self.tables)
        concepts = model["concepts"]
        self.assertEqual(len(concepts), 20)
        pairs = {frozenset(link["entities"]) for link in model["relationships"]}
        self.assertEqual(len(pairs), 30)
        self.assertEqual(set().union(*pairs), concepts.keys())
        self.assertIn(frozenset(("claim", "policy_coverage_detail")), pairs)
        self.assertIn("claim_coverage", concepts["claim"]["tables"])
        self.assertEqual(concepts["claim"]["description"], self.tables["claim"]["definition"])
        fallback = concept_fallback(model)
        self.assertIn("<strong>Version 4f</strong>", fallback)
        self.assertIn(model["overview"], fallback)
        self.assertEqual(fallback.count("<details>"), len(concepts))
        self.assertEqual(fallback.count("<li>"), 2 * len(pairs))

    def test_concepts_require_known_tables(self):
        tables = self.tables.copy()
        del tables["claim_coverage"]
        with self.assertRaisesRegex(ValueError, "Unknown tables.*claim_coverage"):
            conceptual_model(tables)

    def test_concept_layout_clearance(self):
        model = conceptual_model(self.tables)
        self.check_clearance(model)
        for layout, junction in (("grid", 392), ("category", 408)):
            with self.subTest(layout=layout):
                for item in model["concepts"].values():
                    item["box"] = item[f"{layout}_box"]
                for link in model["relationships"]:
                    link["points"] = link[f"{layout}_points"]
                    if "label" in link:
                        link["label_at"] = link[f"{layout}_label_at"]
                self.check_clearance(model)
                self.check_connectors(model, junction)

    def check_clearance(self, model):
        boxes = {}
        for name, concept in model["concepts"].items():
            x, y, width, height = concept["box"]
            boxes[name] = (x, y, x + width, y + height)

        def separated(a, b):
            return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]

        for a, b in combinations(boxes, 2):
            self.assertTrue(separated(boxes[a], boxes[b]), f"{a} overlaps {b}")
        for link in model["relationships"]:
            # Orthogonal connectors may touch a box edge but never pass through a box.
            for (x, y), (u, v) in pairwise(link["points"]):
                segment = (min(x, u), min(y, v), max(x, u), max(y, v))
                for name, box in boxes.items():
                    self.assertTrue(separated(segment, box), f"{link['entities']} crosses {name}")

    def test_version_4f_notation(self):
        model = conceptual_model(self.tables)
        links = {tuple(r["entities"]): r for r in model["relationships"]}
        self.assertEqual(sum(bool(r.get("dashed")) for r in links.values()), 14)
        self.assertEqual(sum("label" in r for r in links.values()), 28)
        self.assertCountEqual(
            (r["color"] for r in links.values()),
            ["blue"] * 11 + ["red"] * 6 + ["black"] * 13,
        )
        self.assertEqual(links["policy", "claim"]["color"], "blue")
        self.assertEqual(links["coverage", "policy_coverage_detail"]["color"], "red")
        self.assertEqual(links["policy_coverage_detail", "claim"]["color"], "black")
        self.assertEqual(links["policy", "claim"]["ends"], ["optional-one", "optional-many"])
        self.assertEqual(links["policy", "claim"]["label"], "attachment initially identified")
        self.assertEqual(links["product", "product_coverage"]["ends"], ["one", "optional-many"])
        self.assertEqual(links["policy_coverage_detail", "claim"]["ends"], ["many", "many"])
        self.check_connectors(model, 366)

    def check_connectors(self, model, junction_y):
        for link in model["relationships"]:
            source, target = link["entities"]
            self.assertEqual("label" in link, "label_at" in link)
            if "label" in link:
                x, y = link["label_at"]
                for concept in model["concepts"].values():
                    left, top, width, height = concept["box"]
                    self.assertFalse(
                        left <= x <= left + width and top <= y <= top + height,
                        f"{source} — {target} label inside {concept['name']}",
                    )
            points = link["points"]
            for a, b in zip(points, points[1:]):
                self.assertTrue(a[0] == b[0] or a[1] == b[1], (source, target))
            for name, end, (x, y), (next_x, next_y) in zip(
                (source, target), link["ends"], (points[0], points[-1]),
                (points[1], points[-2]), strict=True
            ):
                if end == "subtype":
                    self.assertEqual((name, x, y), ("agreement", 446, junction_y))
                    continue
                # Reserve a 30-unit symbol at each end and 6 units for each bend.
                if end != "plain":
                    required = 60 if len(points) == 2 else 36
                    self.assertGreaterEqual(abs(x - next_x) + abs(y - next_y), required, name)
                left, top, width, height = model["concepts"][name]["box"]
                right, bottom = left + width, top + height
                self.assertTrue(
                    (x in (left, right) and top <= y <= bottom)
                    or (y in (top, bottom) and left <= x <= right),
                    f"Disconnected {name} end of {source} — {target}",
                )

    def test_getting_started_query(self):
        guide = (DOCS / "getting-started.md").read_text()
        sql = guide.split("```sql\n")[1].split("```")[0]
        engine = sa.create_engine("sqlite://")
        with engine.begin() as db:
            Base.metadata.create_all(db)
            db.exec_driver_sql("INSERT INTO claim (claim_id) VALUES (1), (2)")
            db.exec_driver_sql("INSERT INTO policy (policy_id, policy_number) VALUES (3, 100)")
            db.exec_driver_sql(
                "INSERT INTO policy_coverage_detail "
                "(policy_coverage_detail_id, policy_id) VALUES (4, 3), (5, 3)"
            )
            db.exec_driver_sql(
                "INSERT INTO claim_coverage (claim_id, policy_coverage_detail_id) "
                "VALUES (1, 4), (1, 5)"
            )
            results = db.exec_driver_sql(sql)
            self.assertCountEqual(
                [(r.claim_id, r.policy_number) for r in results],
                [(1, 100), (1, 100), (2, None)],
            )
