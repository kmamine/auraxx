-- CLAUDE.md principle 5: 18+ age gate is non-negotiable regardless of
-- feature scope. This is the earliest possible enforcement point — GoTrue
-- (self-hosted Supabase Auth) calls this function synchronously as its
-- "before user created" hook and refuses the signup outright if it
-- returns an `error` object. apps/api independently re-checks age on
-- every photo-touching route as defense in depth (see apps/api/app/deps.py)
-- in case a token is replayed after policy changes, but this is the
-- primary gate: no account should ever be created for an under-18 user.
--
-- Mounted as an init-script (not a migration) so it runs in the same
-- phase as roles.sql, after it (see docker-compose.yml's `db` volumes —
-- filename is sorted to run after 99-roles.sql so supabase_auth_admin
-- already exists). Docs: https://supabase.com/docs/guides/auth/auth-hooks/before-user-created-hook
--
-- Expects the client to pass date_of_birth (ISO "YYYY-MM-DD") in the
-- signup request's "data" field, e.g. POST /auth/v1/signup
--   { "email": "...", "password": "...", "data": { "date_of_birth": "2001-05-14" } }

create or replace function public.hook_enforce_age_gate(event jsonb)
returns jsonb
language plpgsql
as $$
declare
  dob date;
  age_years int;
  min_age_years constant int := 18;
begin
  begin
    dob := (event -> 'user' -> 'user_metadata' ->> 'date_of_birth')::date;
  exception when others then
    return jsonb_build_object(
      'error', jsonb_build_object(
        'message', 'date_of_birth must be an ISO date (YYYY-MM-DD) in the signup "data" field.',
        'http_code', 400
      )
    );
  end;

  if dob is null then
    return jsonb_build_object(
      'error', jsonb_build_object(
        'message', 'date_of_birth is required at signup.',
        'http_code', 400
      )
    );
  end if;

  age_years := extract(year from age(current_date, dob))::int;

  if age_years < min_age_years then
    return jsonb_build_object(
      'error', jsonb_build_object(
        'message', 'This service is restricted to users 18 and older.',
        'http_code', 403
      )
    );
  end if;

  return '{}'::jsonb;
end;
$$;

grant execute
  on function public.hook_enforce_age_gate
  to supabase_auth_admin;

revoke execute
  on function public.hook_enforce_age_gate
  from authenticated, anon, public;
