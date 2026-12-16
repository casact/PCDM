import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Background, ReactFlow, ReactFlowProvider, ViewportPortal, useReactFlow, useStore,
} from "@xyflow/react";
import { href, type Pages, type Schema } from "./schema";
import { CardinalityKey, CardinalityMark, endLabel, type End } from "./Cardinality";
import { categories, CategoryKey, ConceptDrawing, relationshipId, subtypeGroup, type Model } from "./ConceptDrawing";
import { alternateLayout, arrange, interpolateLayout, layoutBounds, type Positions } from "./conceptLayout";
import "./concepts.css";

interface Props {
  schema: Schema;
  pages: Pages;
  entries: Record<string, string>;
  model: Model;
}

const duration = 520;
type Style = "relationships" | "grid" | "category";

function MapControls({ layout, selected, style, onLayout, onReset }: {
  layout: Model;
  selected: string;
  style: Style;
  onLayout: (style: Style) => void;
  onReset: () => void;
}) {
  const concept = layout.concepts[selected];
  const { zoomIn, zoomOut, setCenter, getViewport } = useReactFlow();
  const width = useStore((s) => s.width);
  const height = useStore((s) => s.height);
  const previous = useRef<{ width: number; height: number; selected: string; style: Style } | null>(null);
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
    if (!resized && !switched && selected === previous.current?.selected) return;
    previous.current = { width, height, selected, style };
    if (resized || switched || !selected) {
      fit(false, switched);
      return;
    }
    if (!concept) return;
    // Leave the user's viewport alone unless navigation takes them off screen.
    const [left, top, w, h] = concept.box;
    const { x, y, zoom } = getViewport();
    if (left * zoom + x < 0 || (left + w) * zoom + x > width ||
        top * zoom + y < 0 || (top + h) * zoom + y > height) {
      setCenter(left + w / 2, top + h / 2, {
        zoom: Math.min(zoom, (width - 32) / w, (height - 32) / h),
      });
    }
  }, [concept, selected, width, height, style, fit, getViewport, setCenter]);
  return (
    <div className="pcdm-map-controls">
      <button aria-label="Zoom out" onClick={() => zoomOut()}>−</button>
      <button aria-label="Zoom in" onClick={() => zoomIn()}>+</button>
      <button onClick={() => fit()}>Fit model</button>
      <select className="pcdm-layout-select" aria-label="Layout" value={style}
        onChange={event => onLayout(event.target.value as Style)}>
        <option value="relationships">Relationships</option>
        <option value="grid">Grid</option>
        <option value="category">By category</option>
      </select>
      <button onClick={() => { onReset(); fit(true); }}>Reset layout</button>
    </div>
  );
}

export function ConceptMap(props: Props) {
  return <ReactFlowProvider><MapView {...props} /></ReactFlowProvider>;
}

function RelationshipDetails({ model, links }: { model: Model; links: Model["relationships"] }) {
  const { concepts } = model;
  const [first] = links;
  const title = links.length > 1 ? "Agreement subtypes" :
    first.entities.map(id => concepts[id].name).join(" — ");
  function endpoint(id: string, other: string, end: End) {
    return <div className="pcdm-field" key={id}>
      <b><a href={"#concept-" + id}>{concepts[id].name}</a></b>
      {end === "plain" || end === "subtype" ? <small>{endLabel(end)}</small> :
        <div className="pcdm-count">
          <CardinalityMark kind={end} />
          {endLabel(end)} per {concepts[other].name}
        </div>}
    </div>;
  }
  return <>
    <small>Relationship</small>
    <strong aria-live="polite">{title}</strong>
    <p>{links.map(link => link.description).join(" ")}</p>
    {/* Both subtype branches share the Agreement end of the junction. */}
    {endpoint(first.entities[0], first.entities[1], first.ends[0])}
    {links.map(({ entities: [a, b], ends }) => endpoint(b, a, ends[1]))}
    <a href="#model-overview">All concepts</a>
  </>;
}

function MapView({ schema, pages, entries, model }: Props) {
  const { concepts, relationships } = model;
  function readSelection() {
    const hash = location.hash.slice(1);
    if (hash === subtypeGroup || relationships.some(link => relationshipId(link) === hash)) return hash;
    const key = hash.replace(/^concept-/, "");
    return Object.hasOwn(concepts, key) ? key : "";
  }
  const [selected, select] = useState(readSelection);
  const [preview, setPreview] = useState<string | null>(null);
  const [style, setStyle] = useState<Style>("relationships");
  const [positions, setPositions] = useState<Record<Style, Positions>>({ relationships: {}, grid: {}, category: {} });
  const layouts = useMemo(() => ({
    relationships: model, grid: alternateLayout(model, "grid"), category: alternateLayout(model, "category"),
  }), [model]);
  const base = layouts[style];
  const layout = useMemo(() => arrange(base, positions[style]), [base, positions, style]);
  const [frame, setFrame] = useState<Model | null>(null);
  const animation = useRef(0);
  useEffect(() => () => cancelAnimationFrame(animation.current), []);

  function resetLayout() {
    cancelAnimationFrame(animation.current);
    setFrame(null);
    setPositions(prev => ({ ...prev, [style]: {} }));
  }

  function changeLayout(next: Style) {
    cancelAnimationFrame(animation.current);
    setStyle(next);
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setFrame(null);
      return;
    }
    // If the user switches back mid-transition, continue from the visible frame.
    const from = frame ?? layout;
    const to = arrange(layouts[next], positions[next]);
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
  const selectedLinks = relationships.filter(link => selected === subtypeGroup
    ? link.ends[0] === "subtype" : relationshipId(link) === selected);
  const hasRelationship = selectedLinks.length > 0;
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
            {hasRelationship && <option value={selected} disabled>Relationship selected</option>}
            {Object.keys(concepts).sort().map((id) =>
              <option key={id} value={id}>{concepts[id].name}</option>)}
          </select>
        </label>
        <MapControls layout={layout} selected={selected} style={style} onLayout={changeLayout}
          onReset={resetLayout} />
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
        <aside ref={details} aria-label={hasRelationship ? "Relationship details" : "Concept details"} tabIndex={0}>
          {hasRelationship ? <RelationshipDetails model={model} links={selectedLinks} /> : <>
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
                <li>Select a line or its label to see the relationship and how many matches are possible in each direction.</li>
                <li>Choose <b>By category</b> in the Layout menu to group concepts in shaded regions.</li>
                <li>Drag boxes to move them. Drag the background to pan.</li>
                <li>Choose All concepts for this overview.</li>
              </ul>
            </div>}
          </>}
        </aside>
      </div>
      <CardinalityKey />
    </div>
  );
}
