"""JSON API for the storefront. Routes match docs/engineering/production-plan.md.

These endpoints carry no login and set no cookies, so they are CSRF-exempt: there is no
session for a forged request to ride on. Every write is validated here, and prices and stock
always come from the database.
"""
import json
import logging
import re

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import payments
from .models import ContactMessage, NewsletterSignup, Order, OrderItem, Product, Variant
from .pricing import CartError, quote

log = logging.getLogger("shop")
EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
ZIP = re.compile(r"^\d{5}(-\d{4})?$")
STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())


def body(request):
    try:
        data = json.loads(request.body or b"{}")
        return data if isinstance(data, dict) else {}
    except (ValueError, UnicodeDecodeError):
        return {}


def error(message, status=400, code="bad_request", **extra):
    return JsonResponse({"error": code, "message": message, **extra}, status=status)


def client_ip(request):
    fwd = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return fwd.split(",")[0].strip() if fwd else request.META.get("REMOTE_ADDR", "")


def throttled(request, bucket, limit, window_s):
    """Fixed-window counter per IP in the cache. O(1). True when over the limit."""
    key = f"rl:{bucket}:{client_ip(request)}"
    if cache.add(key, 1, window_s):
        return False
    try:
        return cache.incr(key) > limit
    except ValueError:  # expired between add and incr
        cache.add(key, 1, window_s)
        return False


def order_json(o):
    return {
        "num": o.number, "status": o.status, "email": o.email, "first": o.first_name,
        "at": int(o.created_at.timestamp() * 1000), "paidAt": int(o.paid_at.timestamp() * 1000) if o.paid_at else None,
        "items": [{"name": i.name, "meta": i.colour, "size": i.size, "img": i.image, "price": i.unit_cents / 100, "qty": i.qty}
                  for i in o.items.all()],
        "totals": {"sub": o.subtotal_cents / 100, "disc": o.discount_cents / 100, "ship": o.shipping_cents / 100,
                   "tax": o.tax_cents / 100, "total": o.total_cents / 100},
        "promo": o.promo,
        # what the receipt prints under "Paid with" (card details stay at Stripe; we never see them)
        "paid": ("" if o.status not in ("paid", "fulfilled") else "Card via Stripe" if o.stripe_session_id else "Demo order, no charge"),
        "shipTo": [f"{o.first_name} {o.last_name}".strip(), o.address1 + (f", {o.address2}" if o.address2 else ""),
                   f"{o.city}, {o.state} {o.postal_code}"],
        "ship": {"id": o.ship_method, "label": settings.SHIPPING[o.ship_method]["label"], "days": list(settings.SHIPPING[o.ship_method]["days"])},
    }


# ---------------------------------------------------------------- catalog
@require_GET
def products(request):
    out = []
    for p in Product.objects.filter(active=True).prefetch_related("variants"):
        colours = {}
        for v in p.variants.all():
            c = colours.setdefault(v.colour_id, {"id": v.colour_id, "label": v.colour, "image": v.image, "sizes": {}})
            c["sizes"][v.size] = {"sku": v.sku, "inStock": v.stock > 0, "low": 0 < v.stock <= 3}
        out.append({"id": p.slug, "name": p.name, "collection": p.collection, "fit": p.fit, "priceCents": p.price_cents,
                    "isNew": p.is_new, "colours": list(colours.values())})
    resp = JsonResponse({"products": out})
    resp["Cache-Control"] = "public, max-age=60"  # catalog reads can be cached briefly; writes never are
    return resp


# ---------------------------------------------------------------- checkout
def validate_contact(d):
    errs = {}
    email = str(d.get("email", "")).strip()
    if not EMAIL.match(email):
        errs["email"] = "Enter a valid email"
    a = d.get("address") or {}
    for k in ("first", "last", "line1", "city"):
        if not str(a.get(k, "")).strip():
            errs[k] = "Required"
    if str(a.get("state", "")).upper() not in STATES:
        errs["state"] = "Pick one"
    if not ZIP.match(str(a.get("zip", "")).strip()):
        errs["zip"] = "5 digits"
    return email, a, errs


