import Link from "next/link";

import { Mark } from "./Mark";
import { Wordmark } from "./Wordmark";

const COLUMNS: { heading: string; links: { href: string; label: string }[] }[] = [
  {
    heading: "Product",
    links: [
      { href: "/upload", label: "Upload a photo" },
      { href: "/example-report", label: "Example report" },
      { href: "/blog", label: "Blog" },
    ],
  },
  {
    heading: "Account",
    links: [
      { href: "/login", label: "Log in" },
      { href: "/signup", label: "Sign up free" },
    ],
  },
];

// Every link above points at a route that actually exists in this app
// (see app/*/page.tsx) -- no invented Privacy/Terms links, since those
// pages don't exist yet.
export function SiteFooter() {
  return (
    <footer className="site">
      <div className="site-footer-top">
        <div className="site-footer-brand">
          <Link href="/" className="brand-lockup">
            <Mark size={20} />
            <Wordmark />
          </Link>
          <p>
            Auraxx is a portfolio project, not a commercial product. Built on classical computer vision,
            calibrated against real photos, honest about what it doesn&rsquo;t know yet.
          </p>
        </div>
        <nav className="site-footer-links">
          {COLUMNS.map((column) => (
            <div key={column.heading}>
              <h3>{column.heading}</h3>
              <ul>
                {column.links.map((link) => (
                  <li key={link.href}>
                    <Link href={link.href}>{link.label}</Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </nav>
      </div>
      <div className="site-footer-bottom">
        <span>&copy; 2026 Auraxx</span>
        <span>Measurements, not verdicts.</span>
      </div>
    </footer>
  );
}
