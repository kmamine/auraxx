from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="infra/.env", extra="ignore")

    database_url: str = "postgresql+psycopg://facial_analysis:dev_password_change_me@localhost:5432/facial_analysis"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str = "http://localhost:9000"
    # Presigned upload URLs are followed by the browser directly (never by
    # the API/worker containers themselves), so they need a hostname the
    # browser can actually resolve. In the dockerized stack s3_endpoint_url
    # is the docker-internal hostname ("minio") that only resolves inside
    # the compose network — a browser on the host gets net::ERR_NAME_NOT_RESOLVED
    # trying to PUT to it (confirmed via real-browser testing). Falls back
    # to s3_endpoint_url when unset, so every non-browser caller (scripts
    # run with the documented localhost env var overrides, prod behind a
    # single real S3 hostname) is unaffected.
    s3_public_endpoint_url: str | None = None
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket: str = "facial-analysis-photos"
    s3_region: str = "us-east-1"

    app_secret_key: str = "dev_secret_change_me"

    # apps/web dev server ports — Next.js falls back to 3001+ if 3000 is
    # taken (see CLAUDE.md). Comma-separated; override in production via
    # infra/.env rather than editing this default.
    cors_allowed_origins: str = "http://localhost:3000,http://localhost:3001"

    # Self-hosted Supabase Auth (GoTrue) — see infra/supabase/. Must match
    # that stack's JWT_SECRET exactly; apps/api verifies tokens directly
    # (stateless HS256) rather than calling back into Supabase per request.
    #
    # Deliberately NO default here (unlike database_url/s3_* above): this
    # value is the entire trust boundary for authentication — anyone who
    # knows it can forge a JWT claiming to be any user, any age, bypassing
    # every auth and age-gate check in the app. A hardcoded fallback would
    # be a real, publicly-committed secret (this file is on GitHub); if
    # SUPABASE_JWT_SECRET is ever unset in a real deployment, failing to
    # boot is correct, not a silent insecure start. Settings() raises a
    # pydantic ValidationError if this isn't provided via env var or
    # infra/.env (see generate-keys.sh in CLAUDE.md's Commands section for
    # how the real value is produced).
    supabase_jwt_secret: str
    # Reachable from inside a container on Docker Desktop; see CLAUDE.md
    # for the Linux caveat (needs extra_hosts: host-gateway).
    supabase_url: str = "http://host.docker.internal:8010"

    # CLAUDE.md principle 5: 18+ age gate is non-negotiable regardless of
    # feature scope — kept configurable only for testability, never lowered
    # in a real environment.
    min_age_years: int = 18


@lru_cache
def get_settings() -> Settings:
    return Settings()
