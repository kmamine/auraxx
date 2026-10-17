"use client";

import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import Image from "next/image";
import { useGSAP } from "@gsap/react";
import { gsap } from "../lib/gsap";
import {
  HERO_CALLOUTS,
  HERO_FACE_OVAL,
  HERO_FACE_SHAPE,
  HERO_MESH_EDGES,
  HERO_MESH_POINTS,
  HERO_NAMED_POINTS,
  HERO_PALETTE,
  HERO_PHOTO_SRC,
} from "../lib/heroPoints";

// Builds a smooth closed SVG path from the real face-oval contour points
// (Catmull-Rom -> cubic Bezier conversion) so the traced outline reads as
// a curve, not a faceted polygon.
function ovalPath(points: { x: number; y: number }[]): string {
  const n = points.length;
  const p = (i: number) => points[((i % n) + n) % n];
  let d = `M ${p(0).x} ${p(0).y}`;
  for (let i = 0; i < n; i++) {
    const p0 = p(i - 1);
    const p1 = p(i);
    const p2 = p(i + 1);
    const p3 = p(i + 2);
    const c1x = p1.x + (p2.x - p0.x) / 6;
    const c1y = p1.y + (p2.y - p0.y) / 6;
    const c2x = p2.x - (p3.x - p1.x) / 6;
    const c2y = p2.y - (p3.y - p1.y) / 6;
    d += ` C ${c1x} ${c1y} ${c2x} ${c2y} ${p2.x} ${p2.y}`;
  }
  return d + " Z";
}

const DOT_KEYS = [
  "forehead_top",
  "temple_left",
  "temple_right",
  "cheekbone_left",
  "cheekbone_right",
  "jaw_corner_left",
  "jaw_corner_right",
  "chin",
] as const;

// Fixed "parking spots" for the callout chips, in the same 0-100 original-
// photo coordinate space as every other point here -- open background to
// the right of the face, not tied to a specific landmark. Mapped through
// the same crop below, so they stay off the face at any viewport shape.
const CALLOUT_LAYOUT: Record<string, { chipX: number; chipY: number }> = {
  forehead: { chipX: 71, chipY: 23 },
  cheekbone: { chipX: 71, chipY: 41 },
  jaw: { chipX: 71, chipY: 60 },
};

interface CropWindow {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

const FULL_WINDOW: CropWindow = { x0: 0, y0: 0, x1: 100, y1: 100 };

// The photo now covers the entire hero edge to edge (object-fit: cover)
// instead of sitting in a square panel, so its visible crop changes with
// the viewport's own aspect ratio -- wide screens crop top/bottom, tall
// screens crop left/right, same math the browser itself uses for cover.
// Every real point in lib/heroPoints.ts is in the ORIGINAL photo's 0-100
// space; this is the one place that photo-to-viewport crop is computed,
// so the rest of the component can keep using those real coordinates
// directly instead of hand-adjusting them per breakpoint.
function useCoverCrop(ref: React.RefObject<HTMLElement | null>): CropWindow {
  const [crop, setCrop] = useState<CropWindow>(FULL_WINDOW);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const measure = () => {
      const { width, height } = el.getBoundingClientRect();
      if (!width || !height) return;
      if (width >= height) {
        const visibleHeightFraction = (height / width) * 100;
        const y0 = 50 - visibleHeightFraction / 2;
        setCrop({ x0: 0, y0, x1: 100, y1: y0 + visibleHeightFraction });
      } else {
        const visibleWidthFraction = (width / height) * 100;
        const x0 = 50 - visibleWidthFraction / 2;
        setCrop({ x0, y0: 0, x1: x0 + visibleWidthFraction, y1: 100 });
      }
    };

    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, [ref]);

  return crop;
}

function mapPoint(point: { x: number; y: number }, crop: CropWindow) {
  const w = crop.x1 - crop.x0;
  const h = crop.y1 - crop.y0;
  return {
    x: ((point.x - crop.x0) / w) * 100,
    y: ((point.y - crop.y0) / h) * 100,
  };
}

// A point whose real position falls outside the current crop window is a
// feature the viewport genuinely cropped away (a very wide or very tall
// screen showing only a slice of the square source photo) -- skip
// rendering it rather than let it sit pinned at a clipped 0%/100% edge.
function inWindow(p: { x: number; y: number }) {
  return p.x >= 1 && p.x <= 99 && p.y >= 1 && p.y <= 99;
}

