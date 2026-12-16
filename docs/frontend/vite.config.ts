import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  build: {
    outDir: "../_static/explorer",
    emptyOutDir: false, // Sphinx also writes schema.json here.
    rollupOptions: {
      input: "src/main.tsx",
      output: {
        entryFileNames: "app.js",
        assetFileNames: (asset) => asset.names[0]?.endsWith(".css") ? "app.css" : "[name][extname]",
      },
    },
  },
});
