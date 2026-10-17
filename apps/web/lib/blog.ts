import fs from "node:fs";
import path from "node:path";

import matter from "gray-matter";

// File-based blog, no external CMS or database. Each post is one .mdx file
// in content/blog/ with frontmatter; this just reads the directory. See
// docs/seo-keywords.md for the keyword research these posts are meant to
// cover, and the CMS decision this layout came from.
const POSTS_DIR = path.join(process.cwd(), "content", "blog");

export interface PostFrontmatter {
  title: string;
  description: string;
  date: string;
  keywords?: string[];
}

export interface PostSummary extends PostFrontmatter {
  slug: string;
}

export interface Post extends PostSummary {
  content: string;
}

function readSlugs(): string[] {
  if (!fs.existsSync(POSTS_DIR)) return [];
  return fs
    .readdirSync(POSTS_DIR)
    .filter((file) => file.endsWith(".mdx"))
    .map((file) => file.replace(/\.mdx$/, ""));
}

export function getAllPosts(): PostSummary[] {
  return readSlugs()
    .map((slug) => {
      const raw = fs.readFileSync(path.join(POSTS_DIR, `${slug}.mdx`), "utf8");
      const { data } = matter(raw);
      return { slug, ...(data as PostFrontmatter) };
    })
    .sort((a, b) => (a.date < b.date ? 1 : -1));
}

// `slug` comes straight from the dynamic route param (app/blog/[slug]/page.tsx)
// for any request-time slug, not just the ones generateStaticParams()
// pre-renders, so it's untrusted input here. Building a path from it
// directly (path.join(POSTS_DIR, `${slug}.mdx`)) would let a slug like
// "../../../../some-file" escape POSTS_DIR -- path.join doesn't block
// ".." segments, it just normalizes them. Checking membership against
// the real slugs on disk (readSlugs(), the same list generateStaticParams
// already trusts) closes that off entirely: only a filename that's
// actually a real post ever reaches the filesystem call.
export function getPostBySlug(slug: string): Post | null {
  if (!readSlugs().includes(slug)) return null;
  const filePath = path.join(POSTS_DIR, `${slug}.mdx`);
  const raw = fs.readFileSync(filePath, "utf8");
  const { data, content } = matter(raw);
  return { slug, content, ...(data as PostFrontmatter) };
}
