import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // leitet /api im Entwicklungsserver an das Backend weiter 
    proxy: { "/api": "http://localhost:8000" },
  },
});
