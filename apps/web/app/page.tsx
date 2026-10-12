import Link from "next/link";

export default function HomePage() {
  return (
    <main>
      <h1>Facial Analysis Platform</h1>
      <p className="subtitle">
        Upload a photo to get concrete, actionable styling, grooming, and skincare
        recommendations — every recommendation is traceable back to the measurement
        behind it.
      </p>
      <p>Age verification (18+) and consent are required before any photo is analyzed.</p>
      <div className="card">
        <p className="muted" style={{ marginTop: 0 }}>
          New here? <Link href="/signup">Create an account</Link>. Already signed up?{" "}
          <Link href="/login">Log in</Link> and head to <Link href="/upload">Upload</Link>.
        </p>
      </div>
    </main>
  );
}
