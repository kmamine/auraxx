/** The Auraxx wordmark -- real styled text (Fraunces, tightened tracking),
 * not a baked logo image. See brand/identity.md section 02: no icon
 * overlay on the wordmark itself, the double-x just reads with quiet
 * intentionality in the display face. Stays crisp and accessible as text. */
export function Wordmark({ className }: { className?: string }) {
  return <span className={`wordmark ${className ?? ""}`}>Auraxx</span>;
}
