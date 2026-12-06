import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The Django API runs on :8000 in development; the dev server forwards /api to it.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
  preview: { port: 4173, proxy: { "/api": "http://127.0.0.1:8000" } },
  build: { outDir: "dist", sourcemap: true, chunkSizeWarningLimit: 900 },
});
