/** Auraxx's mark: a benchmark disc. A ring with a single transverse tick
 * scribed across its rim, the real surveying term for a fixed, trusted
 * reference point that later measurements are checked against. Not a
 * face, eye, or scanning icon -- see brand/identity.md section 02 and
 * app/icon.svg (the same mark, used as the favicon). Fills with
 * currentColor, so it matches surrounding text in inline contexts (beside
 * "Why?", loading states) and picks up the brand accent (Moss) only where
 * CSS targets it directly, such as the nav brand lockup. */
export function Mark({ size = 16, className }: { size?: number; className?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 256 256" fill="currentColor" className={className} aria-hidden="true">
      <path fillRule="evenodd" d="M128,56 a72,72 0 1,0 0.01,0 Z M128,72 a56,56 0 1,1 -0.01,0 Z" />
      <polygon points="193.25,65.62 147.95,57.64 145.35,72.42 190.65,80.4" />
    </svg>
  );
}
