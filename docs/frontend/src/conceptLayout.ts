import type { Model } from "./ConceptDrawing";

export const sheet = { width: 1492, height: 912 };
export type Point = [number, number];
export type Positions = Record<string, Point>;
type Box = Model["concepts"][string]["box"];
type Link = Model["relationships"][number];
const zero: Point = [0, 0];

export function alternateLayout(model: Model, style: "grid" | "category"): Model {
  const concepts = { ...model.concepts };
  for (const [id, item] of Object.entries(concepts)) {
    concepts[id] = { ...item, box: item[`${style}_box`] };
  }
  const relationships = model.relationships.map(link => ({
    ...link, points: link[`${style}_points`], label_at: link[`${style}_label_at`],
  }));
  return { ...model, concepts, relationships };
}

// Add vertices along existing segments so paths with different bend counts
// can move continuously without changing their shape at either end.
function subdivide(path: Point[], count: number) {
  const points = [...path];
  while (points.length < count) {
    let longest = 0, index = 1;
    for (let i = 1; i < points.length; i++) {
      const [, , dx, dy] = segment(points[i - 1], points[i]);
      if (dx + dy > longest) {
        longest = dx + dy;
        index = i;
      }
    }
    points.splice(index, 0, midpoint(points[index - 1], points[index]));
  }
  return points;
}

export function interpolateLayout(from: Model, to: Model, progress: number): Model {
  const mix = (a: number, b: number) => a + (b - a) * progress;
  const point = (a: Point, b: Point): Point => [mix(a[0], b[0]), mix(a[1], b[1])];
  const concepts = { ...to.concepts };
  for (const [id, item] of Object.entries(concepts)) {
    const start = from.concepts[id].box;
    concepts[id] = { ...item, box: item.box.map((v, i) => mix(start[i], v)) as Box };
  }
  const relationships = to.relationships.map((link, i) => {
    const start = from.relationships[i];
    const count = Math.max(start.points.length, link.points.length);
    const a = subdivide(start.points, count), b = subdivide(link.points, count);
    return {
      ...link, points: a.map((p, j) => point(p, b[j])),
      label_at: start.label_at && link.label_at && point(start.label_at, link.label_at),
    };
  });
  return { ...to, concepts, relationships };
}

// The sheet defines the initial view, not a boundary for dragging.
export function layoutBounds(layout?: Model): Box {
  let left = 0, top = 0, right = sheet.width, bottom = sheet.height;
  function include([x, y, w, h]: Box) {
    left = Math.min(left, x - 12);
    top = Math.min(top, y - 12);
    right = Math.max(right, x + w + 12);
    bottom = Math.max(bottom, y + h + 12);
  }
  if (layout) {
    for (const item of Object.values(layout.concepts)) include(item.box);
    for (const link of layout.relationships) {
      for (const [x, y] of link.points) include([x, y, 0, 0]);
      if (link.label_at && link.label) include(labelBox(link.label, link.label_at));
    }
  }
  return [left, top, right - left, bottom - top];
}

function shift([x, y]: Point, [dx, dy]: Point): Point {
  return [x + dx, y + dy];
}

function midpoint(a: Point, b: Point): Point {
  return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
}

function segment(a: Point, b: Point): Box {
  return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])];
}

function intersects([x, y, w, h]: Box, [a, b, u, v]: Box) {
  return x < a + u && x + w > a && y < b + v && y + h > b;
}

