"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";

import { completeUpload, createAnalysisSession, getReport, uploadPhoto, type ReportPublic } from "../../lib/api";
import { clearToken, getToken } from "../../lib/auth";
import ReportView from "./ReportView";

type Phase = "checking-auth" | "select" | "uploading" | "processing" | "done" | "error";

const POLL_INTERVAL_MS = 2000;
const MAX_POLL_ATTEMPTS = 30;

export default function UploadPage() {
  const router = useRouter();
  const [phase, setPhase] = useState<Phase>("checking-auth");
  const [file, setFile] = useState<File | null>(null);
  const [profileFile, setProfileFile] = useState<File | null>(null);
  const [attentionGoal, setAttentionGoal] = useState("");
  const [presentationGoal, setPresentationGoal] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<ReportPublic | null>(null);
  const pollAttempts = useRef(0);

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    setPhase("select");
  }, [router]);

  async function pollForReport(sessionId: string) {
    pollAttempts.current = 0;
    const poll = async (): Promise<void> => {
      pollAttempts.current += 1;
      const result = await getReport(sessionId);
      if (result) {
        setReport(result);
        setPhase("done");
        return;
      }
      if (pollAttempts.current >= MAX_POLL_ATTEMPTS) {
        setError("Analysis is taking longer than expected. Please try again shortly.");
        setPhase("error");
        return;
      }
      setTimeout(poll, POLL_INTERVAL_MS);
    };
    await poll();
  }

  async function handleAnalyze() {
    if (!file) return;
    setError(null);
    setPhase("uploading");
    try {
      const captureContexts = profileFile ? ["frontal", "profile"] : ["frontal"];
      const clientPreferences: Record<string, string> = {};
      if (attentionGoal) clientPreferences.attention_goal = attentionGoal;
      if (presentationGoal) clientPreferences.presentation_goal = presentationGoal;
      const session = await createAnalysisSession(captureContexts, clientPreferences);
      const uploadsByContext = new Map(session.uploads.map((u) => [u.capture_context, u]));
      const filesByContext: [string, File][] = [["frontal", file]];
      if (profileFile) filesByContext.push(["profile", profileFile]);

      for (const [context, contextFile] of filesByContext) {
        const upload = uploadsByContext.get(context);
        if (!upload) throw new Error(`Server didn't return an upload target for "${context}".`);
        await uploadPhoto(upload.upload_url, contextFile);
        await completeUpload(session.analysis_session_id, upload.photo_upload_id);
      }

      setPhase("processing");
      await pollForReport(session.analysis_session_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setPhase("error");
    }
  }

  function reset() {
    setFile(null);
    setProfileFile(null);
    setAttentionGoal("");
    setPresentationGoal("");
    setReport(null);
    setError(null);
    setPhase("select");
  }

  if (phase === "checking-auth") {
    return (
      <main>
        <p className="muted">Loading…</p>
      </main>
    );
  }

  if (phase === "done" && report) {
    return (
      <main>
        <ReportView report={report} />
        <button className="secondary" onClick={reset} style={{ marginTop: "1.5rem" }}>
          Analyze another photo
        </button>
      </main>
    );
  }

  return (
    <main>
      <h1>Upload a photo</h1>
      <p className="subtitle">
        A clear, well-lit, forward-facing photo works best — no sunglasses, hats, or heavy shadows.
      </p>
      <div className="card">
        {(phase === "select" || phase === "error") && (
          <>
            <div className="step-indicator">Frontal photo (required)</div>
            <input
              type="file"
              accept="image/jpeg,image/png"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
            <div className="step-indicator" style={{ marginTop: "1.25rem" }}>
              Profile photo (optional — a strong 3/4 turn, not a true
              side-on shot; enables chin projection and nose profile)
            </div>
            <input
              type="file"
              accept="image/jpeg,image/png"
              onChange={(e) => setProfileFile(e.target.files?.[0] ?? null)}
            />
            <div className="step-indicator" style={{ marginTop: "1.25rem" }}>
              Styling goals (both optional)
            </div>
            <label style={{ display: "block", marginTop: "0.5rem" }}>
              Attention level —{" "}
              <select value={attentionGoal} onChange={(e) => setAttentionGoal(e.target.value)}>
                <option value="">No preference</option>
                <option value="stand_out">Stand out more</option>
                <option value="blend_in">Draw less attention</option>
                <option value="keep_as_is">Keep as-is</option>
              </select>
            </label>
            <label style={{ display: "block", marginTop: "0.5rem" }}>
              Presentation —{" "}
              <select value={presentationGoal} onChange={(e) => setPresentationGoal(e.target.value)}>
                <option value="">No preference</option>
                <option value="more_structured">Lean more structured</option>
                <option value="more_soft">Lean more soft</option>
                <option value="keep_as_is">Keep as-is</option>
              </select>
            </label>
            {error && <p className="error">{error}</p>}
            <button onClick={handleAnalyze} disabled={!file} style={{ marginTop: "1rem" }}>
              Analyze
            </button>
          </>
        )}
        {phase === "uploading" && <p className="muted">Uploading your photo…</p>}
        {phase === "processing" && (
          <p className="muted">
            Analyzing your photo — extracting measurements and building recommendations…
          </p>
        )}
      </div>
      <button
        className="secondary"
        onClick={() => {
          clearToken();
          router.push("/login");
        }}
        style={{ marginTop: "1.5rem" }}
      >
        Log out
      </button>
    </main>
  );
}
