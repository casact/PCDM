import type { Connection, Schema, Table } from "./schema";

export interface Example {
  title: string;
  description: string;
  sql: string;
}

function primaryKey(table: Table) {
  return table.fields.find(field => field.primary_key)!.name;
}

export function tableExamples(table: Table): Example[] {
  const columns = table.fields.slice(0, 5).map(field => field.name);
  const group = table.fields.find(field => !field.unique && field.name.endsWith("_code"))
    ?? table.fields.find(field => !field.unique && field.references.length);
  return [
    {
      title: "Preview rows",
      description: "Show up to ten rows in primary key order.",
      sql: `SELECT
  ${columns.join(",\n  ")}
FROM ${table.id}
ORDER BY ${primaryKey(table)}
LIMIT 10;`,
    },
    group ? {
      title: "Count by value",
      description: `Find the ten most common values of ${group.name}.${group.nullable ? " Missing values form one group." : ""}`,
      sql: `SELECT
  ${group.name},
  COUNT(*) AS row_count
FROM ${table.id}
GROUP BY ${group.name}
ORDER BY row_count DESC
LIMIT 10;`,
    } : {
      title: "Count rows",
      description: "Count all records in this table.",
      sql: `SELECT COUNT(*) AS row_count\nFROM ${table.id};`,
    },
  ];
}

export function joinExamples(schema: Schema, focus: string, edge: Connection): Example[] {
  // A distant relationship can join two tables other than the focused one.
  const selected = focus === edge.target ? edge.target : edge.source;
  const forward = selected === edge.source;
  const other = forward ? edge.target : edge.source;
  const left = (forward ? edge.sourceHandle : edge.targetHandle).split(".")[1];
  const right = (forward ? edge.targetHandle : edge.sourceHandle).split(".")[1];
  const key = primaryKey(schema.tables[selected]);
  const relatedKey = primaryKey(schema.tables[other]);
  const join = `FROM ${selected} AS a
LEFT JOIN ${other} AS b
  ON a.${left}
   = b.${right}`;
  return [
    {
      title: "Join related rows",
      description: `Match ${selected} to ${other}. If no row matches, related_id is NULL.`,
      sql: `SELECT
  a.*,
  b.${relatedKey}
    AS related_id
${join}
LIMIT 10;`,
    },
    {
      title: "Count matches per row",
      description: `Count matching ${other} rows for each ${selected} record, including zero matches.`,
      sql: `SELECT
  a.${key},
  COUNT(b.${right})
    AS matches
${join}
GROUP BY a.${key}
ORDER BY matches DESC
LIMIT 10;`,
    },
  ];
}
