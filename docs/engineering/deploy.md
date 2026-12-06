# Running and deploying the store

## Run everything locally

You need Node 20+ and Python 3.13.

```bash
# 1. API (Django) on :8000, in demo mode (orders are marked paid, no money moves)
cd api
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py seed_catalog
python manage.py createsuperuser           # for /admin: products, stock, orders
DEMO_CHECKOUT=1 python manage.py runserver

# 2. Storefront (React) on :5173; /api is forwarded to :8000
cd web
npm install
npm run dev
```

Open http://localhost:5173. The admin is at http://localhost:8000/admin.

## Test card payments with Stripe (test mode)

1. Create a Stripe account. Copy the **test** keys from Dashboard → Developers → API keys.
2. API: set `STRIPE_SECRET_KEY=sk_test_...` and unset `DEMO_CHECKOUT`.
3. Web: put `VITE_STRIPE_PUBLISHABLE_KEY=pk_test_...` in `web/.env.local`.
4. Forward webhooks locally with the Stripe CLI: `stripe listen --forward-to localhost:8000/api/stripe/webhook`. Put the `whsec_...` it prints in `STRIPE_WEBHOOK_SECRET`.
5. Pay with test card `4242 4242 4242 4242`, any future expiry, any CVC. The order should land in the admin as **Paid**, with stock reduced by one.

**What still needs a test-mode run:** the code follows Stripe's current Checkout Sessions + Payment Element docs (API version `2026-11-18.endive`). The server side is covered by tests with Stripe mocked. The browser side (Payment Element, shipping option switch, confirm) can only be proven against a real Stripe test account. Do steps 1–5 once and note anything that differs.

## Deploy

The two halves deploy separately.

| Part | What it is | Where it can go |
|---|---|---|
| `web/` | Static files after `npm run build` (`dist/`) | Any static host with an SPA fallback. `web/vercel.json` is ready for Vercel. |
| `api/` | Django + gunicorn + Postgres | Any container host. `api/Dockerfile` runs migrations, seeds the catalog and starts gunicorn. |

**Plan terms matter for a store.** Vercel's free Hobby plan is for non-commercial personal use only, so a shop that takes payments needs Vercel Pro (or a host whose plan allows commercial use). Check the plan terms of whichever host you pick before launch.

### API environment (production)

| Variable | Value |
|---|---|
| `DJANGO_DEBUG` | `0` |
| `DJANGO_SECRET_KEY` | a long random string (never commit it) |
| `DJANGO_ALLOWED_HOSTS` | the API's hostname, e.g. `api.filthycasual.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://api.filthycasual.com` (for the admin) |
| `DATABASE_URL` | `postgres://user:pass@host:5432/filthy` |
| `SITE_URL` | the storefront URL, e.g. `https://filthycasual.com` (Stripe returns shoppers here) |
| `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` | live keys, only at launch |
| `STRIPE_AUTOMATIC_TAX` | `1` once Stripe Tax registrations are set up |

The storefront and the API should share a domain through a path proxy (`/api` → API), so the browser makes same-origin calls and needs no CORS. On Vercel that is a rewrite from `/api/:path*` to the API's URL.

## Launch checklist
- [ ] Real prices and stock in the admin (the seed sets 20 per variant as a placeholder)
- [ ] Stripe account verified; live keys in place; webhook endpoint `https://<api>/api/stripe/webhook` subscribed to `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed`, `checkout.session.expired`
- [ ] Stripe Tax registrations for the states you must collect in, then `STRIPE_AUTOMATIC_TAX=1`
- [ ] One real end-to-end test order in live mode, refunded afterwards
- [ ] Order emails (Stripe receipts can be switched on in the Dashboard as a first step)
- [ ] Privacy, terms and returns pages written
- [ ] Every red PLACEHOLDER stamp gone (real photos, real copy)
