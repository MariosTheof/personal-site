import { defineConfig } from "astro/config";
import mdx from "@astrojs/mdx";
import sitemap from "@astrojs/sitemap";
import tailwind from "@astrojs/tailwind";
import vue from "@astrojs/vue";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

function rehypeLazyImages() {
  return function(tree) {
    function walk(node) {
      if (node.type === "element" && node.tagName === "img") {
        node.properties = node.properties || {};
        if (!node.properties.loading) node.properties.loading = "lazy";
      }
      (node.children || []).forEach(walk);
    }
    walk(tree);
  };
}

export default defineConfig({
  site: "https://marios.istos.dev",
  integrations: [mdx(), sitemap(), tailwind(), vue()],
  markdown: {
    remarkPlugins: [[remarkMath, { singleDollarTextMath: false }]],
    rehypePlugins: [rehypeKatex, rehypeLazyImages],
  },
  vite: {
    resolve: {
      alias: {
        "@": "/src",
        "@components": "/src/components",
        "@layouts": "/src/layouts", 
        "@lib": "/src/lib",
        "@consts": "/src/consts.ts"
      }
    }
  }
});
