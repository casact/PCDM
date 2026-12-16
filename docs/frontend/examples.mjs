// Feed the browser's actual example queries to the SQLite integration check.
import { readFileSync } from "node:fs";
import { runnerImport } from "vite";

const { module: { connections } } = await runnerImport("./src/schema.ts");
const { module: { tableExamples, joinExamples } } = await runnerImport("./src/sql.ts");
const schema = JSON.parse(readFileSync(process.argv[2], "utf8"));
const examples = Object.values(schema.tables).flatMap(tableExamples);
for (const edge of connections(schema)) {
  for (const focus of new Set([edge.source, edge.target])) {
    examples.push(...joinExamples(schema, focus, edge));
  }
}
process.stdout.write(JSON.stringify(examples.map(example => example.sql)));
