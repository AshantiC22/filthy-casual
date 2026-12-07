# Running and deploying the store

## Run everything locally

You need Git, Node 20.19+ and Python 3.10+ (3.13 is what CI uses).

**The quick way (VS Code):**
1. Open the repo folder in VS Code and install the recommended extensions when asked.
2. Terminal → Run Task → **Setup (first time)**. It runs `scripts/setup.ps1` on Windows and `scripts/setup.sh` elsewhere:
   - checks the tools;
   - creates `api/.venv` and installs the packages;
   - copies `api/.env.example` to `api/.env`;
   - creates the SQLite database and loads the catalog;
   - runs `npm ci`.
3. **Ctrl+Shift+B** (the "Start store" task) runs the API and the storefront side by side and opens http://localhost:5173.
4. Tests: Terminal → Run Task → **Tests: all**.

`api/.env` is read automatically, so switching on Stripe test mode is a matter of editing that file. Real environment variables always win over it.

**By hand:**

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
2. API: in `api/.env`, set `STRIPE_SECRET_KEY=sk_test_...` and `DEMO_CHECKOUT=0`.
3. Web: put `VITE_STRIPE_PUBLISHABLE_KEY=pk_test_...` in `web/.env.local`.
4. Forward webhooks locally with the Stripe CLI: `stripe listen --forward-to localhost:8000/api/stripe/webhook`. Put the `whsec_...` it prints in `STRIPE_WEBHOOK_SECRET` in `api/.env`. Then restart the API.
5. Pay with test card `4242 4242 4242 4242`, any future expiry, any CVC. The order should land in the admin as **Paid**, with stock reduced by one.

**What still needs a test-mode run:** the code follows Stripe's current Checkout Sessions + Payment Element docs (API version `2026-11-18.endive`). The server side is covered by tests with Stripe mocked. The browser side (Payment Element, shipping option switch, confirm) can only be proven against a real Stripe test account. Do steps 1–5 once and note anything that differs.

## Live demo (GitHub Pages)

https://ashantic22.github.io/filthy-casual/ is rebuilt on every push to `main` by `.github/workflows/pages.yml`. It's a showcase build (decision 20):
- no API and no payments;
- checkout ends in a sample order;
- a "demo store" stamp is on every page.

To try the demo build locally: `cd web && npm run build:pages && npm run preview:pages`, then open http://localhost:4174/filthy-casual/.

**One-time setup:** in the repo's Settings → Pages, set Source to **GitHub Actions**.

## Deploy (AWS)

The store will run on AWS (decision 19). It's built step by step in [the AWS course](../learning/aws-course.md), which also has the diagram.

| Part | What it is | Where it runs on AWS |
|---|---|---|
| `web/` | Static files after `npm run build` (`dist/`) | S3 bucket behind CloudFront. Unknown paths fall back to `index.html` so React Router can handle them. |
| `api/` | Django + gunicorn (`api/Dockerfile`) | Image in ECR, run by ECS Fargate behind an Application Load Balancer. The container runs migrations and seeds the catalog on start. |
| Database | PostgreSQL | RDS, with automated backups |
| Secrets | Django key, Stripe keys, database password | Secrets Manager, injected into the task; never in the repo or the image |
| Domain + HTTPS | `filthycasual.com` (or the final domain) | Route 53 + an ACM certificate on CloudFront |
| Deploys | Push to `main` | GitHub Actions assumes an AWS role through OIDC: build, push the image, update the service, sync S3, invalidate CloudFront |

**Same origin, no CORS.** CloudFront's default behaviour serves the storefront from S3. The `/api/*`, `/admin/*` and `/static/*` paths go to the load balancer.

### API environment (production)

| Variable | Value |
|---|---|
| `DJANGO_DEBUG` | `0` |
| `DJANGO_SECRET_KEY` | a long random string (never commit it) |
| `DJANGO_ALLOWED_HOSTS` | the store's domain plus the load balancer's hostname, e.g. `filthycasual.com,<alb-dns-name>` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://filthycasual.com` (for the admin) |
| `DATABASE_URL` | `postgres://user:pass@host:5432/filthy` |
| `SITE_URL` | the storefront URL, e.g. `https://filthycasual.com` (Stripe returns shoppers here) |
| `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` | live keys, only at launch |
| `STRIPE_AUTOMATIC_TAX` | `1` once Stripe Tax registrations are set up |

On AWS these come from Secrets Manager (secrets) and the ECS task definition (the rest).

## Launch checklist
- [ ] AWS: budget alerts on, everything in Terraform, a database restore tested once
- [ ] Real prices and stock in the admin (the seed sets 20 per variant as a placeholder)
- [ ] Stripe account verified; live keys in place; webhook endpoint `https://filthycasual.com/api/stripe/webhook` subscribed to `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed`, `checkout.session.expired`
- [ ] Stripe Tax registrations for the states you must collect in, then `STRIPE_AUTOMATIC_TAX=1`
- [ ] One real end-to-end test order in live mode, refunded afterwards
- [ ] Order emails (Stripe receipts can be switched on in the Dashboard as a first step)
- [ ] Privacy, terms and returns pages written
- [ ] Every red PLACEHOLDER stamp gone (real photos, real copy)
