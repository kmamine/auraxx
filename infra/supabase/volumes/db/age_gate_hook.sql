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

-- Mirrors date_of_birth into app_metadata (admin-only, not user-editable
-- via the standard /auth/v1/user endpoint) -- closes a real gap found by
-- this project's own CSO security audit: user_metadata is GoTrue's
-- user-self-editable field by design, so an authenticated user could
-- PATCH /auth/v1/user to set an arbitrary date_of_birth after the fact,
-- defeating the before-created hook above (which only runs once, at
-- signup) with zero re-validation anywhere downstream.
-- apps/api/app/deps.py reads date_of_birth from app_metadata, never
-- user_metadata, so from this point on only an admin/service-role write
-- (never a standard user token) can change the value the age gate trusts.
create or replace function public.mirror_date_of_birth_to_app_metadata()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.raw_user_meta_data ? 'date_of_birth' then
    new.raw_app_meta_data :=
      coalesce(new.raw_app_meta_data, '{}'::jsonb)
      || jsonb_build_object('date_of_birth', new.raw_user_meta_data ->> 'date_of_birth');
  end if;
  return new;
end;
$$;

drop trigger if exists mirror_date_of_birth_to_app_metadata on auth.users;
create trigger mirror_date_of_birth_to_app_metadata
  before insert on auth.users
  for each row
  execute function public.mirror_date_of_birth_to_app_metadata();
