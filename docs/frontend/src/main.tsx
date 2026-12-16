import { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "@xyflow/react/dist/style.css";
import "./style.css";
import { Diagram } from "./Diagram";
import { ConceptMap } from "./ConceptMap";
import { CardinalityKey, endLabel, type Cardinality } from "./Cardinality";
import { connections, href, keyRole, type Pages, type Schema } from "./schema";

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
  useEffect(() => { details.current?.scrollTo(0, 0); }, [selected]);

  const table = schema.tables[selected];
  const edges = useMemo(() => connections(schema, selected), [schema, selected]);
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
        <label>Table
          <select value={selected} onChange={(event) => { location.hash = event.target.value; }}>
            {tables.map((id) => <option key={id}>{id}</option>)}
          </select>
        </label>
        <button aria-pressed={showAll} onClick={() => setShowAll(!showAll)}>
          {showAll ? "Show keys only" : "Show all fields"}
        </button>
        <button onClick={() => setRevision(revision + 1)}>Reset layout</button>
        {document.fullscreenEnabled && <button onClick={() => fullscreen
          ? document.exitFullscreen() : container.current?.requestFullscreen()}>
          {fullscreen ? "Exit fullscreen" : "Fullscreen"}
        </button>}
      </div>
      <div className="pcdm-body">
        <div className="pcdm-canvas">
          <Diagram key={selected + revision + showAll} schema={schema} pages={pages}
            selected={selected} showAll={showAll} connections={edges} />
        </div>
        <aside ref={details} aria-label="Table details" tabIndex={0}>
          <strong aria-live="polite">{selected}</strong>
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
