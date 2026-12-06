// The live site's commerce bridge. The compiled canvas pages look for window.FC_COMMERCE:
// on the design canvas it doesn't exist, so they keep their demo behaviour; here they hand
// orders, newsletter signups, contact messages and order lookups to the Django API, and the
// card to Stripe's Payment Element (Checkout Sessions, ui_mode "elements").
//
// Modes, picked at build time:
//   VITE_STRIPE_PUBLISHABLE_KEY set  -> real payments: Stripe's Payment Element replaces our card fields
//   VITE_DEMO_CHECKOUT=1             -> local/portfolio demo: the API marks orders paid, no money moves
//   neither                          -> checkout answers "isn't open yet" (the API returns 503)

const PK = import.meta.env.VITE_STRIPE_PUBLISHABLE_KEY || "";
const STRIPE_JS = "https://js.stripe.com/endive/stripe.js"; // must load from js.stripe.com (PCI), never bundled

async function api(path, { method = "GET", body } = {}) {
  const res = await fetch(path, {
    method,
    headers: body ? { "content-type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  let data = {};
  try {
    data = await res.json();
  } catch {
    /* empty body */
  }
  if (!res.ok) {
    const err = new Error(data.message || "Something went wrong. Try again.");
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

let stripePromise = null;
function loadStripe() {
  if (!stripePromise) {
    stripePromise = new Promise((resolve, reject) => {
      if (window.Stripe) return resolve(window.Stripe(PK));
      const s = document.createElement("script");
      s.src = STRIPE_JS;
      s.async = true;
      s.onload = () => (window.Stripe ? resolve(window.Stripe(PK)) : reject(new Error("Stripe failed to load")));
      s.onerror = () => reject(new Error("Couldn't reach Stripe. Check your connection."));
      document.head.appendChild(s);
    });
  }
  return stripePromise;
}

// Payment Element styling: the site's tokens (square corners, ink fields, mustard focus).
const APPEARANCE = {
  theme: "night",
  variables: {
    colorPrimary: "#E3A51C",
    colorBackground: "#141210",
    colorText: "#E6D7B8",
    colorTextSecondary: "#CFC3A8",
    colorDanger: "#E0574D",
    fontFamily: '"Barlow Condensed", system-ui, sans-serif',
    fontSizeBase: "17px",
    borderRadius: "0px",
    spacingUnit: "4px",
  },
  rules: {
    ".Input": { border: "1px solid rgba(230,215,184,0.24)", boxShadow: "none" },
    ".Input:focus": { border: "1px solid #E3A51C", boxShadow: "0 0 0 1px #E3A51C" },
    ".Label": { textTransform: "uppercase", letterSpacing: "0.12em", fontWeight: "700", fontSize: "13px" },
    ".Tab": { border: "1px solid rgba(230,215,184,0.24)" },
    ".Tab--selected": { borderColor: "#E3A51C" },
  },
};
const FONTS = [{ cssSrc: "https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&display=swap" }];

const cents = (x) => (x && typeof x.minorUnitsAmount === "number" ? x.minorUnitsAmount : null);

function stripeBridge() {
  let checkout = null; // Stripe's checkout object for the current session
  let hooks = null; // callbacks into the compiled Checkout page
  let el = null; // the element the Payment Element lives in
  let order = null; // the pending order the session belongs to
  let seq = 0; // newer session wins if two start at once

  async function start() {
    const my = ++seq;
    const stripe = await loadStripe();
    const payload = hooks.getCheckout();
    const data = await api("/api/checkout/session", { method: "POST", body: payload });
    if (my !== seq) return; // a newer start() replaced this one
    order = data.order;
    if (checkout && checkout.destroy) checkout.destroy();
    el.innerHTML = "";
    checkout = stripe.initCheckoutElementsSdk({
      clientSecret: Promise.resolve(data.clientSecret),
      elementsOptions: { appearance: APPEARANCE, fonts: FONTS },
    });
    checkout.on("change", (session) => {
      const t = session && session.total;
      if (!t) return;
      const tax = cents(t.taxExclusive);
      hooks.onTotals({ tax: tax === null ? undefined : tax / 100 });
    });
    checkout.createPaymentElement({ layout: "tabs" }).mount(el);
  }

  function safeStart() {
    start().catch((e) => hooks && hooks.onError(e.message));
  }

  return {
    card: true,
    mount(element, h) {
      el = element;
      hooks = h;
      safeStart();
    },
    update(change) {
      if (!checkout) return;
      if ("ship" in change) {
        // shipping is a Stripe shipping option on the session: pick the matching one
        checkout.loadActions().then((r) => {
          const actions = r.actions || r;
          const opts = (actions.getSession ? actions.getSession() : {}).shippingOptions || [];
          const want = change.ship === "exp" ? "Express" : "Standard";
          const opt = opts.find((o) => o.displayName === want);
          if (opt && actions.updateShippingOption) return actions.updateShippingOption(opt.id);
        }).catch((e) => hooks.onError(e.message));
      }
      if ("promo" in change) safeStart(); // the discount is set when the session is created
    },
    async pay(p) {
      if (!checkout) throw new Error("Payment form is still loading. Give it a second.");
      const r = await checkout.loadActions();
      if (r.type === "error") throw new Error(r.error.message);
      const actions = r.actions;
      const a = p.address;
      await actions.updateEmail(p.email);
      await actions.updateShippingAddress({
        name: `${a.first} ${a.last}`.trim(),
        address: { line1: a.line1, line2: a.line2 || undefined, city: a.city, state: a.state, postal_code: a.zip, country: "US" },
      });
      if (p.news) api("/api/newsletter", { method: "POST", body: { email: p.email, source: "checkout" } }).catch(() => {});
      // keep what the shopper saw, for the return page while Stripe's answer loads
      try {
        localStorage.setItem("fc.order.pending", JSON.stringify({ ...order, email: p.email }));
      } catch {
        /* private mode */
      }
      const result = await actions.confirm();
      // reached only when confirm fails immediately; on success Stripe redirects to the return page
      if (result && result.type === "error") throw new Error(result.error.message);
      return undefined;
    },
  };
}

function serverOnlyBridge() {
  return {
    card: false,
    mount() {},
    update() {},
    async pay(p) {
      const data = await api("/api/checkout/session", { method: "POST", body: p });
      if (data.demo) return { order: data.order };
      throw new Error("Checkout isn't open yet.");
    },
  };
}

export function installCommerce() {
  const base = PK ? stripeBridge() : serverOnlyBridge();
  window.FC_COMMERCE = {
    ...base,
    subscribe: (email) => api("/api/newsletter", { method: "POST", body: { email } }),
    contact: (msg) => api("/api/contact", { method: "POST", body: msg }),
    async lookup(num, email) {
      try {
        const d = await api(`/api/orders/lookup?num=${encodeURIComponent(num)}&email=${encodeURIComponent(email)}`);
        return d.order;
      } catch (e) {
        if (e.status === 404) return null;
        throw e;
      }
    },
  };
  return window.FC_COMMERCE;
}

/** Return page: ask the API whether the Stripe session paid, then hand the order to the page. */
export async function settleReturn(sessionId) {
  const d = await api(`/api/checkout/status?session_id=${encodeURIComponent(sessionId)}`);
  if (!d.paid) return { paid: false };
  try {
    localStorage.setItem("fc.order.v1", JSON.stringify({ v: 1, sample: false, ...d.order }));
    const raw = localStorage.getItem("fc.store.v1");
    const s = raw ? JSON.parse(raw) : {};
    localStorage.setItem("fc.store.v1", JSON.stringify({ v: 1, bag: [], wish: s.wish || {}, sub: s.sub || "" }));
    localStorage.removeItem("fc.order.pending");
  } catch {
    /* private mode: the page shows the server's order anyway on reload */
  }
  return { paid: true, order: d.order };
}
