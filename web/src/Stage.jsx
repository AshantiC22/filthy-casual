import { useEffect, useState } from "react";

// The canvas designs are drawn at two widths: desktop 1440 and mobile 390.
// Stage picks the design for the window and zooms it to fit:
//   - 1100px and wider: desktop design, zoom = width / 1440, never above 1 (true size), centred.
//     Upscaling past 1 made the page look zoomed in on 1920px screens (founder feedback, Dec 2026).
//   - narrower: mobile design, zoom = width / 390 (capped at 1.6, then centred)
// CSS zoom (unlike transform: scale) keeps layout, scrolling and hit-testing in step.
// Browser zoom still enlarges text: zooming shrinks the CSS width, which switches to the
// mobile design and scales it up.
export const BREAKPOINT = 1100;
export const MAX_DESKTOP_ZOOM = 1;

export function useViewportWidth() {
  const [w, setW] = useState(() => (typeof window === "undefined" ? 1440 : window.innerWidth));
  useEffect(() => {
    let raf = 0;
    const on = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => setW(window.innerWidth));
    };
    window.addEventListener("resize", on);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", on);
    };
  }, []);
  return w;
}

export function stageFor(width) {
  const desktop = width >= BREAKPOINT;
  const design = desktop ? 1440 : 390;
  const zoom = desktop ? Math.min(width / 1440, MAX_DESKTOP_ZOOM) : Math.min(width / 390, 1.6);
  return { desktop, design, zoom: Math.round(zoom * 1000) / 1000 };
}

export default function Stage({ desktop: Desktop, mobile: Mobile }) {
  const width = useViewportWidth();
  const { desktop, design, zoom } = stageFor(width);
  const Page = desktop ? Desktop : Mobile;
  return (
    <div className="stage-outer">
      <main id="main" className="stage" style={{ width: design, zoom }}>
        <Page />
      </main>
    </div>
  );
}
