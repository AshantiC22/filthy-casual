"""Stripe, behind one small module so views and tests never touch the SDK directly.

Checkout Sessions with ui_mode "elements": we build our own checkout page and Stripe's Payment
Element collects the card, so card numbers never reach this server.
"""
import logging

import stripe
from django.conf import settings

log = logging.getLogger("shop")


class PaymentsNotConfigured(RuntimeError):
    pass


def client():
    if not settings.STRIPE_SECRET_KEY:
        raise PaymentsNotConfigured("STRIPE_SECRET_KEY is not set")
    return stripe.StripeClient(settings.STRIPE_SECRET_KEY, stripe_version=settings.STRIPE_API_VERSION)


def ensure_coupon(c, code, pct):
    """A Stripe coupon with our promo's id, created once. Idempotent: an existing one is reused."""
    try:
        return c.v1.coupons.retrieve(code).id
    except stripe.InvalidRequestError:
        return c.v1.coupons.create(params={"id": code, "percent_off": pct, "duration": "once", "name": code}).id


def shipping_options(q):
    out = []
    for key in ("std", "exp"):
        s = settings.SHIPPING[key]
        free = s["free_eligible"] and q.net_cents >= settings.FREE_SHIPPING_FROM_CENTS
        out.append({"shipping_rate_data": {
            "type": "fixed_amount",
            "display_name": s["label"],
            "fixed_amount": {"amount": 0 if free else s["cents"], "currency": "usd"},
            "delivery_estimate": {"minimum": {"unit": "business_day", "value": s["days"][0]},
                                  "maximum": {"unit": "business_day", "value": s["days"][1]}},
            "metadata": {"method": key},
        }})
    # the shopper's current choice goes first: Stripe selects the first option by default
    out.sort(key=lambda o: o["shipping_rate_data"]["metadata"]["method"] != q.ship_method)
    return out


def create_session(order, q):
    """Create the Checkout Session for a pending order. Returns (session_id, client_secret)."""
    c = client()
    params = {
        "ui_mode": "elements",
        "mode": "payment",
        "line_items": [{
            "quantity": l.qty,
            "price_data": {
                "currency": "usd",
                "unit_amount": l.unit_cents,
                "product_data": {"name": f"{l.variant.product.name} — {l.variant.colour} / {l.variant.size}",
                                 "metadata": {"sku": l.variant.sku}},
            },
        } for l in q.lines],
        "shipping_address_collection": {"allowed_countries": ["US"]},
        "shipping_options": shipping_options(q),
        "return_url": f"{settings.SITE_URL}/order/confirmed?session_id={{CHECKOUT_SESSION_ID}}",
        "metadata": {"order_number": order.number},
        "payment_intent_data": {"metadata": {"order_number": order.number}},
    }
    if order.email and not order.email.endswith(".invalid"):
        params["customer_email"] = order.email  # otherwise the Payment Element collects it (updateEmail)
    if q.promo:
        params["discounts"] = [{"coupon": ensure_coupon(c, q.promo, q.promo_pct)}]
    if settings.STRIPE_AUTOMATIC_TAX:
        params["automatic_tax"] = {"enabled": True}
    s = c.v1.checkout.sessions.create(params=params, options={"idempotency_key": f"order-{order.number}-{order.pk}"})
    return s.id, s.client_secret


def retrieve_session(session_id):
    return client().v1.checkout.sessions.retrieve(session_id)


def parse_webhook(payload, signature):
    """Verify Stripe's signature, then return the event. Raises ValueError on a bad payload or signature."""
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise PaymentsNotConfigured("STRIPE_WEBHOOK_SECRET is not set")
    try:
        return stripe.Webhook.construct_event(payload, signature, settings.STRIPE_WEBHOOK_SECRET)
    except stripe.SignatureVerificationError as e:
        raise ValueError("bad signature") from e