@csrf_exempt
@require_POST
def checkout_session(request):
    """Bag + contact -> pending Order (+ Stripe Checkout Session). The client gets a client_secret
    for the Payment Element; nothing here trusts a price sent by the browser."""
    if throttled(request, "checkout", 30, 3600):
        return error("Too many checkout attempts. Try again in a bit.", 429, "throttled")
    d = body(request)
    try:
        q = quote(d.get("items"), d.get("ship", "std"), d.get("promo", ""))
    except CartError as e:
        return error(str(e), 409, "cart")
    email, a, errs = validate_contact(d)
    contact_ready = not errs
    if not settings.STRIPE_SECRET_KEY and not settings.DEMO_CHECKOUT:
        return error("Checkout isn't open yet. Join the list and we'll tell you when it is.", 503, "payments_not_configured")
    with transaction.atomic():
        order = Order.objects.create(
            email=email if EMAIL.match(email) else "pending@checkout.invalid",
            first_name=str(a.get("first", ""))[:80], last_name=str(a.get("last", ""))[:80],
            address1=str(a.get("line1", ""))[:160], address2=str(a.get("line2", ""))[:160], city=str(a.get("city", ""))[:80],
            state=str(a.get("state", "")).upper()[:2], postal_code=str(a.get("zip", ""))[:10],
            ship_method=q.ship_method, promo=q.promo, newsletter=bool(d.get("news")),
            subtotal_cents=q.subtotal_cents, discount_cents=q.discount_cents, shipping_cents=q.shipping_cents,
            total_cents=q.total_before_tax_cents)
        OrderItem.objects.bulk_create([OrderItem(order=order, variant=l.variant, name=l.variant.product.name, colour=l.variant.colour,
                                                 size=l.variant.size, image=l.variant.image, unit_cents=l.unit_cents, qty=l.qty) for l in q.lines])
    if settings.DEMO_CHECKOUT and not settings.STRIPE_SECRET_KEY:
        if not contact_ready:
            return error("Fix the fields above.", 400, "fields", fields=errs)
        mark_paid(order)
        return JsonResponse({"demo": True, "order": order_json(order)}, status=201)
    try:
        sid, secret = payments.create_session(order, q)
    except Exception:  # Stripe down or misconfigured: never leak details to the shopper
        log.exception("stripe session failed for %s", order.number)
        order.status = "cancelled"
        order.save(update_fields=["status"])
        return error("Payments are having a moment. Try again shortly.", 502, "stripe")
    order.stripe_session_id = sid
    order.save(update_fields=["stripe_session_id"])
    return JsonResponse({"clientSecret": secret, "sessionId": sid, "order": order_json(order)}, status=201)


@transaction.atomic
def mark_paid(order, tax_cents=None, total_cents=None):
    """Pending -> paid exactly once, taking stock in the same transaction. Safe to call twice
    (the webhook and the return page can both arrive): the row lock and stock_applied flag stop doubles."""
    o = Order.objects.select_for_update().get(pk=order.pk)
    if o.status != "pending" and o.stock_applied:
        return o
    for item in o.items.select_related("variant"):
        v = Variant.objects.select_for_update().get(pk=item.variant_id)
        v.stock = max(0, v.stock - item.qty)  # oversell is possible in a race; flagged in the admin, not refused after payment
        v.save(update_fields=["stock"])
    o.status, o.paid_at, o.stock_applied = "paid", timezone.now(), True
    if tax_cents is not None:
        o.tax_cents = tax_cents
    if total_cents is not None:
        o.total_cents = total_cents
    o.save()
    if o.newsletter:
        NewsletterSignup.objects.get_or_create(email=o.email, defaults={"source": "checkout"})
    return o


def plain(obj):
    """Stripe objects (v17+) are not dicts; tests pass SimpleNamespace. Normalise to plain dicts. O(size)."""
    if obj is None:
        return {}
    if hasattr(obj, "to_dict"):
        return obj.to_dict()
    if isinstance(obj, dict):
        return obj
    return {k: (plain(v) if hasattr(v, "__dict__") or hasattr(v, "to_dict") else v) for k, v in vars(obj).items()}


def apply_session(o, session):
    """Copy what Stripe knows (final address, email, tax, total) onto our order, then mark it paid if Stripe says so."""
    s = plain(session)
    ship = (s.get("collected_information") or {}).get("shipping_details") or {}
    addr = ship.get("address") or {}
    if addr:
        first, _, last = (ship.get("name") or "").partition(" ")
        o.first_name, o.last_name = first or o.first_name, last or o.last_name
        o.address1, o.address2 = addr.get("line1") or o.address1, addr.get("line2") or ""
        o.city, o.state = addr.get("city") or o.city, (addr.get("state") or o.state)[:2]
        o.postal_code = addr.get("postal_code") or o.postal_code
    email = (s.get("customer_details") or {}).get("email")
    if email:
        o.email = email
    o.save()
    if s.get("payment_status") == "paid":
        return mark_paid(o, tax_cents=(s.get("total_details") or {}).get("amount_tax"), total_cents=s.get("amount_total"))
    return o


