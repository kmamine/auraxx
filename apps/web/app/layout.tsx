import type { Metadata } from "next";
import type { ReactNode } from "react";

import { SiteNav } from "../components/SiteNav";
import { SmoothScroll } from "../components/SmoothScroll";
import { SITE_NAME, SITE_URL } from "../lib/siteConfig";
import "lenis/dist/lenis.css";
import "./globals.css";

// Brand typefaces -- see brand/identity.md section 04. Fraunces (display,
// headlines only), IBM Plex Sans (body/UI), IBM Plex Mono (measurement
// data only, never prose) -- self-hosted via @font-face
// (public/fonts/, declared in globals.css), not next/font/google: that
// loader's bundled parser crashes on this Next.js version's Google Fonts
// CSS response for these families (a real, reproducible build failure,
// not a config mistake -- see the woff2 files' own provenance note in
// globals.css). Self-hosting is next/font's own documented alternative.

const title = "Auraxx: Know What Actually Suits You | Haircut, Beard & Color Advice";
const description =
  "Stop guessing. Upload a photo and get real haircut, beard, glasses, color, and skincare advice, with the reason behind every suggestion, not just a verdict.";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title,
  description,
  keywords: [
    "AI face analysis",
    "haircut recommendation",
    "beard style for face shape",
    "glasses frame recommendation",
    "color palette analysis",
    "skincare routine recommendation",
  ],
  alternates: { canonical: "/" },
  robots: { index: true, follow: true },
  openGraph: {
    title: "Auraxx: Know What Actually Suits You",
    description:
      "Stop guessing. Upload a photo and get real haircut, beard, color, and skincare advice, with the reason behind every suggestion.",
    type: "website",
    url: SITE_URL,
    siteName: SITE_NAME,
  },
  twitter: {
    card: "summary_large_image",
    title: "Auraxx: Know What Actually Suits You",
    description,
  },
};

// Organization + WebSite structured data -- read by search engines and AI
// answer engines alike (GEO/AIO: both favor clean, machine-readable facts
// over prose they have to infer meaning from). See brand/positioning.md's
// one-sentence summary for the description wording.
const organizationJsonLd = {
  "@context": "https://schema.org",
  "@type": "Organization",
  name: SITE_NAME,
  url: SITE_URL,
  description:
    "Auraxx is an AI styling platform that turns a photo into haircut, beard, glasses, color, and skincare recommendations, each one showing the real measurement behind it.",
};

const websiteJsonLd = {
  "@context": "https://schema.org",
  "@type": "WebSite",
  name: SITE_NAME,
  url: SITE_URL,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(organizationJsonLd) }}
        />
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(websiteJsonLd) }} />
        <div className="scroll-progress-track" aria-hidden="true" />
        <SmoothScroll>
          <SiteNav />
          {children}
        </SmoothScroll>
      </body>
    </html>
  );
}
