<div align="center">

# ✦ Auraxx

**AI-assisted styling, grooming & skincare recommendations — from a single photo.**

Real facial measurements. Real skin analysis. Real recommendations.
Every number on screen is traceable back to the measurement that produced it.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

[![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=flat-square&logo=google&logoColor=white)](https://developers.google.com/mediapipe)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?style=flat-square&logo=supabase&logoColor=white)](https://supabase.com/)
[![MinIO](https://img.shields.io/badge/MinIO-C72E49?style=flat-square&logo=minio&logoColor=white)](https://min.io/)
[![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](https://pytest.org/)

<br>

<img src="docs/screenshots/report-full.png" alt="Auraxx generated report — beard shape, color palette, attention & styling, presentation styling, glasses frames, and skincare routine recommendations, each traceable to the measurement behind it" width="640">

</div>

<br>

## Table of contents

- [What it does](#what-it-does)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Calibrated against real photos, not guessed](#calibrated-against-real-photos-not-guessed)
- [Explore the code](#explore-the-code)
- [Running locally](#running-locally)
- [Status](#status)

<br>

## What it does

Clients upload a photo; the system extracts facial measurements and
skin-condition indicators via classical computer vision, then turns
them into concrete, actionable recommendations. **Every measurement
pairs with a recommendation** — nothing is scored or classified just to
describe bone structure with no action attached.

| | |
|---|---|
| 🧑 **Face geometry** | Face shape, forehead ratio, jaw shape, cheekbone prominence, facial symmetry *(internal use only — never shown as a raw percentage)*, chin projection & width, nose profile |
| 🧴 **Skin analysis** | Tone/undertone, acne, hyperpigmentation, redness, texture/pore visibility, under-eye condition — plain, non-diagnostic consumer language with a standing dermatologist-referral note, never a diagnosis |
| 💇 **Hair & color** | Hair color, eye color, hair density, a seasonal color palette for clothing/makeup |
| 💡 **Styling guidance** | Beard shape, glasses frame shapes, skincare routine, expression/first-impression coaching, and client-preference-driven attention-level & presentation styling — the client always chooses the direction, the system never asserts one |

What's honestly *not* built: ear shape and an age-estimation bracket
both need a trained model this project doesn't have, so they're
explicit, documented stubs rather than fabricated guesses. Every
calibration threshold is derived from real photo output and documented
with its sample size and confidence — see each module's own docstring
in `services/pipeline/` before trusting a number in production.

<br>

## Screenshots

<table>
<tr>
<td align="center" width="50%"><b>Upload</b><br><sub>Frontal + optional profile photo, plus optional styling-preference selectors</sub></td>
<td align="center" width="50%"><b>Report</b><br><sub>Every recommendation ships with an expandable "Why?" panel</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/upload-with-preferences.png" alt="Upload form"></td>
<td><img src="docs/screenshots/report-full.png" alt="Generated report"></td>
</tr>
</table>

<details>
<summary><b>Under the hood:</b> landmark + skin/hair/eye patch verification</summary>
<br>

<img src="docs/screenshots/landmark-verification.jpg" alt="Facial landmarks and skin/hair/under-eye sampling patches overlaid on a real test photo" width="500">

Every sampling point above was visually verified against real photos
before being trusted — this is from the actual verification pass for
the cheek/forehead/under-eye patches `services/pipeline/landmarks/extractor.py`
samples CIELAB color and texture from. Test photo is from the
AFLW2000-3D research dataset (see `data/test-photos/*/NOTICE.md` for
provenance), used for development/calibration only.
</details>

<br>

## Tech stack

<table>
<tr><td valign="top" width="50%">

**Backend**

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-D71F00?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)
![arq](https://img.shields.io/badge/arq-background_jobs-000000?style=flat-square)

**Computer vision** *(no trained models — pure rule-based classical CV)*

![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=flat-square&logo=google&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)

</td><td valign="top" width="50%">

**Frontend**

![Next.js](https://img.shields.io/badge/Next.js-000000?style=flat-square&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)

**Data & infra**

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)
![MinIO](https://img.shields.io/badge/MinIO-C72E49?style=flat-square&logo=minio&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker_Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase_Auth-3FCF8E?style=flat-square&logo=supabase&logoColor=white)

**Testing**

![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white)

</td></tr>
</table>

<br>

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

```
 photo upload                                         generated report
 ───────────── ▶ validate ▶ extract landmarks ▶  DAG engine  ▶ ──────────────
  (presigned      + pose       + skin/hair/eye    ┌─────────┐   measurements +
   MinIO PUT)      guard       patch sampling      │ Layer A │   recommendations,
                                                    │  then   │   each traceable
                                                    │ Layer B │   to its inputs
                                                    └─────────┘
```

Full details, including every calibration decision and the real bugs
found along the way, are logged in [CLAUDE.md](CLAUDE.md).

<br>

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

<br>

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

<br>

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

<br>

## Status

Every section of `SPEC.md` (§1 face geometry through §6 color &
wardrobe) that doesn't require a trained model is implemented for real
and verified against live infrastructure — not stubbed, not mocked.
This is a working, tested, demonstrable application built on
honestly-scoped classical computer vision. It has not been validated
for production accuracy or commercial use — see each module's
calibration notes before relying on its output for anything beyond a
portfolio demo.

<br>

<div align="center">
<sub>Built as a portfolio project — not a commercial product. See <a href="CLAUDE.md">CLAUDE.md</a> for the full engineering log.</sub>
</div>
