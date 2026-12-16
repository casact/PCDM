import { readFileSync } from "node:fs";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { runnerImport } from "vite";

const model = JSON.parse(readFileSync(0, "utf8"));
const { module: { ConceptPreview } } = await runnerImport("./src/ConceptDrawing.tsx");
process.stdout.write(renderToStaticMarkup(createElement(ConceptPreview, { model })));
