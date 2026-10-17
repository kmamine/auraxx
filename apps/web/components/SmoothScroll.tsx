"use client";

import { useEffect } from "react";
import type { ReactNode } from "react";
import { ReactLenis, useLenis } from "lenis/react";
import { gsap, ScrollTrigger } from "../lib/gsap";

// Drives Lenis off GSAP's own ticker instead of its default rAF loop, and
// keeps ScrollTrigger's measurements in sync with Lenis's scroll position --
// the pairing GSAP and Lenis both document for using them together.
function LenisTicker() {
  const lenis = useLenis(ScrollTrigger.update);

  useEffect(() => {
    if (!lenis) return;

    const update = (time: number) => {
      lenis.raf(time * 1000);
    };

    gsap.ticker.add(update);
    gsap.ticker.lagSmoothing(0);

    return () => {
      gsap.ticker.remove(update);
    };
  }, [lenis]);

  return null;
}

// Site-wide smooth scroll. `respectReducedMotion` (Lenis's own default)
// disables smoothing for anyone with prefers-reduced-motion set, and
// `root` mode renders no wrapper element, so this never changes the DOM
// `globals.css` or the print stylesheet see -- just scroll physics.
export function SmoothScroll({ children }: { children: ReactNode }) {
  return (
    <ReactLenis root options={{ anchors: true, autoRaf: false }}>
      <LenisTicker />
      {children}
    </ReactLenis>
  );
}
