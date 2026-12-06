// Canvas board file -> site route. Desktop and mobile boards share a route;
// the Stage picks the layout from the window width.
export const ROUTES = {
  Home: "/",
  ShopPage: "/shop",
  ProductPage: "/products/signature-tee",
  ProductPageCutoff: "/products/signature-cutoff",
  Checkout: "/checkout",
  OrderConfirmed: "/order/confirmed",
  AboutPage: "/about",
  SizeGuidePage: "/size-guide",
  HelpPage: "/help",
  ContactPage: "/contact",
  TrackOrderPage: "/track",
  NotFoundPage: "/404",
  GiftsHim: "/shop",
};

const DC = /^(?:\.\/)?([A-Za-z]+?)(Mobile)?\.dc\.html(#.*)?$/;

/** "ShopPageMobile.dc.html#tees" -> "/shop#tees". Anything else passes through. O(1). */
export function routeFor(href) {
  if (href == null) return href;
  const s = String(href);
  const m = DC.exec(s);
  if (!m) return s;
  const route = ROUTES[m[1]];
  return route ? route + (m[3] || "") : "/404";
}
