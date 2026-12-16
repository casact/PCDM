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

// Show one hop in both directions, including tables in other subject areas.
export function connections(schema: Schema, selected: string) {
  return Object.values(schema.tables).flatMap((table) =>
    table.fields.flatMap((field) =>
      field.references.flatMap((ref) => {
        const target = ref.split(".")[0];
        if (table.id !== selected && target !== selected) return [];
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
