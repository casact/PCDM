import assert from "node:assert/strict";
import test from "node:test";
import { runnerImport } from "vite";

const { module: { subjectGraph, neighbors, relatedAreas } } = await runnerImport("./src/schema.ts");
const { module: { joinExamples } } = await runnerImport("./src/sql.ts");

test("the subject map includes distant tables, isolated tables and cross-subject keys", () => {
  const links = [
    ["coverage", "claim"], ["coverage", "policy"], ["claim", "occurrence"],
    ["claim", "occurrence"], ["claim", "claim"], ["event", "occurrence"],
    ["policy", "product"],
  ].map(([source, target]) => ({ source, target }));
  const graph = subjectGraph(links, ["claim", "coverage", "occurrence", "isolated"]);
  assert.deepEqual(graph.ids, new Set(["claim", "coverage", "occurrence", "isolated", "policy", "event"]));
  assert.deepEqual(graph.links, links.slice(0, -1));
  assert.deepEqual(neighbors(graph.links, "coverage"), new Set(["claim", "policy"]));
  assert.deepEqual(neighbors(graph.links, "claim"), new Set(["coverage", "occurrence"]));
  assert.deepEqual(neighbors(graph.links, "isolated"), new Set());
});

test("related areas group links in both directions and prefer the focused table", () => {
  const schema = {
    domains: { money: { name: "Money" }, policy: { name: "Policy" } },
    tables: {
      claim: { domain: "claim" }, coverage: { domain: "claim" },
      payment: { domain: "money" }, reserve: { domain: "money" }, detail: { domain: "policy" },
    },
  };
  const graph = subjectGraph([
    { source: "coverage", target: "detail" }, { source: "coverage", target: "claim" },
    { source: "payment", target: "claim" }, { source: "payment", target: "claim" },
    { source: "reserve", target: "coverage" },
  ], ["claim", "coverage"]);
  assert.deepEqual(relatedAreas(schema, graph, "claim"), [
    { domain: "money", name: "Money", direct: true, targets: ["payment"] },
    { domain: "policy", name: "Policy", direct: false, targets: ["detail"] },
  ]);
  assert.deepEqual(relatedAreas(schema, graph, "coverage")[0].targets, ["reserve"]);
});

test("a join between distant tables uses the actual endpoints", () => {
  const table = { fields: [{ name: "id", primary_key: true }] };
  const schema = { tables: { claim: table, occurrence: table } };
  const edge = {
    source: "claim", sourceHandle: "claim.occurrence_id",
    target: "occurrence", targetHandle: "occurrence.id",
  };
  for (const { sql } of joinExamples(schema, "coverage", edge)) {
    assert.match(sql, /FROM claim AS a\s+LEFT JOIN occurrence AS b/);
    assert.match(sql, /ON a\.occurrence_id\s+= b\.id/);
  }
});
