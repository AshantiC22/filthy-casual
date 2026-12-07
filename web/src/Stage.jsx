import { useEffect, useState } from "react";

// Picks the desktop (1440) or mobile (390) canvas design for the window and zooms it.
// The sizing rules live in src/lib/stage.js (unit-tested). CSS zoom (unlike transform:
// scale) keeps layout, scrolling and hit-testing in step.
import { stageFor, BREAKPOINT } from "./lib/stage.js";
export { stageFor, BREAKPOINT };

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

export default function Stage({ desktop: Desktop, mobile: Mobile }) {
  const width = useViewportWidth();
  const { desktop, design, zoom, bleed, off } = stageFor(width);
  const Page = desktop ? Desktop : Mobile;
  return (
    <div className="stage-outer" style={{ "--bleed": `${bleed}px`, "--off": `${off}px`, "--z": zoom }}>
      <main id="main" className={`stage ${desktop ? "d" : "m"}${bleed > 2 ? " bleed" : ""}`} style={{ width: design, zoom }}>
        <Page />
      </main>
    </div>
  );
}
