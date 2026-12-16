import type { Cardinality } from "./Cardinality";

export interface Field {
  id: string;
  name: string;
  type: string;
  nullable: boolean;
  primary_key: boolean;
  unique: boolean;
  references: string[];
  definition: string | null;
}

export interface Table {
  id: string;
  domain: string;
  definition: string | null;
  fields: Field[];
}

export interface Schema {
  domains: Record<string, { name: string; start: string; tables: string[] }>;
  tables: Record<string, Table>;
}

export type Pages = Record<string, string>;

export function href(table: Table, pages: Pages) {
  if (Object.hasOwn(pages, table.domain)) return pages[table.domain] + "#" + table.id;
}

export function keyRole(field: Field) {
  return [field.primary_key && "PK", field.references.length && "FK"].filter(Boolean).join(" ");
}

// A foreign key never requires its parent to have a child. Its nullability
// controls the minimum at the referenced end, independently of uniqueness.
export function cardinality(field: Field, referenced: Field): {
  sourceEnd: Cardinality; targetEnd: Cardinality;
} {
  return {
    sourceEnd: field.unique ? "optional-one" : "optional-many",
    targetEnd: referenced.unique
      ? (field.nullable ? "optional-one" : "one")
      : (field.nullable ? "optional-many" : "many"),
  };
}

export function connections(schema: Schema, selected?: string) {
  return Object.values(schema.tables).flatMap((table) =>
    table.fields.flatMap((field) =>
      field.references.flatMap((ref) => {
        const target = ref.split(".")[0];
        if (selected && table.id !== selected && target !== selected) return [];
        const referenced = schema.tables[target].fields.find(f => f.id === ref)!;
        return [{
          id: field.id + "->" + ref,
          source: table.id,
          sourceHandle: field.id,
          target,
          targetHandle: ref,
          data: cardinality(field, referenced),
        }];
      }),
    ),
  );
}

export type Connection = ReturnType<typeof connections>[number];

export function neighbors(links: Connection[], id: string) {
  const tables = new Set<string>();
  for (const { source, target } of links) {
    if (source === id) tables.add(target);
    if (target === id) tables.add(source);
  }
  tables.delete(id);
  return tables;
}

// Keep the map fixed as focus moves. Include every table in the subject
// and follow foreign keys in both directions up to its boundary.
export function subjectGraph(links: Connection[], tables: string[]) {
  const members = new Set(tables);
  const relationships = links.filter(e => members.has(e.source) || members.has(e.target));
  const ids = new Set([...tables, ...relationships.flatMap(e => [e.source, e.target])]);
  return { ids, links: relationships };
}

// The subject graph includes both incoming and outgoing foreign keys.
// Prefer destinations reachable from the selected table in each area.
export function relatedAreas(schema: Schema, graph: ReturnType<typeof subjectGraph>, selected: string) {
  const current = schema.tables[selected].domain;
  const direct = neighbors(graph.links, selected);
  const areas = new Map<string, string[]>();
  for (const id of graph.ids) {
    const { domain } = schema.tables[id];
    if (domain === current) continue;
    if (!areas.has(domain)) areas.set(domain, []);
    areas.get(domain)!.push(id);
  }
  return Array.from(areas, ([domain, ids]) => {
    const nearby = ids.filter(id => direct.has(id));
    return {
      domain, name: schema.domains[domain].name, direct: nearby.length > 0,
      targets: (nearby.length ? nearby : ids).sort(),
    };
  }).sort((a, b) => a.name.localeCompare(b.name));
}
