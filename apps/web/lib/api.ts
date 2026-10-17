// Client for apps/api (FastAPI) — the upload -> report flow described in
// CLAUDE.md's Architecture section.

import { getToken } from "./auth";
import { API_URL } from "./config";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

function authHeaders(): HeadersInit {
  const token = getToken();
  if (!token) throw new Error("Not authenticated.");
  return { Authorization: `Bearer ${token}` };
}

async function errorDetail(response: Response): Promise<string> {
  const body = await response.json().catch(() => ({}) as { detail?: string });
  return body.detail ?? `Request failed (${response.status}).`;
}

export interface PhotoUploadTarget {
  photo_upload_id: string;
  capture_context: string;
  upload_url: string;
  upload_fields: Record<string, string>;
  object_storage_key: string;
}

export interface AnalysisSessionCreateResponse {
  analysis_session_id: string;
  uploads: PhotoUploadTarget[];
}

export async function createAnalysisSession(
  captureContexts: string[] = ["frontal"],
  clientPreferences: Record<string, string> = {}
): Promise<AnalysisSessionCreateResponse> {
  const response = await fetch(`${API_URL}/analysis-sessions`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ capture_contexts: captureContexts, client_preferences: clientPreferences }),
  });
  if (!response.ok) throw new ApiError(response.status, await errorDetail(response));
  return response.json();
}

export async function uploadPhoto(target: PhotoUploadTarget, file: File): Promise<void> {
  // Goes straight to object storage, never through apps/api — see the
  // architecture plan section 1 (raw photo bytes never transit the API).
  // Presigned POST (not PUT): S3/MinIO enforces the Content-Length-Range
  // condition baked into upload_fields server-side, so an oversized file
  // is rejected before it's ever stored. The "file" field must be last.
  const form = new FormData();
  for (const [key, value] of Object.entries(target.upload_fields)) form.append(key, value);
  form.append("file", file);
  const response = await fetch(target.upload_url, { method: "POST", body: form });
  if (!response.ok) throw new Error(`Photo upload failed (${response.status}).`);
}

export async function completeUpload(sessionId: string, photoId: string): Promise<void> {
  const response = await fetch(`${API_URL}/analysis-sessions/${sessionId}/photos/${photoId}/complete`, {
    method: "POST",
    headers: authHeaders(),
  });
  if (!response.ok) throw new ApiError(response.status, await errorDetail(response));
}

export interface MeasurementPublic {
  variable_id: string;
  display_value: unknown;
}

export interface RecommendationPublic {
  recommendation_id: string;
  output: {
    rationale?: string;
    notes?: string[];
    [key: string]: unknown;
  };
  input_measurement_ids: string[];
}

export interface ReportPublic {
  analysis_session_id: string;
  measurements: MeasurementPublic[];
  recommendations: RecommendationPublic[];
  generated_at: string;
}

/** Returns null while the report isn't ready yet (still processing). */
export async function getReport(sessionId: string): Promise<ReportPublic | null> {
  const response = await fetch(`${API_URL}/analysis-sessions/${sessionId}/report`, {
    headers: authHeaders(),
  });
  if (response.status === 404) return null;
  if (!response.ok) throw new ApiError(response.status, await errorDetail(response));
  return response.json();
}

export async function recordConsent(consentVersion: string): Promise<void> {
  const response = await fetch(`${API_URL}/consent`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ consent_version: consentVersion }),
  });
  if (!response.ok) throw new ApiError(response.status, await errorDetail(response));
}
