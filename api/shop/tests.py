"""API tests. Stripe is never called: payments.create_session / retrieve_session are patched,
and webhook tests sign payloads with a test secret so the real signature check runs."""
import hashlib
import hmac
import json
import time
from types import SimpleNamespace
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import NewsletterSignup, Order, Variant
from .pricing import CartError, percent_of, quote

ADDR = {"first": "Ashanti", "last": "C", "line1": "1 Main St", "city": "Austin", "state": "TX", "zip": "78701"}
TEE_L = {"id": "sig-tee-black", "size": "L", "qty": 1}
CUT_M = {"id": "sig-cutoff-coffee", "size": "M", "qty": 1}


def post(client, url, data, **extra):
    return client.post(url, json.dumps(data), content_type="application/json", **extra)


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_catalog", verbosity=0)

    def setUp(self):
        cache.clear()


class PricingTests(Base):
    def test_quote_matches_the_front_end_sample_order(self):
        q = quote([TEE_L, CUT_M])
        self.assertEqual((q.subtotal_cents, q.discount_cents, q.shipping_cents), (5000, 0, 600))

    def test_promo_comes_off_before_the_free_shipping_check(self):
        q = quote([{"id": "sig-tee-black", "size": "L", "qty": 4}], promo="drop01")  # $104 -> $93.60
        self.assertEqual((q.discount_cents, q.net_cents, q.shipping_cents), (1040, 9360, 600))

    def test_free_standard_shipping_from_100_and_express_never_free(self):
        big = [{"id": "sig-tee-black", "size": "L", "qty": 4}]
        self.assertEqual(quote(big).shipping_cents, 0)
        self.assertEqual(quote(big, ship_method="exp").shipping_cents, 1500)

    def test_quick_add_ids_resolve_to_the_first_colour(self):
        q = quote([{"id": "sig-tee", "size": "M", "qty": 1}])
        self.assertEqual(q.lines[0].variant.sku, "sig-tee-black-M")

    def test_duplicate_lines_merge_and_cap(self):
        q = quote([dict(TEE_L, qty=7), dict(TEE_L, qty=7)])
        self.assertEqual(len(q.lines), 1)
        self.assertEqual(q.lines[0].qty, 10)

    def test_bad_carts_are_refused_with_a_message(self):
        for items, msg in (([], "empty"), ([{"id": "nope", "size": "L"}], "no longer sold"), ([dict(TEE_L, qty=0)], "1 to 10"),
                           ([{"id": "sig-tee-black", "size": "3XL", "qty": 1}], "sold out")):
            with self.assertRaisesMessage(CartError, msg):
                quote(items)
        with self.assertRaisesMessage(CartError, "doesn't work"):
            quote([TEE_L], promo="FREE")

    def test_percent_rounds_half_up(self):
        self.assertEqual(percent_of(5000, 10), 500)
        self.assertEqual(percent_of(2650, 25), 663)  # 662.5 -> 663


class CatalogTests(Base):
    def test_products_list_has_stock_flags_but_not_counts(self):
        r = self.client.get("/api/products")
        self.assertEqual(r.status_code, 200)
        tee = next(p for p in r.json()["products"] if p["id"] == "sig-tee")
        black = next(c for c in tee["colours"] if c["id"] == "black")
        self.assertFalse(black["sizes"]["3XL"]["inStock"])
        self.assertTrue(black["sizes"]["L"]["inStock"])
        self.assertNotIn("stock", json.dumps(r.json()))  # exact counts stay private


