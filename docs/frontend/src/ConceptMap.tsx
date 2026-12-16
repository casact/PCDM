import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Background, ReactFlow, ReactFlowProvider, ViewportPortal, useReactFlow, useStore,
} from "@xyflow/react";
import { href, type Pages, type Schema } from "./schema";
import { CardinalityKey, endLabel } from "./Cardinality";
import { categories, CategoryKey, ConceptDrawing, type Model } from "./ConceptDrawing";
import { arrange, gridLayout, interpolateLayout, layoutBounds, type Positions } from "./conceptLayout";
import "./concepts.css";

interface Props {
  schema: Schema;
  pages: Pages;
  entries: Record<string, string>;
  model: Model;
}

const duration = 520;
type Style = "relationships" | "grid";

function MapControls({ layout, selected, style, onToggle, onReset }: {
  layout: Model;
  selected: string;
  style: Style;
  onToggle: () => void;
  onReset?: () => void;
}) {
  const concept = layout.concepts[selected];
  const { zoomIn, zoomOut, setCenter, getViewport } = useReactFlow();
  const width = useStore((s) => s.width);
  const height = useStore((s) => s.height);
  const previous = useRef<{ width: number; height: number; name?: string; style: Style } | null>(null);
  const fit = useCallback((reset = false, animate = false) => {
    const [x, y, w, h] = layoutBounds(reset ? undefined : layout);
    setCenter(x + w / 2, y + h / 2, {
      zoom: Math.min(width / w, height / h),
      duration: animate && !window.matchMedia("(prefers-reduced-motion: reduce)").matches ? duration : 0,
      interpolate: "linear",
    });
  }, [layout, width, height, setCenter]);

  useEffect(() => {
    if (!width || !height) return;
    const resized = width !== previous.current?.width || height !== previous.current?.height;
    const switched = previous.current !== null && style !== previous.current.style;
    // Moving a box should never recenter the viewport under the pointer.
    if (!resized && !switched && concept?.name === previous.current?.name) return;
    previous.current = { width, height, name: concept?.name, style };
    if (resized || switched || !concept) {
      fit(false, switched);
      return;
    }
    // Leave the user's viewport alone unless navigation takes them off screen.
    const [left, top, w, h] = concept.box;
    const { x, y, zoom } = getViewport();
    if (left * zoom + x < 0 || (left + w) * zoom + x > width ||
        top * zoom + y < 0 || (top + h) * zoom + y > height) {
      setCenter(left + w / 2, top + h / 2, {
        zoom: Math.min(zoom, (width - 32) / w, (height - 32) / h),
      });
    }
  }, [concept, width, height, style, fit, getViewport, setCenter]);
  return (
    <div className="pcdm-map-controls">
      <button aria-label="Zoom out" onClick={() => zoomOut()}>−</button>
      <button aria-label="Zoom in" onClick={() => zoomIn()}>+</button>
      <button onClick={() => fit()}>Fit model</button>
      <button className="pcdm-layout-toggle" aria-pressed={style === "grid"} onClick={onToggle}
        title={style === "grid" ? "Switch to relationship layout" : "Switch to grid layout"}>
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor"
          strokeWidth="1.4" aria-hidden="true">
          <path d="M1 1h5.5v5.5H1z M9.5 1H15v5.5H9.5z M1 9.5h5.5V15H1z M9.5 9.5H15V15H9.5z" />
        </svg>
        Grid layout
      </button>
      <button disabled={!onReset} onClick={() => { onReset?.(); fit(true); }}>Reset layout</button>
    </div>
  );
}

export function ConceptMap(props: Props) {
  return <ReactFlowProvider><MapView {...props} /></ReactFlowProvider>;
}

