import assert from "node:assert/strict";
import test from "node:test";
import { runnerImport } from "vite";

const { module: { alternateLayout, arrange, interpolateLayout, layoutBounds, sheet } } =
  await runnerImport("./src/conceptLayout.ts");

const model = {
  concepts: {
    claim: { box: [100, 100, 120, 60], grid_box: [100, 200, 120, 60] },
    coverage: { box: [500, 100, 120, 60], grid_box: [500, 400, 120, 60] },
    party: { box: [300, 600, 120, 60], grid_box: [300, 600, 120, 60] },
  },
  relationships: [{
    entities: ["claim", "coverage"], ends: ["one", "optional-many"],
    points: [[220, 130], [500, 130]], label: "has coverage", label_at: [360, 100],
    grid_points: [[220, 230], [360, 230], [360, 430], [500, 430]], grid_label_at: [280, 200],
  }],
};

test("layout changes interpolate new bends, cards and captions together", () => {
  const grid = alternateLayout(model, "grid");
  const halfway = interpolateLayout(model, grid, 0.5);
  assert.deepEqual(halfway.concepts.claim.box, [100, 150, 120, 60]);
  const [link] = halfway.relationships;
  assert.deepEqual(link.points[0], [220, 180]);
  assert.deepEqual(link.points.at(-1), [500, 280]);
  assert.equal(link.points.length, 4);
  assert.deepEqual(link.label_at, [320, 150]);
  assert.deepEqual(interpolateLayout(model, grid, 1), grid);
  assert.deepEqual(model.relationships[0].points, [[220, 130], [500, 130]]);
});

test("dragging beyond the original sheet expands the visible area and keeps endpoints attached", () => {
  assert.deepEqual(layoutBounds(), [0, 0, sheet.width, sheet.height]);
  const moved = arrange(model, { claim: [-180, -90] });
  const [left, top, width, height] = layoutBounds(moved);
  assert.ok(left < -180 && top < -90);
  assert.ok(left + width >= sheet.width && top + height >= sheet.height);
  const [link] = moved.relationships;
  assert.deepEqual(link.points[0], [-60, -60]);
  assert.deepEqual(link.points.at(-1), [500, 130]);
  assert.deepEqual(link.ends, ["one", "optional-many"]);
  assert.deepEqual(model.concepts.claim.box, [100, 100, 120, 60]);
  assert.equal(arrange(model, { claim: [100, 100] }), model);
});

test("a card dragged across another relationship forces a clear orthogonal route", () => {
  const moved = arrange(model, { party: [300, 100] });
  const [link] = moved.relationships;
  assert.ok(link.points.length > 2);
  for (let i = 1; i < link.points.length; ++i) {
    const [x, y] = link.points[i - 1];
    const [u, v] = link.points[i];
    assert.ok(x === u || y === v);
    assert.ok(Math.max(x, u) <= 300 || Math.min(x, u) >= 420 ||
      Math.max(y, v) <= 100 || Math.min(y, v) >= 160);
  }
  const [x, y] = link.label_at;
  assert.ok(x < 300 || x > 420 || y < 100 || y > 160);
});
