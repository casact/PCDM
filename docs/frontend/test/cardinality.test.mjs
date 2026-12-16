import assert from "node:assert/strict";
import test from "node:test";
import { runnerImport } from "vite";

const { module: { cardinality, connections } } = await runnerImport("./src/schema.ts");

test("a foreign key's uniqueness and nullability govern opposite ends", () => {
  for (const unique of [true, false]) {
    for (const nullable of [true, false]) {
      const fk = { unique, nullable };
      const sourceEnd = unique ? "optional-one" : "optional-many";
      assert.deepEqual(cardinality(fk, { unique: true }), {
        sourceEnd, targetEnd: nullable ? "optional-one" : "one",
      });
      assert.deepEqual(cardinality(fk, { unique: false }), {
        sourceEnd, targetEnd: nullable ? "optional-many" : "many",
      });
    }
  }
});

test("each target keeps its own cardinality when navigating in either direction", () => {
  const schema = { tables: {
    policy: { id: "policy", fields: [{
      id: "policy.agreement_id", unique: false, nullable: true,
      references: ["agreement.agreement_id", "reinsurance_agreement.agreement_id"],
    }] },
    agreement: { id: "agreement", fields: [
      { id: "agreement.agreement_id", unique: true, references: [] },
    ] },
    reinsurance_agreement: { id: "reinsurance_agreement", fields: [
      { id: "reinsurance_agreement.agreement_id", unique: false, references: [] },
    ] },
  } };
  const edges = connections(schema, "policy");
  assert.deepEqual(edges.map(edge => edge.data.targetEnd), ["optional-one", "optional-many"]);
  for (const edge of edges) {
    assert.deepEqual(connections(schema, edge.target), [edge]);
  }
});
