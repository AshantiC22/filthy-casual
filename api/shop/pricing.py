"""Order maths on the server. The browser shows a total, but the server decides what is charged:
prices come from the database, never from the request.

Same rules as web/src/lib/checkout.js (orderTotals), in integer cents:
  1. discount comes off the subtotal
  2. free standard shipping is decided on the discounted amount
  3. tax (when Stripe Tax is on) is computed by Stripe on the discounted goods + shipping rules it is configured with
"""
from dataclasses import dataclass, field

from django.conf import settings

from .models import Product, Variant


class CartError(ValueError):
    """A problem the shopper can fix (unknown item, sold out, bad quantity). Message is safe to show."""


@dataclass
class Line:
    variant: Variant
    qty: int

    @property
    def unit_cents(self):
        return self.variant.price_cents

    @property
    def line_cents(self):
        return self.unit_cents * self.qty


@dataclass
class Quote:
    lines: list = field(default_factory=list)
    subtotal_cents: int = 0
    discount_cents: int = 0
    shipping_cents: int = 0
    promo: str = ""
    promo_pct: int = 0
    ship_method: str = "std"

    @property
    def net_cents(self):
        return self.subtotal_cents - self.discount_cents

    @property
    def total_before_tax_cents(self):
        return self.net_cents + self.shipping_cents


def percent_of(cents, pct):
    """Round half up to a whole cent, like Math.round on the client. O(1)."""
    return (cents * pct + 50) // 100


def resolve_variant(item_id, size):
    """Bag ids come in two shapes: 'sig-tee-black' (product page: product + colour) and
    'sig-tee' (quick add from a rail or the shop grid: the product's first colour)."""
    item_id, size = str(item_id or "").strip(), str(size or "").strip()
    products = {p.slug: p for p in Product.objects.filter(active=True)}
    product, colour_id = None, None
    if item_id in products:
        product = products[item_id]
    else:
        # longest slug first, so "sig-tee" never swallows a future "sig-tee-long"
        for slug in sorted(products, key=len, reverse=True):
            if item_id.startswith(slug + "-"):
                product, colour_id = products[slug], item_id[len(slug) + 1:]
                break
    if product is None:
        raise CartError("One item in your bag is no longer sold.")
    variants = product.variants.filter(size=size)
    if colour_id:
        variants = variants.filter(colour_id=colour_id)
    variant = variants.order_by("id").first()
    if variant is None:
        raise CartError(f"{product.name} isn't available in size {size or '?'}.")
    return variant


def quote(items, ship_method="std", promo=""):
    """items: [{"id": "sig-tee-black", "size": "L", "qty": 1}, ...] -> Quote. O(n) queries for n lines (n <= 20)."""
    if not isinstance(items, list) or not items:
        raise CartError("Your bag is empty.")
    if len(items) > 20:
        raise CartError("That's a lot of lines. Split it into two orders.")
    merged = {}
    for it in items:
        try:
            qty = int(it.get("qty", 1))
        except (TypeError, ValueError):
            raise CartError("A quantity in your bag isn't a number.")
        if qty < 1 or qty > settings.MAX_QTY:
            raise CartError(f"Quantities go from 1 to {settings.MAX_QTY}.")
        v = resolve_variant(it.get("id"), it.get("size"))
        merged[v.pk] = Line(v, min(settings.MAX_QTY, merged[v.pk].qty + qty) if v.pk in merged else qty)
    q = Quote(lines=list(merged.values()))
    for line in q.lines:
        if line.variant.stock < line.qty:
            left = line.variant.stock
            raise CartError(f"{line.variant.product.name} ({line.variant.colour}, {line.variant.size}) is sold out."
                            if left == 0 else f"Only {left} left of {line.variant.product.name} in {line.variant.size}.")
    q.subtotal_cents = sum(l.line_cents for l in q.lines)
    code = str(promo or "").strip().upper()
    if code:
        if code not in settings.PROMOS:
            raise CartError("That code doesn't work.")
        q.promo, q.promo_pct = code, settings.PROMOS[code]
        q.discount_cents = percent_of(q.subtotal_cents, q.promo_pct)
    ship = settings.SHIPPING.get(ship_method) or settings.SHIPPING["std"]
    q.ship_method = ship_method if ship_method in settings.SHIPPING else "std"
    free = ship["free_eligible"] and q.net_cents >= settings.FREE_SHIPPING_FROM_CENTS
    q.shipping_cents = 0 if free else ship["cents"]
    return q
