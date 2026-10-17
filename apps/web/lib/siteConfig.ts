// Single source of truth for the site's public URL -- read by layout.tsx
// (metadataBase, JSON-LD), sitemap.ts, and robots.ts, so there is exactly
// one place to update once a real domain exists. Falls back to a clearly
// provisional placeholder, not localhost, so a forgotten env var in
// production fails loudly in a crawled sitemap/schema rather than
// silently pointing at a dev host.
export const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://auraxx.example";
export const SITE_NAME = "Auraxx";
