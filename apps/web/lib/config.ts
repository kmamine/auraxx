// Backend API (apps/api) — FastAPI, not Supabase.
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// Self-hosted Supabase Auth, reached through Kong (infra/supabase/) — see
// CLAUDE.md for the port remap (8010, not the upstream default 8000).
export const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL ?? "http://localhost:8010";

// Kong's auth-v1 route requires a valid `apikey` header registered to a
// Kong consumer in the "anon" ACL group (see infra/supabase/volumes/api/kong.yml) —
// this is Supabase's ANON_KEY, generated per-install by
// infra/supabase/utils/generate-keys.sh. It's meant to be public/client-side
// (unlike the service-role key), but there's no safe default to fall back
// to since it's tied to each install's JWT_SECRET.
export const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? "";
