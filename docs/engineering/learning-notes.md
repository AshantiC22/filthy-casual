# What I learned building this

Notes for future me, and for anyone reading the repo. Each one is something this project actually taught me, with where it shows up.

## Product and design
- **Taste is a spec.** "Make it not look AI" wasn't actionable until it became rules: one loud move per section, "filthy" once per page, Courier only on tags, CTAs that name the thing. Now every review checks against [`design-rules.md`](../brand/design-rules.md).
- **Say what it must not be.** The list of rejections (announcement stripes, boxed arrows, pill buttons, copying a competitor's sections) saved more time than the list of wants.
- **Design tokens are names for decisions.** `text-3` means "notes and meta on the page ground", not "#8F8676". Naming by job is what lets the Parchment theme flip every component at once.
- **Contrast is maths, not opinion.** WCAG contrast is (L₁ + 0.05)/(L₂ + 0.05) on relative luminance. The build checks 22 pairs and fails if one drops below 4.5:1. The mustard focus ring passes on ink (9.1:1) and fails on paper, which is why Parchment uses deep crimson.
- **Design the largest state.** Accordions open, the longest product name, an error showing. Fixed-height boxes break on the state nobody drew.

## Front-end engineering
- **The component lifecycle** is load → render → mutate → persist → sync. Every page and the bag drawer follow it, and so does the React store.
- **Referential stability.** A list or function recreated on every render is a new value, and it broke click handlers until I cached them. The same rule is why React has `useMemo` and `useCallback`.
- **Immutability is how React notices change.** The bag functions return a new `Map` instead of editing the old one.
- **Frame budget.** Scroll events fire faster than the screen refreshes. Do the work once per `requestAnimationFrame`, and only call `setState` when something visible changed.
- **Clean up everything you start.** Timers, observers, listeners and animation frames are all removed when a component goes away. The bundle's helpers return a `cleanup` function for the same reason.
- **Event delegation.** One listener on the size grid handles every size button, instead of one listener per button.
- **CSS `min-width: auto`** is why grid and flex children overflow. `minmax(0, 1fr)` is the fix.
- **Know your sandbox.** The canvas blocks form submission, and the Design System blocks preview scripts unless there's a bundle. Read the host's rules before debugging your own code.

## Algorithms and data structures (details in [`algorithms.md`](algorithms.md))
- **Pick the structure for the guarantee, not only the speed.** The bag `Map` isn't faster for 5 items; it makes duplicate lines impossible.
- **Hidden O(n) inside a loop.** `indexOf` inside a sort comparator quietly makes a sort O(n² log n). Build a lookup map first.
- **Uniform spacing turns search into division.** Evenly spaced cards mean the nearest card is `round(x / step)`, O(1). Uneven cards would need binary search.
- **Binary search isn't only for arrays of numbers.** "Which stage is the order in" is an upper-bound search over sorted times.
- **Closed forms beat simulation.** Rail inertia is a geometric series, so the landing point can be computed in O(1) instead of stepping frame by frame.
- **Keep the slow version as the oracle.** Every optimisation here (one-pass facet counts, O(1) business days, the glide formula) is tested against the obvious version. That's how the weekend bug got caught.
- **Property-based testing, small version.** A seeded random generator made 300 catalogues and filter sets. Comparing fast and naive facet counts on all of them is stronger than a few hand-picked cases, and a failing seed replays exactly.
- **Floating point.** 0.1 + 0.2 ≠ 0.3. Money is integer cents.
- **Rejection sampling.** The ransom letters redraw until colour and typeface both differ from the last letter. The expected number of draws is 1/p, here about 1.7.

## Process (the software life cycle)
- **Requirements → design → build → test → release → maintain** isn't a waterfall here. Every section went around the loop in a day. Writing down each failure by stage ([`sdlc-log.md`](sdlc-log.md)) showed most bugs were requirements or sandbox misunderstandings, not typos.
- **Reproducible builds.** If the canvas can't be rebuilt byte for byte from the repo, the repo isn't the source of truth. CI checks it on every push.
- **Optimistic concurrency.** Publishing with a base version means the server refuses my change if someone edited since I read it. It's the same idea as Git rejecting a push when you're behind.
- **Fail loudly.** Scripted edits assert their anchor exists. A crash I see beats a silent skip.
- **A visual definition of done.** A change isn't done until I've looked at a screenshot in the real viewer, on desktop and mobile.

## Phase 2: the real store
- **A compiler is just tokens → tree → output.** Turning the canvas into React needed a tokenizer, a stack to build the tree, and a walk to emit JSX. Knowing that pattern made a "port 50 pages" job into one ~420-line tool.
- **Read the runtime you're replacing.** The canvas runtime turned out to be React itself. Reading its source gave the exact rules for whitespace, list keys and conditions, so the port matches instead of approximating.
- **PCI scope is a design choice.** If card numbers never touch our server (Stripe's Payment Element sends them straight to Stripe), we stay out of most of PCI's rules. That's why the card fields are Stripe's, not ours.
- **The server sets the price.** Anything the browser sends can be edited, so totals are recomputed from the database. The test literally sends a one-cent price.
- **Webhooks are the source of truth, and they repeat.** A shopper can close the tab before the return page loads, and Stripe retries deliveries. So "paid" is decided by a signature-verified webhook, and marking paid is idempotent (a row lock plus a flag).
- **Config lives in the environment.** Secrets, the database URL and Stripe keys come from environment variables (the twelve-factor app idea). The repo has `.env.example` files and never the values.
- **Plan terms are requirements too.** Vercel's free plan is non-commercial only, which matters for a store. Read the terms before choosing a host. (The store is going on AWS anyway: decision 19.)
- **StrictMode double-mounts on purpose.** It surfaced code that wasn't safe to run twice (two Stripe sessions); a sequence number fixed it.

## Business
- **The blank decides the copy.** Fit notes ("runs a little small, go up one" for the tee; "true to size" for the cutoff) come from the actual supplier listings, not from what sounds good.
- **Test the physical product before selling it.** Order samples and wash-test the DTF prints for cracking, peeling and fading. It takes weeks, so it runs alongside the build.
- **Placeholders are debt with interest.** Fake products and stand-in photos look done and quietly become lies. Stamp them red until they're real.
