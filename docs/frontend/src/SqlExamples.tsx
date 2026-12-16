import { useEffect, useRef, useState } from "react";
import type { Connection, Schema } from "./schema";
import { joinExamples, tableExamples, type Example } from "./sql";

function Query({ example }: { example: Example }) {
  const code = useRef<HTMLElement>(null);
  const [status, setStatus] = useState("Copy");
  useEffect(() => {
    if (status === "Copy") return;
    const timer = setTimeout(() => setStatus("Copy"), 2000);
    return () => clearTimeout(timer);
  }, [status]);

  async function copy() {
    try {
      await navigator.clipboard.writeText(example.sql);
      setStatus("Copied");
    } catch {
      // Leave the statement selected for manual copying if clipboard access is blocked.
      if (code.current) window.getSelection()?.selectAllChildren(code.current);
      setStatus("Copy manually");
    }
  }

  return <div className="pcdm-query">
    <div>
      <b>{example.title}</b>
      <button type="button" onClick={copy} aria-live="polite">{status}</button>
    </div>
    <p>{example.description}</p>
    <pre><code ref={code}>{example.sql}</code></pre>
  </div>;
}

export function SqlExamples({ schema, selected, edges, relationship }: {
  schema: Schema; selected: string; edges: Connection[]; relationship?: Connection;
}) {
  const edge = relationship ?? edges.find(item => item.source === selected) ?? edges[0];
  const joins = edge ? joinExamples(schema, selected, edge) : [];
  const examples = relationship ? joins : [...tableExamples(schema.tables[selected]), ...joins.slice(0, 1)];
  return <>
    {!relationship && edges.length > 0 && <p>Select a relationship line to see SQL for that join.</p>}
    {examples.map(example => <Query key={example.sql} example={example} />)}
  </>;
}
