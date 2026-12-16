import { useRef, useState, type PointerEvent, type ReactNode } from "react";
import { useReactFlow } from "@xyflow/react";
import { CardinalityKey, Endpoint, endLabel, type End } from "./Cardinality";
import { sheet, type Point } from "./conceptLayout";

export const categories = {
  focal: "Focal entity",
  major: "Major entity",
  business: "Business data",
  reference: "Master reference data",
  event: "Event or activity",
  money: "Financial data",
};

export function CategoryKey() {
  return (
    <div className="pcdm-category-key" role="group" aria-label="Concept categories">
      {Object.entries(categories).map(([kind, name]) =>
        <span key={kind} data-kind={kind}>{name}</span>)}
    </div>
  );
}

interface Concept {
  name: string;
  kind: keyof typeof categories;
  description: string;
  tables: string[];
  box: [number, number, number, number];
  grid_box: Concept["box"];
  category_box: Concept["box"];
}
interface Relationship {
  entities: [string, string];
  description: string;
  points: Point[];
  grid_points: Point[];
  category_points: Point[];
  ends: [End, End];
  color: "blue" | "red" | "black";
  dashed?: boolean;
  label?: string;
  label_at?: Point;
  grid_label_at?: Point;
  category_label_at?: Point;
}
export interface Model {
  version: string;
  overview: string;
  concepts: Record<string, Concept>;
  relationships: Relationship[];
  category_regions: Record<Concept["kind"], { points: Point[]; title: Point }>;
}

export const subtypeGroup = "relationship-agreement-subtypes";

export function relationshipId(link: Relationship) {
  return "relationship-" + link.entities.join("-");
}

function matches(link: Relationship, focus: string) {
  return link.entities.includes(focus) || relationshipId(link) === focus ||
    (focus === subtypeGroup && link.ends[0] === "subtype");
}

// Round only the bends, leaving at least 30 units for the endpoint notation.
function route(points: Point[]) {
  let path = "M" + points[0];
  for (let i = 1; i < points.length - 1; i++) {
    const [x, y] = points[i];
    const inset = ([a, b]: Point) => {
      const fraction = Math.min(0.5, 6 / Math.hypot(a - x, b - y));
      return [x + fraction * (a - x), y + fraction * (b - y)];
    };
    path += ` L${inset(points[i - 1])} Q${x},${y} ${inset(points[i + 1])}`;
  }
  return path + " L" + points.at(-1);
}

// Only the interactive map supplies a selection. Keep the homepage SVG static.
function RelationshipLink({ id, selected, name, path, children }: {
  id: string; selected?: string; name: string; path: string; children: ReactNode;
}) {
  if (selected === undefined) return <>{children}</>;
  return (
    <a href={"#" + id} className="pcdm-relationship nopan" aria-label={name}
      aria-current={selected === id ? "true" : undefined}>
      <path className="pcdm-hit" d={path} vectorEffect="non-scaling-stroke" />
      {children}
    </a>
  );
}

function Connector({ link, active, concepts, selected }: {
  link: Relationship; active: boolean; concepts: Model["concepts"]; selected?: string;
}) {
  const { points, ends, entities, label, label_at } = link;
  const path = route(points);
  const names = entities.map((id, i) => concepts[id].name + " (" + endLabel(ends[i]) + ")");
  const lines = label?.split("\n");
  return (
    <RelationshipLink id={relationshipId(link)} selected={selected} path={path}
      name={entities.map(id => concepts[id].name).join(" — ")}>
      <g className="pcdm-link" data-color={link.color} data-active={active}>
        <title>{names.join(" — ") + (lines ? " · " + lines.join(" ") : "")}</title>
        <path className="pcdm-clearance" d={path} />
        <path d={path} strokeDasharray={link.dashed ? "7 6" : undefined} />
        <Endpoint kind={ends[0]} at={points[0]} toward={points[1]} shared={points.length === 2} />
        <Endpoint kind={ends[1]} at={points.at(-1)!} toward={points.at(-2)!} shared={points.length === 2} />
        {lines && label_at && <text x={label_at[0]} y={label_at[1]}>
          {lines.map((line, i) => (
            <tspan key={i} x={label_at[0]} y={label_at[1]} dy={`${(i - (lines.length - 1) / 2) * 1.1}em`}>
              {i > 0 && " "}{line}
            </tspan>
          ))}
        </text>}
      </g>
    </RelationshipLink>
  );
}

function Connections({ model, focus = "", selected }: { model: Model; focus?: string; selected?: string }) {
  const { concepts, relationships } = model;
  const [, ay, , ah] = concepts.agreement.box;
  const [jx, jy] = relationships.find(r => r.ends[0] === "subtype")!.points[0];

  const subtypeActive = relationships.some((r) => r.ends[0] === "subtype" && matches(r, focus));
  const stem = `M0 ${ay + ah - jy} V0`;
  return (
    <>
      <line className="pcdm-event-divider" x1="40" x2="1452" y1="764" y2="764" stroke="var(--line)"
        vectorEffect="non-scaling-stroke" aria-hidden="true" />
      <g transform={`translate(${jx} ${jy})`}>
        <RelationshipLink id={subtypeGroup} selected={selected} path={stem} name="Agreement subtypes">
          <g className="pcdm-link" data-color="black" data-active={subtypeActive}>
            <title>Policy and Reinsurance Agreement are subtypes of Agreement</title>
            <path d={stem} />
            <path className="pcdm-junction" d="M-16 -24 A16 16 0 0 1 16 -24 Z" />
            <path d="M-8 -37 L6 -24 M8 -37 L-6 -24" />
          </g>
        </RelationshipLink>
      </g>
      {relationships.map((link) => <Connector key={link.entities.join("-")} link={link}
        selected={selected} concepts={concepts} active={matches(link, focus)} />)}
    </>
  );
}