// Keep the hand-drawn bends and attachment points whenever possible. A straight
// connection needs two new bends when its endpoints are no longer aligned.
function stretch(points: Point[], from: Point, to: Point): Point[] {
  const a = shift(points[0], from), b = shift(points.at(-1)!, to);
  const horizontal = points[0][1] === points[1][1];
  if (points.length === 2) {
    if (horizontal ? a[1] === b[1] : a[0] === b[0]) return [a, b];
    const [x, y] = midpoint(a, b);
    return horizontal ? [a, [x, a[1]], [x, b[1]], b] : [a, [a[0], y], [b[0], y], b];
  }
  const bends = points.slice(1, -1).map(p => [...p] as Point);
  const firstAxis = horizontal ? 1 : 0;
  const lastAxis = points.at(-1)![1] === points.at(-2)![1] ? 1 : 0;
  bends[0][firstAxis] = a[firstAxis];
  bends.at(-1)![lastAxis] = b[lastAxis];
  // Slide an elbow with its card before the card overtakes the bend.
  if (bends.length > 1) {
    function makeRoom(end: Point, axis: number, direction: number, bend: Point, neighbor: Point) {
      const sign = Math.sign(direction);
      if (sign * (bend[axis] - end[axis]) < 36) {
        bend[axis] = neighbor[axis] = end[axis] + sign * 36;
      }
    }
    const start = 1 - firstAxis, end = 1 - lastAxis;
    makeRoom(a, start, points[1][start] - points[0][start], bends[0], bends[1]);
    makeRoom(b, end, points.at(-2)![end] - points.at(-1)![end], bends.at(-1)!, bends.at(-2)!);
  }
  return [a, ...bends, b];
}

function clear(path: Point[], boxes: Box[]) {
  return path.every((p, i) => {
    if (!i) return true;
    const line = segment(path[i - 1], p);
    return !boxes.some(box => intersects(box, line));
  });
}

// When a route doubles back through a card, try facing sides, then a detour
// around both boxes. Short gaps use compact endpoint symbols.
function reconnect(path: Point[], [x, y, w, h]: Box, [u, v, s, t]: Box, boxes: Box[]) {
  const a = path[0], b = path.at(-1)!;
  const room = (p: Point, q: Point) =>
    Math.hypot(p[0] - q[0], p[1] - q[1]) >= (path.length === 2 ? 36 : 20);
  if (room(a, path[1]) && room(b, path.at(-2)!) && clear(path, boxes)) return path;

  const ax = x + w / 2, ay = y + h / 2, bx = u + s / 2, by = v + t / 2;
  const candidates: Point[][] = [];
  if (path.length === 3) {
    // Add a short jog to an L-shaped route if one leg no longer fits.
    const horizontal = a[1] === path[1][1];
    const first: Point = horizontal ? [a[0] + Math.sign(a[0] - ax) * 40, a[1]]
      : [a[0], a[1] + Math.sign(a[1] - ay) * 40];
    const last: Point = horizontal ? [b[0], b[1] + Math.sign(b[1] - by) * 40]
      : [b[0] + Math.sign(b[0] - bx) * 40, b[1]];
    candidates.push([a, first, horizontal ? [first[0], last[1]] : [last[0], first[1]], last, b]);
  }
  if (u - x - w >= 72 || x - u - s >= 72) {
    const left = x < u ? x + w : x, right = x < u ? u : u + s;
    const mid = (left + right) / 2;
    candidates.push([[left, ay], [mid, ay], [mid, by], [right, by]]);
  }
  if (v - y - h >= 72 || y - v - t >= 72) {
    const top = y < v ? y + h : y, bottom = y < v ? v : v + t;
    const mid = (top + bottom) / 2;
    candidates.push([[ax, top], [ax, mid], [bx, mid], [bx, bottom]]);
  }
  if (Math.abs(ax - bx) > 24) {
    const above = Math.min(y, v) - 40, below = Math.max(y + h, v + t) + 40;
    candidates.push([[ax, y], [ax, above], [bx, above], [bx, v]]);
    candidates.push([[ax, y + h], [ax, below], [bx, below], [bx, v + t]]);
  }
  if (Math.abs(ay - by) > 24) {
    const left = Math.min(x, u) - 40, right = Math.max(x + w, u + s) + 40;
    candidates.push([[x, ay], [left, ay], [left, by], [u, by]]);
    candidates.push([[x + w, ay], [right, ay], [right, by], [u + s, by]]);
  }
  return candidates.find(p => clear(p, boxes)) ?? candidates[0] ?? path;
}

function labelBox(label: string, [x, y]: Point): Box {
  const lines = label.split("\n");
  const w = Math.max(...lines.map(l => l.length)) * 9 + 8, h = lines.length * 20 + 6;
  return [x - w / 2, y - h / 2, w, h];
}

