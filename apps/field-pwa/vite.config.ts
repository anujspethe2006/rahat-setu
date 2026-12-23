import { defineConfig } from "vite";

export default defineConfig({
  base: "/pwa/",
  build: {
    outDir: "dist",
    assetsInlineLimit: 8192,
    minify: "esbuild",
  },
});