function MapView({ schema, pages, entries, model }: Props) {
  const { concepts, relationships } = model;
  function readSelection() {
    const key = location.hash.replace(/^#concept-/, "");
    return Object.hasOwn(concepts, key) ? key : "";
  }
  const [selected, select] = useState(readSelection);
  const [preview, setPreview] = useState<string | null>(null);
  const [style, setStyle] = useState<Style>("relationships");
  const [positions, setPositions] = useState<Record<Style, Positions>>({ relationships: {}, grid: {} });
  const grid = useMemo(() => gridLayout(model), [model]);
  const base = style === "grid" ? grid : model;
  const layout = useMemo(() => arrange(base, positions[style]), [base, positions, style]);
  const [frame, setFrame] = useState<Model | null>(null);
  const animation = useRef(0);
  useEffect(() => () => cancelAnimationFrame(animation.current), []);

  function toggleLayout() {
    const next = style === "grid" ? "relationships" : "grid";
    cancelAnimationFrame(animation.current);
    setStyle(next);
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setFrame(null);
      return;
    }
    // If the user switches back mid-transition, continue from the visible frame.
    const from = frame ?? layout;
    const to = arrange(next === "grid" ? grid : model, positions[next]);
    const start = performance.now();
    setFrame(from);
    function tick(now: number) {
      const t = Math.max(0, (now - start) / duration);
      if (t >= 1) {
        setFrame(null);
        return;
      }
      setFrame(interpolateLayout(from, to, t * t * (3 - 2 * t)));
      animation.current = requestAnimationFrame(tick);
    }
    animation.current = requestAnimationFrame(tick);
  }
  const [fullscreen, setFullscreen] = useState(false);
  const container = useRef<HTMLDivElement>(null);
  const details = useRef<HTMLElement>(null);
  useEffect(() => {
    const change = () => { select(readSelection()); setPreview(null); };
    const resize = () => setFullscreen(document.fullscreenElement === container.current);
    window.addEventListener("hashchange", change);
    document.addEventListener("fullscreenchange", resize);
    return () => {
      window.removeEventListener("hashchange", change);
      document.removeEventListener("fullscreenchange", resize);
    };
  }, []);
  useEffect(() => { details.current?.scrollTo(0, 0); }, [selected]);

  const current = concepts[selected];
  const related = relationships.filter((r) => r.entities.includes(selected));
  const mainTable = current && schema.tables[current.tables[0]];
  const diagram = mainTable && href(mainTable, pages);

  return (
    <div className="pcdm-explorer pcdm-concept-map" ref={container}>
      <div className="pcdm-toolbar">
        <label>Concept
          <select value={selected} onChange={(e) => {
            location.hash = e.target.value ? "concept-" + e.target.value : "model-overview";
          }}>
            <option value="">All concepts</option>
            {Object.keys(concepts).sort().map((id) =>
              <option key={id} value={id}>{concepts[id].name}</option>)}
          </select>
        </label>
        <MapControls layout={layout} selected={selected} style={style} onToggle={toggleLayout}
          onReset={!frame && layout !== base ? () => setPositions({ ...positions, [style]: {} }) : undefined} />
        {document.fullscreenEnabled && <button onClick={() => fullscreen
          ? document.exitFullscreen() : container.current?.requestFullscreen()}>
          {fullscreen ? "Exit fullscreen" : "Fullscreen"}
        </button>}
      </div>
      <CategoryKey />
      <div className="pcdm-body">
        <div className="pcdm-canvas" data-layout={style} data-transitioning={!!frame}>
          <ReactFlow zoomOnScroll={false} preventScrolling={false}
            minZoom={0.06} maxZoom={2.5} aria-label="Conceptual data model">
            <Background />
            <ViewportPortal>
              <ConceptDrawing model={frame ?? layout} selected={selected} preview={preview} onPreview={setPreview}
                onMove={(id, position) => setPositions(prev => ({
                  ...prev, [style]: { ...prev[style], [id]: position },
                }))} />
            </ViewportPortal>
          </ReactFlow>
        </div>
        <aside ref={details} aria-label="Concept details" tabIndex={0}>
          {current && <small data-kind={current.kind}>{categories[current.kind]}</small>}
          <strong aria-live="polite">{current ? current.name : `Version ${model.version}`}</strong>
          <p>{current ? current.description : model.overview}</p>
          {current ? <>
            {diagram && <p><a href={diagram}>
              Open {schema.domains[mainTable.domain].name} diagram →
            </a></p>}
            {current.tables.length > 0 && <div className="pcdm-field">
              <b>Related tables</b>
              <ul>{current.tables.map((id) => (
                <li key={id}>{entries[id] ? <a href={entries[id]}>{id}</a> : <code>{id}</code>}</li>
              ))}</ul>
            </div>}
            <div className="pcdm-field">
              <b>Relationships ({related.length})</b>
              {related.map(({ entities: [a, b], description, ends }) => {
                const id = a === selected ? b : a;
                return <div key={id} className="pcdm-relation">
                  <a href={"#concept-" + id}>{concepts[id].name}</a>
                  <small>{endLabel(ends[a === selected ? 1 : 0])}</small>
                  <div>{description}</div>
                </div>;
              })}
            </div>
          </> : <div className="pcdm-field">
            <b>Explore the model</b>
            <ul className="pcdm-instructions">
              <li>Select a concept on the map or in the menu to see its definition, tables and relationships.</li>
              <li>Match the symbols at each end of a line to the key below.</li>
              <li>Drag boxes to move them. Drag the background to pan.</li>
              <li>Choose All concepts for this overview.</li>
            </ul>
          </div>}
        </aside>
      </div>
      <CardinalityKey />
    </div>
  );
}