function caption(link: Link, boxes: Box[], occupied: Box[], lines: Box[]) {
  const { points, label, label_at: preferred } = link;
  if (!preferred || !label || link.ends[0] === "subtype") return preferred;
  const [, , w, h] = labelBox(label, preferred);
  const segments = points.slice(1).map((p, i) => segment(points[i], p));
  const choices = [preferred];
  for (const [x, y, dx, dy] of segments) {
    for (const side of [-1, 1]) {
      for (const fraction of [0.5, 0.25, 0.75, 0, 1]) {
        choices.push(dx ? [x + dx * fraction, y + side * (h / 2 + 10)]
          : [x + side * (w / 2 + 10), y + dy * fraction]);
      }
    }
  }
  // A long caption may have to sit just above or below a neighboring card.
  for (const [x, y, dx, dy] of boxes) {
    if (Math.abs(x + dx / 2 - preferred[0]) < (w + dx) / 2) {
      choices.push([preferred[0], y - h / 2 - 6], [preferred[0], y + dy + h / 2 + 6]);
    }
  }
  let best = preferred, cost = Infinity;
  for (const [x, y] of choices) {
    const rect: Box = [x - w / 2, y - h / 2, w, h];
    const distance = Math.min(...segments.map(([a, b, dx, dy]) =>
      Math.hypot(Math.max(a - x, x - a - dx, 0), Math.max(b - y, y - b - dy, 0))));
    let score = Math.hypot(x - preferred[0], y - preferred[1]) + 3 * Math.max(0, distance - 60);
    for (const box of boxes) if (intersects(rect, box)) score += 2000;
    for (const box of occupied) if (intersects(rect, box)) score += 500;
    for (const line of lines) if (intersects(rect, line)) score += 100;
    if (score < cost) {
      best = [x, y];
      cost = score;
    }
    if (!cost) break;
  }
  return best;
}

export function arrange(model: Model, positions: Positions): Model {
  const concepts = { ...model.concepts };
  const offsets: Positions = {};
  for (const [id, [x, y]] of Object.entries(positions)) {
    const item = concepts[id];
    const [left, top, width, height] = item.box;
    if (x === left && y === top) continue;
    concepts[id] = { ...item, box: [x, y, width, height] };
    offsets[id] = [x - left, y - top];
  }
  if (!Object.keys(offsets).length) return model;
  const boxes = Object.values(concepts).map(c => c.box);
  const relationships = model.relationships.map(link => {
    const [a, b] = link.entities;
    if (!offsets[a] && !offsets[b] && clear(link.points, boxes)) return link;
    const from = offsets[a] ?? zero, to = offsets[b] ?? zero;
    let points = stretch(link.points, from, to);
    if (link.ends[0] !== "subtype") {
      points = reconnect(points, concepts[a].box, concepts[b].box, boxes);
    }
    const delta = link.ends[0] === "subtype" ? from : midpoint(from, to);
    return { ...link, points, label_at: link.label_at && shift(link.label_at, delta) };
  });
  // Reserve space for unchanged captions before placing labels on moved links.
  const movedBoxes = Object.keys(offsets).map(id => concepts[id].box);
  const movedLines: Box[] = [];
  const lines = relationships.flatMap(({ points }, index) => {
    const segments = points.slice(1).map((point, i) => segment(points[i], point));
    if (points !== model.relationships[index].points) movedLines.push(...segments);
    return segments;
  });
  const occupied: Box[] = [];
  const pending: number[] = [];
  relationships.forEach((link, i) => {
    if (!link.label || !link.label_at) return;
    const rect = labelBox(link.label, link.label_at);
    if (link === model.relationships[i] && !movedBoxes.some(box => intersects(rect, box))
      && !movedLines.some(line => intersects(rect, line))) occupied.push(rect);
    else pending.push(i);
  });
  for (const i of pending) {
    const link = relationships[i];
    const at = caption(link, boxes, occupied, lines)!;
    occupied.push(labelBox(link.label!, at));
    relationships[i] = { ...link, label_at: at };
  }
  return { ...model, concepts, relationships };
}
