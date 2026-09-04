import { defineConfig } from "vite";

// Static replica of altisimawinery.com. Every page is pre-rendered HTML:
// the homepage is the Vite entry (index.html); all other pages and the
// WordPress asset tree live in public/ and are copied verbatim to dist.
export default defineConfig({
  build: {
    // The WP asset tree is large; keep rollup from inlining anything.
    assetsInlineLimit: 0,
  },
});
