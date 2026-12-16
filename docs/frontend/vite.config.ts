import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  esbuild: { legalComments: "inline" },
  build: {
    license: { fileName: "licenses.json" },
    outDir: "../_static/explorer",
    emptyOutDir: false, // Sphinx also writes schema.json here.
    rollupOptions: {
      input: "src/main.tsx",
      output: {
        banner: "/*! PCDM (MPL-2.0) | Third-party notices: licenses.json | Source: https://casact.github.io/pcdm/licenses/ */",
        entryFileNames: "app.js",
        assetFileNames: (asset) => asset.names[0]?.endsWith(".css") ? "app.css" : "[name][extname]",
      },
    },
  },
});
