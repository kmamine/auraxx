"use client";

import { useEffect, useState } from "react";

/** Counts a stat up from 0 on mount. `value` is the real number; `suffix`
 * carries any trailing unit ("%", "+") so the numeric part stays a true
 * number the whole time, never interpolated text. Initializes its display
 * state to the real final value (not 0), so a no-JS render, a crawler, or
 * a screenshot taken before the effect runs still shows the correct
 * number; the count-up is a pure enhancement on top of that, playing
 * automatically on mount rather than waiting on a scroll event that may
 * never fire for a given renderer (see ScrollReveal.tsx for the same
 * lesson learned the hard way on this page). */
export function AnimatedStat({ value, suffix = "" }: { value: number; suffix?: string }) {
  const [display, setDisplay] = useState(value);

  useEffect(() => {
    if (typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return;
    }
    setDisplay(0);
    const duration = 900;
    const start = performance.now();
    let frame: number;
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      setDisplay(Math.round(eased * value));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [value]);

  return (
    <span>
      {display}
      {suffix}
    </span>
  );
}
