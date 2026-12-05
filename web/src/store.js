// FILTHY CASUAL — client store for the React build.
// One external store for bag, wishlist and newsletter state, read with React's useSyncExternalStore.
// Cycle: hydrate (localStorage) -> render -> optimistic mutate -> persist (debounced)
//        -> sync to the API -> keep the server's answer (or roll back) -> broadcast to other tabs.
// The bag rules themselves live in ./lib/cart.js (pure, unit tested); this file only holds state.
import { useSyncExternalStore, useCallback } from "react";
import { addItem, setQty, bagTotals, freeShippingProgress, serialize, deserialize } from "./lib/cart.js";

const KEY = "fc.store.v1";
const empty = () => ({ bag: new Map(), wish: new Set(), sub: "" });

let state = hydrate();
const listeners = new Set();
let saveTimer = 0;

function hydrate() {
  if (typeof window === "undefined") return empty(); // server render: start empty, hydrate on the client
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return empty();
    const d = JSON.parse(raw);
    return { bag: deserialize(JSON.stringify(d.bag ?? {})), wish: new Set(d.wish ?? []), sub: d.sub ?? "" };
  } catch {
    return empty();
  }
}

function persist() {
  // Debounce: several quick changes cost one write, 250 ms after the last one.
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    try {
      localStorage.setItem(KEY, JSON.stringify({ v: 1, bag: JSON.parse(serialize(state.bag)), wish: [...state.wish], sub: state.sub }));
    } catch { /* private mode or quota: keep it in memory */ }
  }, 250);
}

function set(next) {
  state = next;
  listeners.forEach((l) => l());
  persist();
}

// Other tabs: keep every open tab's bag in step.
if (typeof window !== "undefined") {
  window.addEventListener("storage", (e) => {
    if (e.key !== KEY) return;
    state = hydrate();
    listeners.forEach((l) => l());
  });
}

/** Optimistic write: update the UI now, confirm with the server, roll back if it refuses. */
async function sync(prev, request) {
  try {
    const res = await request();
    if (!res.ok) throw new Error(String(res.status));
    const server = await res.json(); // the server owns prices and stock
    if (server?.lines) set({ ...state, bag: deserialize(JSON.stringify({ v: 1, lines: server.lines })) });
  } catch {
    set(prev);
  }
}

const json = (method, body) => ({ method, headers: { "content-type": "application/json" }, body: JSON.stringify(body) });

export const actions = {
  add(product, size) {
    const prev = state;
    set({ ...state, bag: addItem(state.bag, product, size) });
    return sync(prev, () => fetch("/api/bag", json("POST", { variant: `${product.id}:${size}`, qty: 1 })));
  },
  setQty(key, qty) {
    const prev = state;
    set({ ...state, bag: setQty(state.bag, key, qty) });
    return sync(prev, () => fetch(`/api/bag/${encodeURIComponent(key)}`, json("PATCH", { qty: Math.max(0, qty) })));
  },
  toggleWish(id) {
    const prev = state;
    const wish = new Set(state.wish);
    if (wish.has(id)) wish.delete(id); else wish.add(id);
    set({ ...state, wish });
    return sync(prev, () => fetch("/api/wishlist", json("PUT", { productId: id, saved: wish.has(id) })));
  },
  async subscribe(email) {
    const res = await fetch("/api/newsletter", json("POST", { email }));
    if (!res.ok) throw new Error("signup failed");
    set({ ...state, sub: email });
  },
};

const subscribe = (l) => { listeners.add(l); return () => listeners.delete(l); };
const getSnapshot = () => state;
const serverSnapshot = empty();

/** Select a slice; a component re-renders only when its slice changes. */
export function useStore(selector = (s) => s) {
  return selector(useSyncExternalStore(subscribe, getSnapshot, () => serverSnapshot));
}

/** Numbers for the navbar mouth and the bag drawer. */
export function useBagTotals() {
  const bag = useStore((s) => s.bag);
  const { count, subtotalCents } = bagTotals(bag);
  return { bag, count, subtotalCents, ...freeShippingProgress(subtotalCents) };
}

export const useIsWished = (id) => useStore(useCallback((s) => s.wish.has(id), [id]));
