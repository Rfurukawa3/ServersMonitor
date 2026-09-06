import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

// https://vite.dev/config/
export default defineConfig({
  base: "/ServersMonitor/",
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          "vendor-react": ["react", "react-dom"],
          "vendor-ui": ["recharts", "lucide-react"],
          "vendor-utils": ["axios", "date-fns", "clsx", "tailwind-merge"],
        },
      },
    },
  },
  server: {
    proxy: {
      "/ServersMonitor/api": {
        target: "http://localhost:8025",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/ServersMonitor\/api/, "/api"),
      },
      "/api": {
        target: "http://localhost:8025",
        changeOrigin: true,
      },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: "./vitest.setup.ts",
  },
});
