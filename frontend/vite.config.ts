import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In dev, the Vite server runs on 5173 and proxies API calls to the FastAPI
// backend on 7077. In production the frontend is built to dist/ and served
// directly by the backend on 7077.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:7077",
    },
  },
  build: {
    outDir: "dist",
  },
});
