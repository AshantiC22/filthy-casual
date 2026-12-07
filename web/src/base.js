// Where the site lives. "/" locally and on AWS; "/filthy-casual/" on the GitHub Pages demo
// (vite.config.js sets it per build mode). Vite replaces import.meta.env at build time.
const ENV = import.meta.env || {};

export const BASE = ENV.BASE_URL || "/";
export const ROUTER_BASENAME = BASE === "/" ? undefined : BASE.replace(/\/$/, "");
/** The public demo build: no API, no payments (see .env.pages). */
export const SHOWCASE = ENV.VITE_SHOWCASE === "1";

/** "/shop" -> "/filthy-casual/shop" under a base path. Hash, relative and external links pass through. */
export function withBase(path) {
  if (BASE === "/" || typeof path !== "string" || !path.startsWith("/") || path.startsWith("//")) return path;
  return BASE + path.slice(1);
}

/** The reverse, for client-side navigation: "/filthy-casual/shop" -> "/shop". */
export function stripBase(path) {
  if (BASE === "/" || typeof path !== "string") return path;
  if (path === ROUTER_BASENAME) return "/";
  return path.startsWith(BASE) ? "/" + path.slice(BASE.length) : path;
}
