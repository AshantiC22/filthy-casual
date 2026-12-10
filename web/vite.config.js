import { copyFileSync } from "node:fs";
import { resolve } from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Compiled canvas pages point at images as "/img/…". Under a base path (GitHub Pages serves
// the demo from /filthy-casual/) those need the prefix too, in JSX strings and in CSS.
function publicBase() {
  let base = "/";
  return {
    name: "fc-public-base",
    enforce: "pre",
    configResolved(c) { base = c.base; },
    transform(code, id) {
      if (base === "/" || !/[\\/]src[\\/]dc[\\/][^\\/]+\.(jsx|css)$/.test(id)) return null;
      return { code: code.replace(/(["'`(])\/img\//g, `$1${base}img/`), map: null };
    },
  };
}

// GitHub Pages has no server: 404.html = index.html lets deep links (/filthy-casual/shop) load the app,
// and noindex keeps the demo out of search results until the real store launches on its own domain.
function githubPages() {
  let outDir = "dist";
  return {
    name: "fc-github-pages",
    configResolved(c) { outDir = resolve(c.root, c.build.outDir); },
    transformIndexHtml: (html) => html.replace("</head>", '  <meta name="robots" content="noindex" />\n  </head>'),
    closeBundle() { copyFileSync(resolve(outDir, "index.html"), resolve(outDir, "404.html")); },
  };
}

// AWS showcase build (Lesson 3: S3 + CloudFront): same demo as Pages, served from the domain root.
// CloudFront's custom error responses do the 404 -> index.html job, so only noindex is added here.
function noindex() {
  return {
    name: "fc-noindex",
    transformIndexHtml: (html) => html.replace("</head>", '  <meta name="robots" content="noindex" />\n  </head>'),
  };
}

// The Django API runs on :8000 in development; the dev server forwards /api to it.
export default defineConfig(({ mode }) => {
  const pages = mode === "pages";
  const showcase = mode === "showcase";
  return {
    base: pages ? "/filthy-casual/" : "/",
    plugins: [react(), publicBase(), pages && githubPages(), showcase && noindex()].filter(Boolean),
    server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
    preview: { port: 4173, proxy: { "/api": "http://127.0.0.1:8000" } },
    build: { outDir: pages ? "dist-pages" : showcase ? "dist-showcase" : "dist", sourcemap: !pages && !showcase, chunkSizeWarningLimit: 900 },
  };
});
