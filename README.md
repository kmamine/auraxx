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

## Screenshots

| Upload | Report |
|---|---|
| ![Upload form with frontal/profile photo and optional styling-preference selectors](docs/screenshots/upload-with-preferences.png) | ![Full generated report: beard shape, color palette, attention & styling, presentation styling, glasses frames, skincare routine, and other findings, each with a traceable "Why?" panel](docs/screenshots/report-full.png) |

<details>
<summary>Under the hood: landmark + skin/hair/eye patch verification</summary>

![Facial landmarks and skin/hair/under-eye sampling patches overlaid on a real test photo](docs/screenshots/landmark-verification.jpg)

Every sampling point above was visually verified against real photos
before being trusted — this is from the actual verification pass for
the cheek/forehead/under-eye patches `services/pipeline/landmarks/extractor.py`
samples CIELAB color and texture from. Test photo is from the
AFLW2000-3D research dataset (see `data/test-photos/*/NOTICE.md` for
provenance), used for development/calibration only.
</details>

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

## Calibrated against real photos, not guessed

Every band/threshold in this pipeline was run against a batch of real
photos (AFLW2000-3D, dev/calibration use — see `NOTICE.md`) and checked
for a genuine spread before being trusted; several first-pass guesses
turned out to put ~80-100% of real photos in a single bucket and were
rebased on the observed distribution. A sample of the real output:

| Variable | Real distribution (n≈37-101 real photos) |
|---|---|
| Chin width (1.7) | narrow 28 · average 51 · wide 22 |
| Skin tone (2.1) | light 14 · light-medium 8 · medium 6 · medium-deep 6 · deep 3 |
| Acne severity (2.2) | none 10 · mild 9 · moderate 9 · notable 9 |
| Hyperpigmentation (2.3) | none 9 · mild 10 · moderate 8 · notable 10 |
| Redness (2.4) | minimal 19 · mild 10 · moderate 6 · notable 2 |
| Skin texture (2.5) | smooth 13 · some visible 9 · more visible 15 |
| Under-eye darkness (2.6) | minimal 10 · mild 10 · noticeable 17 |
| Hair color (2.8) | black 8 · blonde 8 · brown 7 · light brown 5 · red/auburn 4 · gray 3 |
| Eye color (2.9) | brown 13 · hazel 9 · gray 6 · green 5 · blue 4 |
| Hair density (3.1) | fine/thin 20 · medium 9 · thick/dense 8 |
| Seasonal palette (6.1) | Spring 19 · Autumn 11 · Summer 4 · Winter 3 |

This same discipline also caught real logic bugs, not just bad
thresholds — e.g. an expression-coaching note that told people whose
mouths already read as a smile to smile *more*, because a comparison
was backwards. Full writeups of every calibration pass and every bug
found this way are in [CLAUDE.md](CLAUDE.md).

## Explore the code

| What | Where |
|---|---|
| DAG orchestrator (validates the graph, runs nodes, builds traceability) | [`services/pipeline/engine/registry.py`](services/pipeline/engine/registry.py) |
| Landmark + skin/hair/eye patch extraction | [`services/pipeline/landmarks/extractor.py`](services/pipeline/landmarks/extractor.py) |
| A real geometry-only measurement module | [`services/pipeline/measurements/jaw_shape.py`](services/pipeline/measurements/jaw_shape.py) |
| A real pixel/color measurement module | [`services/pipeline/measurements/skin_tone.py`](services/pipeline/measurements/skin_tone.py) |
| A real recommendation module | [`services/pipeline/recommendations/beard.py`](services/pipeline/recommendations/beard.py) |
| An honest, documented stub (no fabricated output) | [`services/pipeline/measurements/ear_shape.py`](services/pipeline/measurements/ear_shape.py) |
| Upload → worker → report API flow | [`apps/api/app/routers/uploads.py`](apps/api/app/routers/uploads.py) |
| Background job pipeline | [`workers/worker.py`](workers/worker.py) |
| Report UI with traceable "Why?" panels | [`apps/web/app/upload/ReportView.tsx`](apps/web/app/upload/ReportView.tsx) |
| Full variable-by-variable spec | [`SPEC.md`](SPEC.md) |
| Full engineering log (architecture, calibration, every bug found) | [`CLAUDE.md`](CLAUDE.md) |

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