@require_GET
def checkout_status(request):
    """The return page asks: did that session pay? Answers from Stripe, not from the browser."""
    sid = request.GET.get("session_id", "")
    o = Order.objects.filter(stripe_session_id=sid).first() if sid else None
    if not o:
        return error("We couldn't find that checkout.", 404, "not_found")
    try:
        o = apply_session(o, payments.retrieve_session(sid))
    except payments.PaymentsNotConfigured:
        return error("Payments aren't configured.", 503, "payments_not_configured")
    return JsonResponse({"paid": o.status in ("paid", "fulfilled"), "order": order_json(o)})


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Stripe -> us. The source of truth for 'paid', even if the shopper closes the tab before the return page."""
    try:
        event = payments.parse_webhook(request.body, request.META.get("HTTP_STRIPE_SIGNATURE", ""))
    except payments.PaymentsNotConfigured:
        return HttpResponse(status=503)
    except ValueError:
        return HttpResponse(status=400)
    event = plain(event)
    kind = event["type"]
    s = event["data"]["object"]
    num = (s.get("metadata") or {}).get("order_number")
    o = Order.objects.filter(number=num).first() if num else None
    if o is None:
        return HttpResponse(status=200)  # not ours, or already gone: acknowledge so Stripe stops retrying
    if kind in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        apply_session(o, s)
    elif kind in ("checkout.session.expired", "checkout.session.async_payment_failed") and o.status == "pending":
        o.status = "cancelled"
        o.save(update_fields=["status"])
    return HttpResponse(status=200)


# ---------------------------------------------------------------- orders, newsletter, contact
@require_GET
def order_lookup(request):
    """Track your order: both the number and the email must match. Rate limited per IP."""
    if throttled(request, "lookup", 20, 3600):
        return error("Too many lookups. Try again in an hour.", 429, "throttled")
    num = str(request.GET.get("num", "")).strip().upper()
    email = str(request.GET.get("email", "")).strip().lower()
    o = Order.objects.filter(number=num, email__iexact=email).exclude(status="cancelled").first() if num and email else None
    if not o:
        return error("No order matches that number and email.", 404, "not_found")
    return JsonResponse({"order": order_json(o)})


@csrf_exempt
@require_POST
def newsletter(request):
    if throttled(request, "news", 10, 3600):
        return error("Too many signups from here. Try later.", 429, "throttled")
    email = str(body(request).get("email", "")).strip().lower()
    if not EMAIL.match(email) or len(email) > 254:
        return error("Enter a valid email.", 400, "email")
    try:
        _, created = NewsletterSignup.objects.get_or_create(email=email, defaults={"source": str(body(request).get("source", "footer"))[:20]})
    except IntegrityError:
        created = False
    return JsonResponse({"ok": True, "email": email}, status=201 if created else 200)


@csrf_exempt
@require_POST
def contact(request):
    if throttled(request, "contact", 5, 3600):
        return error("Too many messages from here. Try later.", 429, "throttled")
    d = body(request)
    name, email, msg = str(d.get("name", "")).strip(), str(d.get("email", "")).strip(), str(d.get("message", "")).strip()
    errs = {}
    if not name:
        errs["name"] = "Required"
    if not EMAIL.match(email):
        errs["email"] = "Enter a valid email"
    if not msg:
        errs["message"] = "Required"
    elif len(msg) > 1000:
        errs["message"] = "Keep it under 1000 characters"
    if errs:
        return error("Fix the fields above.", 400, "fields", fields=errs)
    ContactMessage.objects.create(name=name[:120], email=email, message=msg, topic=str(d.get("topic", ""))[:40],
                                  order_number=str(d.get("order", "")).strip().upper()[:12])
    return JsonResponse({"ok": True}, status=201)


@require_GET
def health(request):
    return JsonResponse({"ok": True, "payments": bool(settings.STRIPE_SECRET_KEY), "demo": settings.DEMO_CHECKOUT})
