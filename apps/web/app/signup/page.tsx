"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { recordConsent } from "../../lib/api";
import { signUp, storeToken } from "../../lib/auth";

const CONSENT_VERSION = "signup-consent-v1";

function eighteenYearsAgo(): string {
  const d = new Date();
  d.setFullYear(d.getFullYear() - 18);
  return d.toISOString().slice(0, 10);
}

export default function SignupPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [dateOfBirth, setDateOfBirth] = useState("");
  const [consented, setConsented] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [needsConfirmation, setNeedsConfirmation] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (!consented) {
      setError("You must confirm you're 18+ and consent to photo analysis to continue.");
      return;
    }
    if (dateOfBirth > eighteenYearsAgo()) {
      // Client-side UX nicety only — the real gate is server-side: a
      // Postgres "before user created" hook (infra/supabase/volumes/db/age_gate_hook.sql)
      // refuses the signup outright, and apps/api re-checks on every
      // photo-touching route. See CLAUDE.md's Architecture section.
      setError("This service is restricted to users 18 and older.");
      return;
    }

    setSubmitting(true);
    try {
      const result = await signUp(email, password, dateOfBirth);
      if (result.needsEmailConfirmation || !result.accessToken) {
        setNeedsConfirmation(true);
        return;
      }
      storeToken(result.accessToken);
      await recordConsent(CONSENT_VERSION);
      router.push("/upload");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setSubmitting(false);
    }
  }

  if (needsConfirmation) {
    return (
      <main>
        <h1>Check your email</h1>
        <p className="subtitle">
          We sent a confirmation link to {email}. Confirm your address, then{" "}
          <Link href="/login">log in</Link>.
        </p>
      </main>
    );
  }

  return (
    <main>
      <h1>Create an account</h1>
      <p className="subtitle">
        Clients only — you must be 18 or older. See our note on photo handling below.
      </p>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
          />
        </label>
        <label>
          Password
          <input
            type="password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="new-password"
          />
        </label>
        <label>
          Date of birth
          <input
            type="date"
            required
            max={eighteenYearsAgo()}
            value={dateOfBirth}
            onChange={(e) => setDateOfBirth(e.target.value)}
          />
        </label>
        <label className="checkbox-row">
          <input
            type="checkbox"
            checked={consented}
            onChange={(e) => setConsented(e.target.checked)}
          />
          <span>
            I confirm I am 18 years or older and consent to my photo being analyzed to
            generate style, grooming, and skincare recommendations.
          </span>
        </label>
        {error && <p className="error">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Creating account…" : "Sign up"}
        </button>
      </form>
      <p className="muted" style={{ marginTop: "1rem" }}>
        Already have an account? <Link href="/login">Log in</Link>
      </p>
    </main>
  );
}
