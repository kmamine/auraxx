from contextlib import asynccontextmanager

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.pipeline import measurements, recommendations  # noqa: F401  registration side-effects
from services.pipeline.engine import registry

from .config import get_settings
from .routers import consent, health, uploads
from .storage import ensure_bucket_exists


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast at boot if the measurement/recommendation DAG is malformed
    # (missing dependency, cycle, or a Layer A node depending on another
    # Layer A node) — see services/pipeline/engine/registry.py.
    registry.validate()

    # Dev convenience — MinIO doesn't auto-create buckets; production
    # provisions this via infra tooling instead (see storage.py).
    ensure_bucket_exists()

    settings = get_settings()
    app.state.arq_redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    try:
        yield
    finally:
        await app.state.arq_redis.close()


app = FastAPI(title="Facial Analysis Platform API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    # apps/web talks to this API directly from the browser (never
    # server-side) — see CLAUDE.md's Architecture section. Discovered via
    # real-browser testing: Node-based HTTP tests never caught this since
    # CORS is a browser-only enforcement.
    allow_origins=get_settings().cors_allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(uploads.router)
app.include_router(consent.router)