export function HeroAnalysis({ children }: { children: ReactNode }) {
  const root = useRef<HTMLDivElement>(null);
  const frameRef = useRef<HTMLDivElement>(null);
  const crop = useCoverCrop(frameRef);
  const path = ovalPath(HERO_FACE_OVAL);
  const viewBox = `${crop.x0} ${crop.y0} ${crop.x1 - crop.x0} ${crop.y1 - crop.y0}`;

  useGSAP(
    () => {
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const el = (sel: string) => gsap.utils.toArray<HTMLElement | SVGElement>(sel, root.current);

      if (reduce) {
        gsap.set(
          el(".ha-mesh-dot, .ha-mesh-edge, .ha-oval, .ha-leader, .ha-dot, .ha-callout, .ha-report"),
          { opacity: 0, clearProps: "transform" },
        );
        gsap.set(el(".ha-oval, .ha-leader, .ha-dot, .ha-callout, .ha-report, .ha-callout-raw"), {
          opacity: 1,
          clearProps: "transform",
        });
        gsap.set(".ha-oval", { strokeDashoffset: 0 });
        gsap.set(el(".ha-callout-raw"), { fontSize: "0.85rem", opacity: 0.65 });
        gsap.set(el(".ha-callout-value"), { opacity: 1, y: 0 });
        return;
      }

      const ovalEl = root.current?.querySelector<SVGPathElement>(".ha-oval");
      const length = ovalEl?.getTotalLength() ?? 0;
      gsap.set(".ha-oval", { opacity: 0, strokeDasharray: length, strokeDashoffset: length });
      gsap.set(el(".ha-mesh-dot"), { opacity: 0, scale: 0 });
      gsap.set(el(".ha-mesh-edge"), { opacity: 0 });
      gsap.set(el(".ha-dot, .ha-leader, .ha-callout, .ha-report"), { opacity: 0 });
      gsap.set(el(".ha-callout-raw"), { opacity: 0, fontSize: "1.5rem" });
      gsap.set(el(".ha-callout-value"), { opacity: 0, y: 8 });

      // A long, deliberately staged sequence: dense detection first (every
      // point the model found, then how they connect), then a hard cut
      // down to the few features that actually drive a recommendation,
      // each one proven with its real number before that number steps
      // back and the plain-language read takes over. Every beat gets a
      // real pause so it registers as its own step, not a blur of motion.
      const tl = gsap.timeline({ delay: 0.8, defaults: { ease: "power2.out" } });

      // 1. Scan sweep -- "reading" the photo
      tl.to(".ha-scanline", { opacity: 1, duration: 0.3 })
        .to(".ha-scanline", { top: "100%", duration: 1.3, ease: "power1.inOut" }, "<")
        .to(".ha-scanline", { opacity: 0, duration: 0.3 }, "-=0.2")

        // 2. Dense point cloud -- all 478 real detected landmarks light up
        // at once, in a scattered (not top-to-bottom) order, like a sensor
        // array acquiring lock.
        .to(
          el(".ha-mesh-dot"),
          { opacity: 1, scale: 1, duration: 0.5, stagger: { each: 0.0013, from: "random" }, ease: "power1.out" },
          "+=0.15",
        )
        .to({}, { duration: 0.4 })

        // 3. Dense mesh -- the real official MediaPipe tesselation (2556
        // edges) connects those points into a full wireframe.
        .to(el(".ha-mesh-edge"), { opacity: 0.85, duration: 0.6, stagger: 0.00065 }, "+=0.05")
        .to({}, { duration: 0.85 })

        // 4. Reduce -- the dense mesh falls away; the real contour and the
        // handful of points that actually feed a recommendation remain.
        .to(el(".ha-mesh-dot"), { opacity: 0, duration: 0.6, stagger: { each: 0.0006, from: "random" } }, "+=0.1")
        .to(el(".ha-mesh-edge"), { opacity: 0, duration: 0.5, stagger: 0.0003 }, "<")
        .to(".ha-oval", { opacity: 0.98, strokeDashoffset: 0, duration: 1.7, ease: "power1.inOut" }, "-=0.5")
        .to(el(".ha-dot"), { opacity: 1, scale: 1, duration: 0.5, stagger: 0.15, ease: "back.out(2.4)" }, "-=1.1")
        .to(".ha-leader", { opacity: 1, duration: 0.5 }, "+=0.2")

        // 5. Measure -- each feature's real number, read out in sequence.
        .to(el(".ha-callout"), { opacity: 1, duration: 0.4, stagger: 0.75, ease: "power2.out" }, "+=0.2")
        .to(el(".ha-callout-raw"), { opacity: 1, scale: 1.08, duration: 0.4, stagger: 0.75 }, "<0.1")
        .to(el(".ha-callout-raw"), { scale: 1, duration: 0.3, stagger: 0.75 }, "<0.4")

        // 6. Interpret -- each number shrinks into a small caption as its
        // plain-language read fades in underneath it. A real font-size
        // tween, not transform: scale -- scale doesn't reflow, so the
        // chip (a normal flex column, not an absolute-position guess)
        // can size itself correctly at every point in the transition
        // instead of the chip's box and the shrinking text disagreeing
        // about how much room the text needs.
        .to(el(".ha-callout-raw"), { fontSize: "0.85rem", opacity: 0.65, duration: 0.6, stagger: 0.6 }, "+=0.7")
        .to(el(".ha-callout-value"), { opacity: 1, y: 0, duration: 0.6, stagger: 0.6 }, "<")

        // 7. Conclude -- the real recommendation this feeds.
        .to(".ha-report", { opacity: 1, y: 0, duration: 0.9, ease: "power3.out" }, "+=0.5");
    },
    { scope: root },
  );

  return (
    <div className="hero-analysis" ref={root}>
      <div className="photo-frame" ref={frameRef}>
        <div className="ha-bg" />
        <Image
          src={HERO_PHOTO_SRC}
          alt="Illustrative example of a photo Auraxx can analyze, background removed"
          fill
          priority
          sizes="100vw"
          style={{ objectFit: "cover" }}
        />
        <div className="scrim" />
        <div className="ha-scanline" />
        <div className="ha-copy">{children}</div>
        <svg className="ha-overlay" viewBox={viewBox} preserveAspectRatio="none">
          <g className="ha-mesh">
            {HERO_MESH_EDGES.map(([i, j]) => {
              const a = HERO_MESH_POINTS[i];
              const b = HERO_MESH_POINTS[j];
              return (
                <line
                  key={`${i}-${j}`}
                  className="ha-mesh-edge"
                  x1={a.x}
                  y1={a.y}
                  x2={b.x}
                  y2={b.y}
                  vectorEffect="non-scaling-stroke"
                />
              );
            })}
          </g>
          <path className="ha-oval" d={path} fill="none" vectorEffect="non-scaling-stroke" />
          {HERO_CALLOUTS.map((c) => {
            const anchor = HERO_NAMED_POINTS[c.anchor];
            const layout = CALLOUT_LAYOUT[c.id];
            if (!inWindow(mapPoint({ x: layout.chipX, y: layout.chipY }, crop))) return null;
            return (
              <line
                key={`line-${c.id}`}
                className="ha-leader"
                x1={anchor.x}
                y1={anchor.y}
                x2={layout.chipX}
                y2={layout.chipY}
                vectorEffect="non-scaling-stroke"
              />
            );
          })}
        </svg>
        {HERO_MESH_POINTS.map((p0, i) => {
          const p = mapPoint(p0, crop);
          if (!inWindow(p)) return null;
          return <div key={i} className="ha-mesh-dot" style={{ left: `${p.x}%`, top: `${p.y}%` }} />;
        })}
        {DOT_KEYS.map((key) => {
          const p0 = mapPoint(HERO_NAMED_POINTS[key], crop);
          if (!inWindow(p0)) return null;
          return <div key={key} className="ha-dot" style={{ left: `${p0.x}%`, top: `${p0.y}%` }} />;
        })}
        {HERO_CALLOUTS.map((c) => {
          const layout = mapPoint({ x: CALLOUT_LAYOUT[c.id].chipX, y: CALLOUT_LAYOUT[c.id].chipY }, crop);
          if (!inWindow(layout)) return null;
          return (
            <div key={c.id} className="ha-callout" style={{ left: `${layout.x}%`, top: `${layout.y}%` }}>
              <span className="ha-callout-label">{c.label}</span>
              <span className="ha-callout-numbers">
                <span className="ha-callout-raw">{c.raw}</span>
                <span className="ha-callout-value">{c.value}</span>
              </span>
            </div>
          );
        })}
        <div className="ha-report">
          <span className="ha-report-label">Real pipeline output</span>
          <strong className="ha-report-title">
            {HERO_FACE_SHAPE} face &middot; {HERO_PALETTE.name} palette
          </strong>
          <div className="ha-report-swatches">
            {HERO_PALETTE.colors.map((c) => (
              <span key={c.name} className="ha-report-sw" style={{ background: c.hex }} title={c.name} />
            ))}
          </div>
        </div>
        <div className="label-chip">
          <span className="tag">Illustrative example</span>
        </div>
      </div>
    </div>
  );
}
