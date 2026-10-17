import type { ReactNode } from "react";

/** A section's entrance motion. Pure CSS, no JavaScript, no
 * IntersectionObserver: every .reveal element animates in automatically
 * on page load (staggered by DOM order via :nth-of-type in globals.css),
 * never gated on scrolling into view. A scroll-gated version was tried
 * first and found to leave content permanently invisible to any renderer
 * that doesn't simulate real scroll events, confirmed directly against
 * this page's own full-page screenshot tool, so it was dropped. See
 * .reveal in globals.css. */
export function ScrollReveal({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={`reveal${className ? ` ${className}` : ""}`}>{children}</div>;
}
