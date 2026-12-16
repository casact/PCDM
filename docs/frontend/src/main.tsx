import { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "@xyflow/react/dist/style.css";
import "./style.css";
import { Diagram } from "./Diagram";
import { RelatedAreas } from "./RelatedAreas";
import { ConceptMap } from "./ConceptMap";
import { SqlExamples } from "./SqlExamples";
import { CardinalityKey, CardinalityMark, endLabel, type Cardinality } from "./Cardinality";
import { connections, href, keyRole, subjectGraph, type Connection, type Pages, type Schema } from "./schema";

function FieldRelationship({ edge, schema, pages, onClose }: {
  edge: Connection; schema: Schema; pages: Pages; onClose: () => void;
}) {
  const { source, target, sourceHandle, targetHandle, data } = edge;
  const field = schema.tables[source].fields.find(f => f.id === sourceHandle)!;
  function endpoint(id: string, handle: string, other: string, end: Cardinality) {
    return <div className="pcdm-field">
      <small>{id === source && handle === sourceHandle ? "Foreign key" : "Referenced field"}</small>
      <b><a href={href(schema.tables[id], pages)} onClick={onClose}>{handle}</a></b>
      <div className="pcdm-count">
        <CardinalityMark kind={end} />
        {endLabel(end)} {end.endsWith("one") ? "row" : "rows"} per {other} row
      </div>
    </div>;
  }
  return <>
    <p>{field.definition}</p>
    {endpoint(source, sourceHandle, target, data.sourceEnd)}
    {endpoint(target, targetHandle, source, data.targetEnd)}
  </>;
}

interface Props {
  schema: Schema;
  domain: string;
  pages: Pages;
  entries: Record<string, string>;
}

function Explorer({ schema, domain, pages, entries }: Props) {
  const { tables, start } = schema.domains[domain];
  const readHash = () => {
    const hash = location.hash.slice(1);
    return tables.includes(hash) ? hash : start;
  };
  const [selected, setSelected] = useState(readHash);
  const [selectedEdge, selectEdge] = useState<string>();
  const [view, setView] = useState<"Fields" | "SQL">("Fields");
  const [revision, setRevision] = useState(0);
  const [showAll, setShowAll] = useState(false);
  const [fullscreen, setFullscreen] = useState(false);
  const container = useRef<HTMLDivElement>(null);
  const details = useRef<HTMLElement>(null);

  useEffect(() => {
    const change = () => setSelected(readHash());
    const resize = () => setFullscreen(document.fullscreenElement === container.current);
    window.addEventListener("hashchange", change);
    document.addEventListener("fullscreenchange", resize);
    return () => {
      window.removeEventListener("hashchange", change);
      document.removeEventListener("fullscreenchange", resize);
    };
  }, []);
  useEffect(() => selectEdge(undefined), [selected]);
  useEffect(() => { details.current?.scrollTo(0, 0); }, [selected, selectedEdge, view]);

  const table = schema.tables[selected];
  const graph = useMemo(() => subjectGraph(connections(schema), tables), [schema, tables]);
  const edges = graph.links.filter(edge => edge.source === selected || edge.target === selected);
  const relationship = graph.links.find(edge => edge.id === selectedEdge);
  const incoming = edges.filter(e => e.target === selected);
  function link(id: string, end: Cardinality) {
    const target = schema.tables[id.split(".")[0]];
    const url = href(target, pages);
    const label = target.domain === domain ? id : schema.domains[target.domain].name + " · " + id;
    return <>
      {url ? <a href={url}>{label}</a> : label}
      <small>{endLabel(end)} matching {end.endsWith("one") ? "row" : "rows"}</small>
    </>;
  }

  return (
    <div className="pcdm-explorer pcdm-tables" ref={container}>
      <div className="pcdm-toolbar">
        <RelatedAreas key={selected} schema={schema} pages={pages} graph={graph} selected={selected} />
        <label>Table
          <select value={selected} onChange={(event) => { location.hash = event.target.value; }}>
            {tables.map((id) => <option key={id}>{id}</option>)}
          </select>
        </label>
        <button aria-pressed={showAll} onClick={() => setShowAll(!showAll)}>
          {showAll ? "Show keys only" : "Show all fields"}
        </button>
        <button onClick={() => {
          selectEdge(undefined); setRevision(revision + 1);
        }}>Reset layout</button>
        {document.fullscreenEnabled && <button onClick={() => fullscreen
          ? document.exitFullscreen() : container.current?.requestFullscreen()}>
          {fullscreen ? "Exit fullscreen" : "Fullscreen"}
        </button>}
      </div>
      <div className="pcdm-body">
        <div className="pcdm-canvas">
          <Diagram key={revision + ":" + showAll} schema={schema} pages={pages}
            selectedEdge={selectedEdge} onSelectEdge={selectEdge}
            selected={selected} showAll={showAll} graph={graph} />
        </div>
        <aside ref={details} aria-label={relationship ? "Relationship details" : "Table details"} tabIndex={0}>
          <div className="pcdm-panel-header">
            <small>{relationship ? "Relationship" : "Table"}</small>
            <div role="group" aria-label="Side panel view">
              {(["Fields", "SQL"] as const).map(mode =>
                <button key={mode} type="button" aria-pressed={view === mode}
                  onClick={() => setView(mode)}>
                  <i className={mode === "Fields" ? "fa-solid fa-table-list" : "fa-solid fa-code"} aria-hidden="true" />
                  {mode}
                </button>)}
            </div>
          </div>
          <strong aria-live="polite">
            {relationship ? `${relationship.source} → ${relationship.target}` : selected}
          </strong>
          {view === "SQL" ? (
            <SqlExamples schema={schema} selected={selected} edges={edges} relationship={relationship} />
          ) : relationship ? (
            <FieldRelationship edge={relationship} schema={schema} pages={pages} onClose={() => selectEdge(undefined)} />
          ) : <>
            <p>{table.definition}</p>
            <p><a href={entries[selected]}>Open dictionary entry</a></p>
            {table.fields.map((field) => (
              <div className="pcdm-field" key={field.id}>
                <b>{field.name}</b>
                <small>{keyRole(field)} {field.type} · {field.nullable ? "Nullable" : "Required"}</small>
                {field.definition}
                {edges.filter(e => e.sourceHandle === field.id).map(e =>
                  <div key={e.id}>{link(e.targetHandle, e.data.targetEnd)}</div>)}
              </div>
            ))}
            {incoming.length > 0 && <div className="pcdm-field">
              <b>Referenced by</b>
              {incoming.map(e => <div key={e.id}>{link(e.sourceHandle, e.data.sourceEnd)}</div>)}
            </div>}
          </>}
          {relationship && <button className="pcdm-back" onClick={() => selectEdge(undefined)}>
            ← Back to {selected}
          </button>}
        </aside>
      </div>
      <CardinalityKey />
    </div>
  );
}

async function mount() {
  const response = await fetch(new URL(/* @vite-ignore */ "schema.json", import.meta.url));
  if (!response.ok) throw new Error(response.statusText);
  const schema: Schema = await response.json();
  document.querySelectorAll<HTMLElement>(".pcdm-diagram").forEach((container) => {
    const { domain, pages, entries, model } = container.dataset;
    const props = { schema, pages: JSON.parse(pages!), entries: JSON.parse(entries!) };
    createRoot(container).render(model
      ? <ConceptMap {...props} model={JSON.parse(model)} />
      : <Explorer {...props} domain={domain!} />
    );
  });
}

// Leave Sphinx's dictionary link in place if the schema cannot be fetched.
mount().catch(console.error);
