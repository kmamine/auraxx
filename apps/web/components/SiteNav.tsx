"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { List, X } from "@phosphor-icons/react";

import { Mark } from "./Mark";
import { Wordmark } from "./Wordmark";

const LINKS = [
  { href: "/blog", label: "Blog" },
  { href: "/upload", label: "Upload" },
  { href: "/login", label: "Log in" },
];

// Sticky nav that picks up a soft blur/shadow once the page has scrolled
// past its own top edge. The sentinel + IntersectionObserver pattern is
// the standard way to detect "has the user scrolled at all" without a
// raw window scroll listener (which re-renders every frame) -- the
// observer only fires on the one discrete transition.
export function SiteNav() {
  const pathname = usePathname();
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const sentinelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = sentinelRef.current;
    if (!el) return;
    const observer = new IntersectionObserver(([entry]) => setScrolled(!entry.isIntersecting));
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    setMenuOpen(false);
  }, [pathname]);

  return (
    <>
      <div ref={sentinelRef} className="nav-sentinel" aria-hidden="true" />
      <nav className={`top${scrolled ? " scrolled" : ""}`}>
        <Link href="/" className="brand-lockup">
          <Mark size={18} />
          <Wordmark />
        </Link>
        <div className="top-links">
          {LINKS.map((link) => (
            <Link key={link.href} href={link.href}>
              {link.label}
            </Link>
          ))}
          <Link href="/signup" className="nav-cta">
            Sign up free
          </Link>
        </div>
        <button
          type="button"
          className="nav-burger"
          aria-label={menuOpen ? "Close menu" : "Open menu"}
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? <X size={22} weight="bold" /> : <List size={22} weight="bold" />}
        </button>
      </nav>
      <div className={`nav-mobile-panel${menuOpen ? " open" : ""}`} aria-hidden={!menuOpen}>
        {LINKS.map((link) => (
          <Link key={link.href} href={link.href} onClick={() => setMenuOpen(false)} tabIndex={menuOpen ? 0 : -1}>
            {link.label}
          </Link>
        ))}
        <Link
          href="/signup"
          className="nav-cta"
          onClick={() => setMenuOpen(false)}
          tabIndex={menuOpen ? 0 : -1}
        >
          Sign up free
        </Link>
      </div>
    </>
  );
}
