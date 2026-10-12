# Auraxx

An AI-assisted styling, grooming, and skincare recommendation platform.
Clients upload a photo; the system extracts facial measurements and
skin-condition indicators via classical computer vision, then turns
them into concrete, actionable recommendations — haircut, beard shape,
glasses frames, color palette, skincare routine, and grooming
adjustments.

Built as a full production-style application (real auth, real object
storage, real background workers, a real Postgres-backed data model) —
a portfolio project showcasing how to build a complete AI product
end-to-end, not a notebook demo. See [CLAUDE.md](CLAUDE.md) for the
full engineering log and [SPEC.md](SPEC.md) for the variable-by-variable
specification every measurement and recommendation implements.

## What it does

Every measurement pairs with a recommendation — nothing is scored or
classified just to describe bone structure with no action attached:

- **Face geometry** — face shape, forehead ratio, jaw shape, cheekbone
  prominence, facial symmetry (internal use only, never displayed as a
  raw percentage), chin projection & width, nose profile.
- **Skin analysis** — tone/undertone, acne, hyperpigmentation, redness,
  texture/pore visibility, under-eye condition — described in plain,
  non-diagnostic consumer language with a standing dermatologist-referral
  note, never a diagnosis.
- **Hair & color** — hair color, eye color, hair density, a seasonal
  color palette for clothing/makeup.
- **Styling guidance** — beard shape recommendation, glasses frame
  shapes, a skincare routine, expression/first-impression coaching,
  client-preference-driven attention-level and gendered-presentation
  styling (the client always chooses the direction; the system never
  asserts one).

What's honestly *not* built: ear shape and an age-estimation bracket
both need a trained model this project doesn't have, so they're
explicit, documented stubs rather than fabricated guesses. Every
calibration threshold is derived from real photo output and documented
with its sample size and confidence — see each module's own docstring
in `services/pipeline/` before trusting a number in production.

## Stack

- **Backend**: FastAPI + SQLAlchemy + Alembic (Postgres), arq workers
  (Redis-backed background jobs), MinIO (S3-compatible object storage)
- **Computer vision**: MediaPipe Face Landmarker + OpenCV, pure
  rule-based/classical CV (no trained models) — see `services/pipeline/`
- **Frontend**: Next.js (App Router)
- **Auth**: self-hosted Supabase (GoTrue), with a Postgres-level 18+ age
  gate enforced at account creation
- **Infra**: Docker Compose for local dev

## Architecture

A two-layer measurement/recommendation DAG mirrors `SPEC.md`'s own
structure:

- **Layer A — measurements** (`services/pipeline/measurements/`): derive
  only from the shared landmark/skin-patch data extracted from a photo.
  Never depend on another measurement.
- **Layer B — recommendations** (`services/pipeline/recommendations/`):
  consume a declared subset of Layer A outputs (plus, for a few
  variables, a client-stated preference) and produce the actionable
  output a client sees.
- **`services/pipeline/engine/registry.py`** is the DAG orchestrator
  both layers register into — it validates the graph (no missing
  dependencies, no cycles) and runs nodes in topological order,
  populating traceability (`input_measurement_ids`) automatically so
  every recommendation is traceable back to the measurement it's
  grounded in.

Full details, including every calibration decision and the real bugs
found along the way, are logged in [CLAUDE.md](CLAUDE.md).

## Running locally

```bash
# Backend
pip install -e ".[dev]"
cp infra/.env.example infra/.env   # then fill in secrets
cd infra && docker compose up      # Postgres, Redis, MinIO, API, worker

# Database
cd apps/api && alembic upgrade head

# Frontend
cd apps/web
cp .env.example .env.local         # fill in Supabase anon key
npm install && npm run dev
```

`pytest` runs the full measurement/recommendation test suite without
needing MediaPipe/OpenCV installed (the CV pipeline modules are unit
tested against synthetic landmark fixtures). See `CLAUDE.md`'s Commands
section for the real-photo smoke-test scripts, Supabase stack setup,
and every local-dev gotcha already found and documented.

## Status

Every section of `SPEC.md` (§1 face geometry through §6 color &
wardrobe) that doesn't require a trained model is implemented for real
and verified against live infrastructure — not stubbed, not mocked.
This is a working, tested, demonstrable application built on
honestly-scoped classical computer vision. It has not been validated
for production accuracy or commercial use — see each module's
calibration notes before relying on its output for anything beyond a
portfolio demo.