@override_settings(STRIPE_SECRET_KEY="sk_test_dummy", DEMO_CHECKOUT=False)
class CheckoutTests(Base):
    def make_session(self, extra=None):
        data = {"items": [TEE_L, CUT_M], "email": "you@email.com", "address": ADDR, "ship": "std"}
        data.update(extra or {})
        with mock.patch("shop.payments.create_session", return_value=("cs_test_123", "cs_test_123_secret_abc")) as m:
            r = post(self.client, "/api/checkout/session", data)
        return r, m

    def test_creates_a_pending_order_and_returns_the_client_secret(self):
        r, m = self.make_session()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["clientSecret"], "cs_test_123_secret_abc")
        o = Order.objects.get(number=r.json()["order"]["num"])
        self.assertEqual((o.status, o.total_cents, o.stripe_session_id), ("pending", 5600, "cs_test_123"))
        m.assert_called_once()

    def test_prices_sent_by_the_browser_are_ignored(self):
        r, _ = self.make_session({"items": [dict(TEE_L, price=0.01), dict(CUT_M, priceCents=1)]})
        self.assertEqual(r.json()["order"]["totals"]["sub"], 50.0)

    def test_out_of_stock_is_refused_before_any_payment(self):
        Variant.objects.filter(sku="sig-tee-black-L").update(stock=0)
        r, m = self.make_session()
        self.assertEqual(r.status_code, 409)
        self.assertIn("sold out", r.json()["message"])
        m.assert_not_called()

    def test_stripe_failure_cancels_the_order_and_hides_details(self):
        with mock.patch("shop.payments.create_session", side_effect=RuntimeError("secret detail")):
            r = post(self.client, "/api/checkout/session", {"items": [TEE_L], "email": "you@email.com", "address": ADDR})
        self.assertEqual(r.status_code, 502)
        self.assertNotIn("secret detail", r.content.decode())
        self.assertEqual(Order.objects.get().status, "cancelled")

    def test_status_marks_paid_once_and_takes_stock_once(self):
        r, _ = self.make_session()
        before = Variant.objects.get(sku="sig-tee-black-L").stock
        paid = SimpleNamespace(payment_status="paid", amount_total=6013, total_details={"amount_tax": 413},
                               collected_information=None, customer_details={"email": "you@email.com"})
        with mock.patch("shop.payments.retrieve_session", return_value=paid):
            for _ in range(2):  # the return page reloads; the webhook also arrives
                s = self.client.get("/api/checkout/status", {"session_id": "cs_test_123"})
        self.assertTrue(s.json()["paid"])
        self.assertEqual(Variant.objects.get(sku="sig-tee-black-L").stock, before - 1)
        o = Order.objects.get()
        self.assertEqual((o.status, o.tax_cents, o.total_cents), ("paid", 413, 6013))

    def test_unpaid_session_stays_pending(self):
        self.make_session()
        with mock.patch("shop.payments.retrieve_session", return_value=SimpleNamespace(payment_status="unpaid")):
            s = self.client.get("/api/checkout/status", {"session_id": "cs_test_123"})
        self.assertFalse(s.json()["paid"])

    @override_settings(STRIPE_SECRET_KEY="", DEMO_CHECKOUT=False)
    def test_no_keys_means_checkout_is_closed(self):
        r = post(self.client, "/api/checkout/session", {"items": [TEE_L], "email": "you@email.com", "address": ADDR})
        self.assertEqual(r.status_code, 503)
        self.assertEqual(Order.objects.count(), 0)

    @override_settings(STRIPE_SECRET_KEY="", DEMO_CHECKOUT=True)
    def test_demo_mode_marks_paid_without_stripe(self):
        r = post(self.client, "/api/checkout/session", {"items": [TEE_L], "email": "you@email.com", "address": ADDR, "news": True})
        self.assertTrue(r.json()["demo"])
        self.assertEqual(Order.objects.get().status, "paid")
        self.assertTrue(NewsletterSignup.objects.filter(email="you@email.com").exists())


