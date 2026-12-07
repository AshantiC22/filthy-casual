import { lazy, Suspense, useEffect } from "react";
import { BrowserRouter, Routes, Route, useLocation, useNavigate } from "react-router";
import Stage from "./Stage.jsx";
import OrderReturn from "./commerce/OrderReturn.jsx";
import DemoStamp from "./DemoStamp.jsx";
import { ROUTER_BASENAME, SHOWCASE, stripBase } from "./base.js";

// Each route lazy-loads its two compiled designs, so a visitor downloads only the page they open.
const page = (d, m) => ({ d: lazy(() => import(`./dc/${d}.jsx`)), m: lazy(() => import(`./dc/${m}.jsx`)) });

export const PAGES = [
  { path: "/", title: "FILTHY CASUAL — Too Filthy to Be Ordinary", ...page("Home", "HomeMobile") },
  { path: "/shop", title: "Shop all — FILTHY CASUAL", ...page("ShopPage", "ShopPageMobile") },
  { path: "/products/signature-tee", title: "Signature Tee — FILTHY CASUAL", ...page("ProductPage", "ProductPageMobile") },
  { path: "/products/signature-cutoff", title: "Signature Cutoff — FILTHY CASUAL", ...page("ProductPageCutoff", "ProductPageCutoffMobile") },
  { path: "/checkout", title: "Checkout — FILTHY CASUAL", ...page("Checkout", "CheckoutMobile") },
  { path: "/order/confirmed", title: "Order confirmed — FILTHY CASUAL", ...page("OrderConfirmed", "OrderConfirmedMobile") },
  { path: "/about", title: "About — FILTHY CASUAL", ...page("AboutPage", "AboutPageMobile") },
  { path: "/size-guide", title: "Size guide — FILTHY CASUAL", ...page("SizeGuidePage", "SizeGuidePageMobile") },
  { path: "/help", title: "Help — FILTHY CASUAL", ...page("HelpPage", "HelpPageMobile") },
  { path: "/contact", title: "Contact — FILTHY CASUAL", ...page("ContactPage", "ContactPageMobile") },
  { path: "/track", title: "Track your order — FILTHY CASUAL", ...page("TrackOrderPage", "TrackOrderPageMobile") },
  { path: "*", title: "Not found — FILTHY CASUAL", ...page("NotFoundPage", "NotFoundPageMobile") },
];

/** Same-site links become client-side navigation (no full reload), including the
 *  checkout's programmatic anchor.click(). Modified clicks, new tabs and downloads
 *  keep the browser's normal behaviour. */
function useLinkInterception() {
  const navigate = useNavigate();
  useEffect(() => {
    function onClick(e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = e.target.closest && e.target.closest("a[href]");
      if (!a || a.target === "_blank" || a.hasAttribute("download")) return;
      const href = a.getAttribute("href");
      if (!href || href.startsWith("#") || /^[a-z]+:/i.test(href)) return;
      e.preventDefault();
      navigate(stripBase(href));
    }
    document.addEventListener("click", onClick);
    return () => document.removeEventListener("click", onClick);
  }, [navigate]);
}

function RouteEffects({ title }) {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    document.title = title;
    if (!hash) window.scrollTo(0, 0);
  }, [pathname, hash, title]);
  return null;
}

function Shell() {
  useLinkInterception();
  return (
    <>
      <a className="skip-link" href="#main">Skip to content</a>
      {SHOWCASE && <DemoStamp />}
      <Suspense fallback={<div style={{ minHeight: "100vh", background: "#0B0A09" }} />}>
        <Routes>
          {PAGES.map((p) => (
            <Route
              key={p.path}
              path={p.path}
              element={
                <>
                  <RouteEffects title={p.title} />
                  {p.path === "/order/confirmed" ? (
                    <OrderReturn>
                      <Stage desktop={p.d} mobile={p.m} />
                    </OrderReturn>
                  ) : (
                    <Stage desktop={p.d} mobile={p.m} />
                  )}
                </>
              }
            />
          ))}
        </Routes>
      </Suspense>
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter basename={ROUTER_BASENAME}>
      <Shell />
    </BrowserRouter>
  );
}
