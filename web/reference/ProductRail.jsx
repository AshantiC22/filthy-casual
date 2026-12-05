// FILTHY CASUAL — ProductRail (hooks version for the real site build)
// Same behaviour as the design canvas component: eased arrow paging, mouse drag with inertia + snap,
// keyboard arrows, live progress bar / counter / edge fades, wishlist, quick add, add-to-bag toast.
// Class names match the canvas CSS (pr-*, pc2-*), so the styles port over as-is.
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

const easeOutQuart = (p) => 1 - Math.pow(1 - p, 4);
const pad2 = (n) => String(n).padStart(2, "0");
const prefersReducedMotion = () =>
  typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

/** Timers that are cleared automatically when the component unmounts. */
function useTimers() {
  const timers = useRef(new Map());
  useEffect(() => () => timers.current.forEach(clearTimeout), []);
  return useCallback((key, fn, ms) => {
    clearTimeout(timers.current.get(key));
    timers.current.set(key, setTimeout(() => { timers.current.delete(key); fn(); }, ms));
  }, []);
}

/** Scroll position → derived UI state (progress, edges, visible window). Re-measured on scroll + resize. */
function useRailMetrics(trackRef, step, count) {
  const [m, setM] = useState({ prog: 0, frac: 1, canPrev: false, canNext: false, first: 0, vis: 1 });
  useEffect(() => {
    const t = trackRef.current;
    if (!t) return;
    let raf = 0;
    const measure = () => {
      raf = 0;
      const max = Math.max(0, t.scrollWidth - t.clientWidth);
      const x = t.scrollLeft;
      const next = {
        prog: max ? x / max : 0,
        frac: Math.min(1, t.clientWidth / t.scrollWidth),
        canPrev: x > 4,
        canNext: x < max - 4,
        first: Math.min(count - 1, Math.round(x / step)),
        vis: Math.max(1, Math.floor(t.clientWidth / step)),
      };
      setM((o) => (Object.keys(next).every((k) => Math.abs(o[k] - next[k]) < 0.002) ? o : next));
    };
    const schedule = () => { if (!raf) raf = requestAnimationFrame(measure); };
    const ro = new ResizeObserver(schedule);
    ro.observe(t);
    t.addEventListener("scroll", schedule, { passive: true });
    measure();
    return () => { cancelAnimationFrame(raf); ro.disconnect(); t.removeEventListener("scroll", schedule); };
  }, [trackRef, step, count]);
  return m;
}

/** Fade + rise the cards in the first time the rail enters the viewport. */
function useReveal(ref) {
  const [shown, setShown] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || !("IntersectionObserver" in window)) { setShown(true); return; }
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setShown(true); io.disconnect(); } }, { threshold: 0.12 });
    io.observe(el);
    return () => io.disconnect();
  }, [ref]);
  return shown;
}