@override_settings(STRIPE_SECRET_KEY="sk_test_dummy", STRIPE_WEBHOOK_SECRET="whsec_test")
class WebhookTests(Base):
    def signed(self, event, secret="whsec_test"):
        payload = json.dumps(event)
        t = int(time.time())
        sig = hmac.new(secret.encode(), f"{t}.{payload}".encode(), hashlib.sha256).hexdigest()
        return self.client.post("/api/stripe/webhook", payload, content_type="application/json", HTTP_STRIPE_SIGNATURE=f"t={t},v1={sig}")

    def order(self):
        with mock.patch("shop.payments.create_session", return_value=("cs_1", "sec")):
            r = post(self.client, "/api/checkout/session", {"items": [TEE_L], "email": "you@email.com", "address": ADDR})
        return r.json()["order"]["num"]

    def event(self, kind, num, paid=True):
        return {"id": "evt_1", "object": "event", "type": kind, "data": {"object": {
            "object": "checkout.session", "id": "cs_1", "metadata": {"order_number": num}, "payment_status": "paid" if paid else "unpaid",
            "amount_total": 3241, "total_details": {"amount_tax": 241}, "customer_details": {"email": "you@email.com"},
            "collected_information": {"shipping_details": {"name": "Ashanti C", "address": {
                "line1": "9 Oak Ave", "line2": None, "city": "Dallas", "state": "TX", "postal_code": "75201", "country": "US"}}}}}}

    def test_a_forged_signature_is_rejected(self):
        num = self.order()
        r = self.signed(self.event("checkout.session.completed", num), secret="whsec_wrong")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Order.objects.get(number=num).status, "pending")

    def test_completed_marks_paid_and_copies_stripe_details_idempotently(self):
        num = self.order()
        before = Variant.objects.get(sku="sig-tee-black-L").stock
        for _ in range(3):  # Stripe retries deliveries
            self.assertEqual(self.signed(self.event("checkout.session.completed", num)).status_code, 200)
        o = Order.objects.get(number=num)
        self.assertEqual((o.status, o.tax_cents, o.total_cents, o.city), ("paid", 241, 3241, "Dallas"))
        self.assertEqual(Variant.objects.get(sku="sig-tee-black-L").stock, before - 1)

    def test_expired_cancels_a_pending_order(self):
        num = self.order()
        self.signed(self.event("checkout.session.expired", num, paid=False))
        self.assertEqual(Order.objects.get(number=num).status, "cancelled")

    def test_unknown_orders_are_acknowledged(self):
        self.assertEqual(self.signed(self.event("checkout.session.completed", "FC-00000")).status_code, 200)


@override_settings(STRIPE_SECRET_KEY="", DEMO_CHECKOUT=True)
class LookupNewsletterContactTests(Base):
    def test_lookup_needs_both_number_and_email(self):
        num = post(self.client, "/api/checkout/session", {"items": [TEE_L], "email": "You@Email.com", "address": ADDR}).json()["order"]["num"]
        self.assertEqual(self.client.get("/api/orders/lookup", {"num": num.lower(), "email": "you@email.com"}).status_code, 200)
        self.assertEqual(self.client.get("/api/orders/lookup", {"num": num, "email": "other@email.com"}).status_code, 404)
        self.assertEqual(self.client.get("/api/orders/lookup", {"num": num}).status_code, 404)

    def test_lookup_is_rate_limited(self):
        codes = [self.client.get("/api/orders/lookup", {"num": "FC-1", "email": "a@b.co"}).status_code for _ in range(22)]
        self.assertEqual(codes[-1], 429)

    def test_newsletter_validates_and_dedupes(self):
        self.assertEqual(post(self.client, "/api/newsletter", {"email": "nope"}).status_code, 400)
        self.assertEqual(post(self.client, "/api/newsletter", {"email": "You@Email.com"}).status_code, 201)
        self.assertEqual(post(self.client, "/api/newsletter", {"email": "you@email.com"}).status_code, 200)
        self.assertEqual(NewsletterSignup.objects.count(), 1)

    def test_contact_validates_fields(self):
        r = post(self.client, "/api/contact", {"name": "", "email": "x", "message": "a" * 1001})
        self.assertEqual(set(r.json()["fields"]), {"name", "email", "message"})
        self.assertEqual(post(self.client, "/api/contact", {"name": "A", "email": "a@b.co", "message": "Where is my order?"}).status_code, 201)

    def test_wrong_methods_are_refused(self):
        self.assertEqual(self.client.get("/api/checkout/session").status_code, 405)
        self.assertEqual(self.client.post("/api/products").status_code, 405)


class HealthCheckTests(TestCase):
    @override_settings(ALLOWED_HOSTS=["api.example.com"], SECURE_SSL_REDIRECT=True)
    def test_health_answers_a_load_balancer_calling_by_private_ip(self):
        r = self.client.get("/api/health", HTTP_HOST="10.20.1.37:8000")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])

    @override_settings(ALLOWED_HOSTS=["api.example.com"])
    def test_other_paths_still_check_the_host(self):
        self.assertEqual(self.client.get("/api/products", HTTP_HOST="10.20.1.37:8000").status_code, 400)