// Sphinx renders this once at build time. The viewBox scales both the
// connectors and the HTML labels, preserving the same wrapping as the map.
export function ConceptPreview({ model }: { model: Model }) {
  return (
    <div className="pcdm-explorer pcdm-concept-map pcdm-preview">
      <CategoryKey />
      <div className="pcdm-scroll-hint">Scroll horizontally to see the full model →</div>
      <div className="pcdm-canvas" role="region" aria-label="Conceptual data model" tabIndex={0}>
        <svg className="pcdm-sheet" viewBox={`0 0 ${sheet.width} ${sheet.height}`}
          role="img" aria-label={model.overview}>
          <Connections model={model} />
          {Object.entries(model.concepts).map(([id, item]) => {
            const [x, y, width, height] = item.box;
            return (
              <foreignObject key={id} x={x} y={y} width={width} height={height}>
                <div className="pcdm-concept pcdm-card" data-kind={item.kind}>
                  <span>{item.name}</span>
                </div>
              </foreignObject>
            );
          })}
        </svg>
      </div>
      <CardinalityKey />
    </div>
  );
}

interface Props {
  model: Model;
  selected: string;
  preview: string | null;
  onPreview: (id: string | null) => void;
  onMove: (id: string, position: Point) => void;
}

export function ConceptDrawing({ model, selected, preview, onPreview, onMove }: Props) {
  const { getZoom } = useReactFlow();
  const drag = useRef<{ pointer: number; start: Point; origin: Point; moved: boolean } | null>(null);
  const [dragging, setDragging] = useState<string | null>(null);
  const focus = dragging ?? preview ?? selected;
  const { concepts, relationships } = model;
  function move(id: string, e: PointerEvent<HTMLAnchorElement>) {
    const state = drag.current;
    if (!state || state.pointer !== e.pointerId || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const dx = e.clientX - state.start[0], dy = e.clientY - state.start[1];
    if (!state.moved && Math.hypot(dx, dy) < 4) return;
    state.moved = true;
    setDragging(id);
    onMove(id, [state.origin[0] + dx / getZoom(), state.origin[1] + dy / getZoom()]);
  }
  const highlighted = new Set([focus]);
  for (const link of relationships) {
    if (matches(link, focus)) link.entities.forEach((id) => highlighted.add(id));
  }
  return (
    <div className="pcdm-sheet" style={sheet}>
      <svg width={sheet.width} height={sheet.height} className="pcdm-connections"
        aria-label="Concept relationships and cardinality">
        <g className="pcdm-regions" aria-hidden="true">
          {Object.entries(categories).map(([kind, name]) => {
            const { points, title: [x, y] } = model.category_regions[kind as Concept["kind"]];
            return <g key={kind} data-kind={kind}>
              <polygon points={points.join(" ")} />
              <text x={x} y={y}>{name}</text>
            </g>;
          })}
        </g>
        <Connections model={model} focus={focus} selected={selected} />
      </svg>
      {Object.entries(concepts).map(([id, item]) => {
        const [left, top, width, height] = item.box;
        return (
          <a key={id} href={"#concept-" + id} style={{ left, top, width, height }}
            className={`pcdm-concept pcdm-card nopan${selected === id ? " active" : ""}`}
            data-kind={item.kind} data-related={highlighted.has(id)}
            draggable={false} data-dragging={dragging === id}
            aria-description={categories[item.kind] + ". Shift and arrow keys move this box."}
            aria-current={selected === id ? "true" : undefined}
            onPointerDown={e => {
              if (!e.isPrimary || e.button !== 0) return;
              e.currentTarget.setPointerCapture(e.pointerId);
              drag.current = { pointer: e.pointerId, start: [e.clientX, e.clientY], origin: [left, top], moved: false };
            }}
            onPointerMove={e => move(id, e)}
            onPointerCancel={e => {
              if (drag.current?.pointer === e.pointerId) onMove(id, drag.current.origin);
            }}
            onLostPointerCapture={() => setDragging(null)}
            onClick={e => {
              if (e.detail && drag.current?.moved) e.preventDefault();
              drag.current = null;
            }}
            onKeyDown={e => {
              if (!e.shiftKey || !e.key.startsWith("Arrow")) return;
              e.preventDefault();
              const dx = e.key === "ArrowLeft" ? -10 : e.key === "ArrowRight" ? 10 : 0;
              const dy = e.key === "ArrowUp" ? -10 : e.key === "ArrowDown" ? 10 : 0;
              onMove(id, [left + dx, top + dy]);
            }}
            onMouseEnter={() => onPreview(id)} onMouseLeave={() => onPreview(null)}
            onFocus={() => onPreview(id)} onBlur={() => onPreview(null)}>
            <span>{item.name}</span>
          </a>
        );
      })}
    </div>
  );
}