export default function ProductRail({ title, products, layout = "desktop", onAddToBag, onWishlist, viewAllHref = "#" }) {
  const mobile = layout === "mobile";
  const cfg = mobile ? { cw: 250, ih: 312, gap: 10, pad: 12 } : { cw: 330, ih: 412, gap: 12, pad: 16 };
  const step = cfg.cw + cfg.gap;

  const rootRef = useRef(null);
  const trackRef = useRef(null);
  const anim = useRef(0);
  const drag = useRef(null);
  const suppressClick = useRef(false);
  const later = useTimers();

  const revealed = useReveal(rootRef);
  const { prog, frac, canPrev, canNext, first, vis } = useRailMetrics(trackRef, step, products.length);

  const [wish, setWish] = useState({});     // id → saved?
  const [openQa, setOpenQa] = useState({}); // id → quick add open (touch)
  const [added, setAdded] = useState({});   // id → size just added
  const [toast, setToast] = useState(null); // { lead, name, tail }

  useEffect(() => () => cancelAnimationFrame(anim.current), []);

  const maxScroll = () => { const t = trackRef.current; return t ? Math.max(0, t.scrollWidth - t.clientWidth) : 0; };

  const animateTo = useCallback((target, dur) => {
    const t = trackRef.current;
    if (!t) return;
    cancelAnimationFrame(anim.current);
    const from = t.scrollLeft, d = target - from;
    if (Math.abs(d) < 1 || prefersReducedMotion()) { t.scrollLeft = target; t.style.scrollSnapType = ""; return; }
    const ms = dur ?? Math.min(950, 420 + Math.abs(d) * 0.32);
    const t0 = performance.now();
    t.style.scrollSnapType = "none"; // snap would fight the tween
    const tick = (now) => {
      const p = Math.min(1, (now - t0) / ms);
      t.scrollLeft = from + d * easeOutQuart(p);
      if (p < 1) anim.current = requestAnimationFrame(tick);
      else { anim.current = 0; t.style.scrollSnapType = ""; }
    };
    anim.current = requestAnimationFrame(tick);
  }, []);

  const go = useCallback((dir) => {
    const t = trackRef.current;
    if (!t) return;
    const cur = Math.round(t.scrollLeft / step);
    animateTo(Math.max(0, Math.min(maxScroll(), (cur + dir * Math.max(1, vis - 1)) * step)));
  }, [animateTo, step, vis]);

  const snap = useCallback(() => {
    const t = trackRef.current;
    if (t) animateTo(Math.min(maxScroll(), Math.round(t.scrollLeft / step) * step), 480);
  }, [animateTo, step]);

  // Mouse drag with velocity tracking, inertia, then snap. Touch keeps native scrolling.
  const onPointerDown = (e) => {
    if (e.pointerType !== "mouse" || e.button !== 0) return;
    cancelAnimationFrame(anim.current);
    drag.current = { x: e.clientX, sl: trackRef.current.scrollLeft, moved: false, v: 0, lx: e.clientX, lt: e.timeStamp, id: e.pointerId };
  };
  const onPointerMove = (e) => {
    const d = drag.current, t = trackRef.current;
    if (!d) return;
    const dx = e.clientX - d.x;
    if (!d.moved) {
      if (Math.abs(dx) < 6) return;
      d.moved = true;
      t.setPointerCapture(d.id);
      t.style.scrollSnapType = "none";
      t.classList.add("drag");
    }
    t.scrollLeft = d.sl - dx;
    const dt = Math.max(1, e.timeStamp - d.lt);
    d.v = 0.75 * ((e.clientX - d.lx) / dt) + 0.25 * d.v;
    d.lx = e.clientX; d.lt = e.timeStamp;
  };
  const onPointerUp = () => {
    const d = drag.current, t = trackRef.current;
    drag.current = null;
    if (!d?.moved) return;
    t.classList.remove("drag");
    suppressClick.current = true;
    later("click", () => { suppressClick.current = false; }, 80);
    let v = -d.v * 16;
    if (prefersReducedMotion() || Math.abs(v) < 1.5) return snap();
    const glide = () => {
      v *= 0.93;
      t.scrollLeft += v;
      if (Math.abs(v) > 0.7 && t.scrollLeft > 0 && t.scrollLeft < maxScroll()) anim.current = requestAnimationFrame(glide);
      else snap();
    };
    anim.current = requestAnimationFrame(glide);
  };

  const showToast = (lead, name, tail) => {
    setToast({ lead, name, tail });
    later("toast", () => setToast(null), 2600);
  };
  const toggleWish = (p) => {
    const on = !wish[p.id];
    setWish((w) => ({ ...w, [p.id]: on }));
    onWishlist?.(p, on);
    if (on) showToast("Saved", p.name, "to wishlist");
  };
  const addToBag = (p, size) => {
    setAdded((a) => ({ ...a, [p.id]: size }));
    setOpenQa((q) => ({ ...q, [p.id]: false }));
    onAddToBag?.(p, size);
    showToast("Added", p.name, `size ${size}`);
    later(`added-${p.id}`, () => setAdded(({ [p.id]: _, ...rest }) => rest), 1900);
  };

  // Pointer-follow zoom: written straight to the element, no re-render per mousemove.
  const zoom = (e) => {
    if (e.pointerType !== "mouse" || drag.current) return;
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.querySelector("img").style.transformOrigin =
      `${((e.clientX - r.left) / r.width) * 100}% ${((e.clientY - r.top) / r.height) * 100}%`;
  };

  const thumbX = frac < 1 ? (prog * (1 - frac)) / frac * 100 : 0;
  const count = useMemo(() => `${pad2(first + 1)}–${pad2(Math.min(products.length, first + vis))}`, [first, vis, products.length]);

  return (
    <section ref={rootRef} className={`pr ${mobile ? "m" : ""} ${revealed ? "rv" : ""}`} aria-label={title}>
      <header className="pr-head">
        <h2 className="pr-title">{title}</h2>
        <a className="gall" href={viewAllHref}>View all</a>
        {!mobile && (
          <div className="pr-nav">
            <span className="pr-count" aria-hidden="true"><b>{count}</b> / {pad2(products.length)}</span>
            <button className="pr-arr pv" type="button" aria-label="Previous products" disabled={!canPrev} onClick={() => go(-1)}>‹</button>
            <button className="pr-arr nx" type="button" aria-label="Next products" disabled={!canNext} onClick={() => go(1)}>›</button>
          </div>
        )}
      </header>

      <div className={`pr-toast ${toast ? "show" : ""}`} role="status" aria-live="polite">
        {toast && <>{toast.lead} <em>{toast.name}</em> <span>{toast.tail}</span></>}
      </div>

      <div className="pr-vp">
        <div
          ref={trackRef}
          className="pr-track"
          tabIndex={0}
          role="region"
          aria-roledescription="carousel"
          aria-label={`${title}, use left and right arrow keys to scroll`}
          style={{ gap: cfg.gap, padding: `0 ${cfg.pad}px 8px`, scrollPaddingLeft: cfg.pad }}
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={onPointerUp}
          onPointerCancel={onPointerUp}
          onClickCapture={(e) => { if (suppressClick.current) { e.preventDefault(); e.stopPropagation(); } }}
          onKeyDown={(e) => {
            if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
            if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
          }}
        >
          {products.map((p, i) => {
            const saved = !!wish[p.id], size = added[p.id], open = !!openQa[p.id];
            return (
              <article key={p.id} className={`pc2 ${open ? "qa-open" : ""} ${size ? "added" : ""}`} style={{ width: cfg.cw, transitionDelay: `${i * 70}ms` }}>
                <div className="pc2-img" style={{ height: cfg.ih }} onPointerMove={zoom} onPointerLeave={(e) => { e.currentTarget.querySelector("img").style.transformOrigin = ""; }}>
                  <img src={p.img} alt={p.alt} draggable={false} />
                  <a className="pc2-link" href={p.href ?? "#"} aria-label={p.name} draggable={false} />
                  {p.badge && <span className={`pc2-badge ${p.badgeKind}`}>{p.badge}</span>}
                  <button className={`pc2-wish ${saved ? "on" : ""}`} type="button" aria-pressed={saved}
                    aria-label={`${saved ? "Remove" : "Save"} ${p.name} ${saved ? "from" : "to"} wishlist`} onClick={() => toggleWish(p)}>
                    {/* heart svg + .pc2-burst particles, same markup as the canvas */}
                  </button>
                  <button className="pc2-plus" type="button" aria-expanded={open} aria-label={`Quick add ${p.name}`}
                    onClick={() => setOpenQa((q) => ({ ...q, [p.id]: !q[p.id] }))}>+</button>
                  <div className="pc2-qa">
                    {size ? (
                      <><div className="pc2-done">Added to bag<b>Size {size}</b></div><span className="pc2-timer" /></>
                    ) : (
                      <>
                        <p><span>Quick add</span><span>Select size</span></p>
                        <div className="pc2-sizes">
                          {p.sizes.map((s) => {
                            const out = p.sold.includes(s);
                            return (
                              <button key={s} className="pc2-size" type="button" disabled={out}
                                aria-label={`Add ${p.name}, size ${s}${out ? ", sold out" : ""}`} onClick={() => addToBag(p, s)}>{s}</button>
                            );
                          })}
                        </div>
                      </>
                    )}
                  </div>
                </div>
                <div className="pc2-info">
                  <a className="pc2-name" href={p.href ?? "#"} draggable={false}>{p.name}</a>
                  <span className="pc2-rate"><b>★</b>{p.rate}</span>
                  <p className="pc2-meta">{p.meta}</p>
                  <p className="pc2-price">
                    {p.was ? <><span className="sale">{p.price}</span><s>{p.was}</s></> : <span>{p.price}</span>}
                  </p>
                </div>
              </article>
            );
          })}
        </div>
        <div className={`pr-fade l ${canPrev ? "on" : ""}`} aria-hidden="true" />
        <div className={`pr-fade r ${canNext ? "on" : ""}`} aria-hidden="true" />
      </div>

      <div className="pr-bar" aria-hidden="true">
        <span className="pr-thumb" style={{ width: `${frac * 100}%`, transform: `translateX(${thumbX}%)` }} />
      </div>
    </section>
  );
}
