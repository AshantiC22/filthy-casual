# FILTHY CASUAL

**Too Filthy to Be Ordinary.** The storefront for an independent gym-to-street clothing brand: designed, documented and built by its founder.

**Live demo:** https://ashantic22.github.io/filthy-casual/ (a showcase build: browse, add to bag and check out; nothing is charged).

![Home page: the Watchers navbar and the Drop 01 hero](docs/images/home-hero.webp)

## What this is
FILTHY CASUAL sells oversized tees and cutoffs that go from the gym to the street. This repo holds the whole store:
1. **The design:** 52 interactive canvas pages and components, desktop and mobile, generated from Python.
2. **The storefront:** a React app *compiled* from that design, so the site is pixel-identical to what was approved.
3. **The API:** Django + Postgres. Server-side pricing, orders, stock, order lookup, newsletter, contact and an admin.
4. **Payments:** Stripe Checkout Sessions with Stripe's Payment Element inside our own checkout page.
5. **The docs:** why each decision was made, every algorithm with its complexity, and what broke and how it was fixed.

| | Status |
|---|---|
| Phase 1: design + Design System | ✅ Done |
| Phase 2: production build | ✅ Storefront, API, admin and checkout working end to end in demo mode; Stripe test-mode run next |
| Phase 3: business setup (domain, pricing, shipping, tax, legal) | Runs alongside |
| Phase 4: product photos + launch | After sample wash tests |

## Engineering highlights
- **A compiler from design to code.** `tools/web/dc2react.py` turns 34 canvas components into React components (tokenizer → stack-built tree → JSX, with scoped CSS). CI recompiles on every push and fails if the committed output drifts.
- **One source of truth.** The same Python generators build the design canvas, the Design System and, through the compiler, the storefront. The product catalog in the database is exported from the same product data.
- **Money is safe by construction:**
  - prices come from the database, never the browser;
  - all amounts are integer cents;
  - the card goes straight to Stripe;
  - a signature-verified webhook marks orders paid *exactly once* (row lock plus flag), so retries never double-take stock.
- **Tests:**
  - 31 front-end unit tests at 98–100% line coverage, with no dependencies;
  - 25 API tests, including price tampering, sold-out sizes, forged webhook signatures, idempotent payment and rate limits;
  - Stripe mocked throughout.
- **Algorithms with proofs:**
  - one-pass filter counts, checked against the naive version on 300 random catalogues;
  - O(1) business-day maths, checked against the loop;
  - closed-form fling physics, checked against simulation.
  - See [algorithms.md](docs/engineering/algorithms.md).
- **Reproducible builds.** CI rebuilds the canvas, the catalog and the compiled pages from source and fails on any difference. It also runs Django's production deploy checks and a WCAG contrast check on the design tokens.

## Screens
| Product page | Checkout | 404 |
|---|---|---|
| ![Signature Cutoff product page](docs/images/product-page.webp) | ![Checkout](docs/images/checkout.webp) | ![404 page](docs/images/404.webp) |

## Stack
- **Front end:** React 19, React Router 7, Vite 7. Pages compiled from the Claude Design canvas.
- **Back end:** Django 5.2, PostgreSQL (SQLite locally), gunicorn, WhiteNoise.
- **Payments:** Stripe Checkout Sessions (`ui_mode: "elements"`), Payment Element, Stripe Tax (when enabled).
- **Design pipeline:** Python 3.13 + numpy. Design tokens → CSS variables + Tailwind preset.
- **CI:** GitHub Actions (web, API and design jobs).
- **Hosting (next):** AWS: CloudFront + S3, ECS Fargate, RDS Postgres, Secrets Manager, CloudWatch, all in Terraform and deployed by GitHub Actions through OIDC. Built as a course: [aws-course.md](docs/learning/aws-course.md).

## Run it
**In VS Code (Windows, macOS or Linux):** open the folder, then run the task **Setup (first time)** (Terminal → Run Task). After that, **Ctrl+Shift+B** starts the API and the storefront together and opens the browser. **Run and Debug → Debug API** stops on breakpoints in the Django code.

**By hand:**
```bash
# API on :8000 (demo mode: orders are marked paid, no money moves)
cd api && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python manage.py migrate && python manage.py seed_catalog
DEMO_CHECKOUT=1 python manage.py runserver

# Storefront on :5173 (forwards /api to :8000)
cd web && npm install && npm run dev

# Tests
cd web && npm test                 # front-end rules
cd api && python manage.py test    # API
```
Stripe test mode, deployment and the launch checklist are in [deploy.md](docs/engineering/deploy.md).

## Docs
Start at [docs/README.md](docs/README.md):
- [How everything connects](docs/engineering/architecture.md)
- [Algorithms and complexity](docs/engineering/algorithms.md)
- [What broke and how it was fixed](docs/engineering/sdlc-log.md), by life-cycle stage
- [Decisions and why](docs/engineering/decisions.md)
- [What I learned](docs/engineering/learning-notes.md)
- [Running and deploying](docs/engineering/deploy.md)
- [AWS from scratch to pro](docs/learning/aws-course.md)

## How it was built
Designed and directed by the founder, with Claude (Anthropic) as an AI pair: it wrote code to the founder's direction, and every change was checked in a real browser before it was kept. Decisions, failures and fixes are logged in `docs/`, so the reasoning is visible, not just the result.

## Rights
© 2026 FILTHY CASUAL. All rights reserved. The brand name, logo, artwork and photography are not licensed for reuse. The code is shared for review.
