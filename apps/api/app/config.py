from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="infra/.env", extra="ignore")

    database_url: str = "postgresql+psycopg://facial_analysis:dev_password_change_me@localhost:5432/facial_analysis"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str = "http://localhost:9000"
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
    supabase_jwt_secret: str = "dev_secret_change_me_min_32_chars_long"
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
