import { useEffect, useRef, useState } from "react";
import { href, relatedAreas, type Pages, type Schema, type subjectGraph } from "./schema";

export function RelatedAreas({ schema, pages, graph, selected }: {
  schema: Schema; pages: Pages; graph: ReturnType<typeof subjectGraph>; selected: string;
}) {
  const [open, setOpen] = useState(false);
  const container = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return;
    function closeOutside(event: Event) {
      if (!container.current?.contains(event.target as Node)) setOpen(false);
    }
    document.addEventListener("pointerdown", closeOutside);
    document.addEventListener("focusin", closeOutside);
    return () => {
      document.removeEventListener("pointerdown", closeOutside);
      document.removeEventListener("focusin", closeOutside);
    };
  }, [open]);

  const areas = relatedAreas(schema, graph, selected);
  if (!areas.length) return null;
  const current = schema.domains[schema.tables[selected].domain].name;
  return <div className="pcdm-related" ref={container} onKeyDown={event => {
    if (event.key === "Escape" && open) {
      event.stopPropagation();
      setOpen(false);
      trigger.current?.focus();
    }
  }}>
    <button type="button" ref={trigger} aria-expanded={open} onClick={() => setOpen(!open)}>
      Related areas <i className="fa-solid fa-chevron-down" aria-hidden="true" />
    </button>
    {open && <nav aria-label="Related subject areas">
      {[true, false].map(direct => {
        const group = areas.filter(area => area.direct === direct);
        if (!group.length) return null;
        return <div key={String(direct)}>
          <small>{direct ? `Linked to ${selected}` : `Across ${current}`}</small>
          {group.map(({ domain, name, targets }) => targets.length === 1 ?
            <a key={domain} href={href(schema.tables[targets[0]], pages)}>
              <b>{name}</b> <span>{targets[0]}</span>
            </a> :
            <details key={domain}>
              <summary><b>{name}</b> <span>{targets.length} tables</span></summary>
              <a href={pages[domain]}>Open {name} diagram</a>
              {targets.map(id => <a key={id} href={href(schema.tables[id], pages)}>{id}</a>)}
            </details>)}
        </div>;
      })}
    </nav>}
  </div>;
}
