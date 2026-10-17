import type { Metadata } from "next";
import Link from "next/link";

import { getAllPosts } from "../../lib/blog";

export const metadata: Metadata = {
  title: "Auraxx blog: honest answers on face shape, color, and AI style advice",
  description:
    "Plain, specific writing on haircut, beard, color, and skincare questions, including what AI style tools actually measure and where they fall short.",
  alternates: { canonical: "/blog" },
};

export default function BlogIndexPage() {
  const posts = getAllPosts();

  return (
    <main className="wide">
      <h1>The Auraxx blog</h1>
      <p className="subtitle">
        Plain, specific answers to the questions people actually ask about face shape, color, and AI style
        advice, including the honest limits of this kind of tool.
      </p>

      <div className="blog-list">
        {posts.map((post) => (
          <Link key={post.slug} href={`/blog/${post.slug}`} className="blog-list-item">
            <h2>{post.title}</h2>
            <p>{post.description}</p>
            <span className="muted">{post.date}</span>
          </Link>
        ))}
        {posts.length === 0 && <p className="muted">No posts yet.</p>}
      </div>
    </main>
  );
}
