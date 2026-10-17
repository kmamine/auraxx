# CLAUDE.md — Project Guidance

## Project

An AI-assisted styling, grooming, and skincare recommendation platform. Users
(clients of a beautician/stylist business) upload photos; the system extracts
facial measurements and skin-condition indicators, then produces concrete,
actionable recommendations: haircut, beard shape, glasses frames, color
palette (clothing/makeup), skincare routine, and grooming adjustments.

Every measurement in this system exists because it maps to
a concrete recommendation a client can act on. 

Goal is to make an automated version of: !(https://www.qoves.com/)[https://www.qoves.com/]

**This is a portfolio/skills-demonstration project, not a commercial
product being sold.** That relaxes dataset-licensing strictness for
dev/testing (a real research dataset with real people is acceptable if
clearly documented — see the AFLW2000-3D note in the Architecture
section) but does **not** relax engineering rigor: still verify against
real infra/real photos, no fabricated or weak-signal shortcuts, real
calibration from real output. Revisit licensing before any commercial use.

## Core Product Principles

1. **Every measurement pairs with a recommendation.** No bare scores
   presented as a standalone verdict. A jaw-shape classification always ships
   with "here's the beard shape that works with this," never just a label
   or number sitting on its own.
2. **Correlational, not diagnostic, language.** Recommendations are framed as
   "this tends to work well with X" or "commonly recommended for Y," not
   "you have a flaw" or "this is wrong with your face." The underlying
   research (symmetry/proportion literature) is about population-level
   correlations with style fit, not individual medical or aesthetic verdicts.
3. **categories without an actionable output.** Every measurement in
   this system — including ear shape, chin projection, and nose profile —
   is here because it maps to a concrete recommendation (earring style,
   beard fullness, contouring). Nothing is measured just to describe bone
   structure with no action attached; see `SPEC.md` for the mapping per
   variable.
4. **Transparency over "trust me."** Every recommendation should be
   traceable to the measurement that produced it. Users can see the
   underlying number/classification if they want it — it's just never
   presented detached from what to do about it.
5. **Age gate: 18+.** No accounts, analysis, or reports for anyone under 18.
   This is non-negotiable regardless of feature scope.
7. **Skin/health-adjacent findings stay descriptive** Acne,
   redness, hyperpigmentation, etc. are described in plain consumer terms
   ("visible redness in the cheek area") with product/routine suggestions —
   never phrased as a medical diagnosis. Include a standing note recommending
   dermatologist consultation for anything persistent or severe.


## How Claude Code should work on this repo

- See `SPEC.md` for the full variable-by-variable computational definitions.
- See the architecture plan at
  `C:\Users\kerko\.claude\plans\the-repo-and-complete-modular-feigenbaum.md`
  for the full system design, phased build roadmap, and rationale behind
  the structure below.

## Commands

Python (backend API, pipeline, workers) — from the repo root, after
`pip install -e ".[dev]"`:
- `uvicorn apps.api.app.main:app --reload` — run the API locally.
- `arq workers.worker.WorkerSettings` — run the background worker locally.
- `pytest` — run the Python test suite (currently `services/pipeline/tests/`).
- `ruff check .` — lint.
- `python scripts/smoke_test_pipeline.py [n]` — run the real pipeline
  (MediaPipe extraction + full DAG, not synthetic fixtures) against
  photos in `data/test-photos/`; needs `mediapipe`/`opencv-python-headless`
  installed (heavy, not in the default dev install). See that folder's
  `NOTICE.md` for the bundled sample photo set's provenance/license.
- `cd apps/api && alembic upgrade head` — apply DB migrations (domain
  tables only — Supabase's `auth.users` has its own migrations, see
  `infra/supabase/`). `alembic revision --autogenerate -m "..."` after
  changing `apps/api/app/models.py`, then read the generated file before
  applying — autogenerate doesn't catch everything.
- `python scripts/smoke_test_api_flow.py [path/to/photo.jpg]` — exercises
  the real upload → worker → report HTTP flow end-to-end (needs
  Postgres/Redis/MinIO up, migrations applied, and a real
  `arq workers.worker.WorkerSettings` process running — see the script's
  docstring, including the host-vs-docker-hostname env var override
  needed when running any of this from the host rather than inside the
  Docker network).
- `python scripts/run_retention_purge.py` — runs the photo retention/purge
  job (`workers/retention.py`) once, synchronously, without waiting for
  its daily arq cron schedule or needing a running worker process. Same
  host-vs-docker-hostname env var override applies.

Frontend (`apps/web`) — after `npm install`:
- `npm run dev` — run the Next.js dev server.
- `npm run build` — production build.
- `npm run lint` — lint.

Local infra — from `infra/` (after copying `.env.example` to `.env`):
- `docker compose up` — Postgres, Redis, MinIO, API, and worker together.

Auth (self-hosted Supabase, vendored in `infra/supabase/` — a separate
docker-compose project, not merged into the one above). **Fully stood up
and verified live** — see the Architecture section below for what that
covered:
- First time only: `cd infra/supabase`, copy `.env.example` to `.env`, run
  `sh utils/generate-keys.sh --update-env` (add-new-auth-keys.sh is
  optional — only needed for the newer asymmetric/opaque key system; the
  legacy HS256 `ANON_KEY`/`JWT_SECRET` pair it generates is sufficient for
  the `apikey`-header flow this repo actually uses). Then copy the
  generated `JWT_SECRET` into `infra/.env`'s `SUPABASE_JWT_SECRET` — they
  must be identical, and generating keys does not do this for you. For
  local testing without real SMTP, also flip `ENABLE_EMAIL_AUTOCONFIRM=true`
  in `infra/supabase/.env` (stays `false` — real confirmation email — in
  any environment with real SMTP configured).
- `docker compose -f infra/supabase/docker-compose.yml up -d` — Kong,
  GoTrue (Auth), PostgREST, Realtime, Storage, Studio, and Supabase's own
  Postgres. **On a cold start, the `db` container's first-boot migration
  set is large enough (400+ statements — Supabase's own built-in
  migrations, not just ours) that it can still be initializing when
  `docker compose` first checks dependent services' `service_healthy`
  condition; those dependents (`auth`, `rest`, `realtime`, `storage`,
  `meta`, `pooler`) then fail with "dependency failed to start" even
  though nothing is actually wrong.** Just re-run `docker compose up -d`
  once `db` itself shows healthy (`docker compose ps`) — the dependents
  start cleanly the second time. Confirmed live, not theoretical.
- Studio dashboard: `http://localhost:8010` (port remapped from the
  upstream default 8000, which collides with `apps/api` — see
  `infra/supabase/.env.example`).

Frontend env setup — copy `apps/web/.env.example` to `apps/web/.env.local`
and fill in `NEXT_PUBLIC_SUPABASE_ANON_KEY` from `infra/supabase/.env`'s
`ANON_KEY` (generated by `generate-keys.sh` above) — every Supabase Auth
call needs it (Kong's `key-auth` plugin rejects requests without it, see
the Architecture section below). Without the full Supabase stack running,
signup/login won't work, but `/upload`'s report flow against `apps/api`
doesn't need Supabase running at all beyond a validly-signed JWT.

## Architecture

Monorepo. Two-layer measurement/recommendation DAG mirrors `SPEC.md`'s own
structure — the split matters, don't blur it when adding a variable:

- **Layer A — measurement nodes** (`services/pipeline/measurements/`, one
  module per SPEC §1-3 variable). Derive only from the shared `LandmarkSet`
  built in `services/pipeline/landmarks/`. Never depend on another
  measurement node. Each declares a `visibility` (`public` /
  `internal_only`) — this is how "never display raw symmetry %, no numeric
  age/masc-fem score" (principle 4, and SPEC.md's "do NOT display" table)
  is enforced structurally rather than left to frontend convention: see
  `apps/api/app/schemas.py` for the internal-vs-public type split, and
  `apps/api/app/models.py`'s `Measurement.raw_value`/`display_value` split.
- **Layer B — recommendation nodes** (`services/pipeline/recommendations/`,
  one module per SPEC §4-6 rule). Consume a declared subset of Layer A
  outputs only (never raw photos/landmarks) plus, for a few variables
  (SPEC 6.1a/6.2), an optional client-provided preference.
- **`services/pipeline/engine/registry.py`** is the DAG orchestrator both
  layers register into (`@registry.register(id=..., kind=..., requires=...)`).
  It validates the graph (no missing deps, no cycles, no Layer A → Layer A
  dependency) and runs nodes in topological order, populating each
  Recommendation's `input_measurement_ids` automatically from `requires` —
  this is what makes traceability (principle 4) automatic instead of
  something every module author has to wire up by hand. Adding a new SPEC
  variable = adding one module with a `requires` declaration; the
  orchestrator doesn't change. `apps/api/app/main.py` validates the graph
  at API startup so a malformed DAG fails fast at boot, not at request time.
- **`apps/api/`** is a thin FastAPI layer over the pipeline package —
  routers, auth/age-gate dependencies (`app/deps.py`), and the
  internal/public schema split. It does not contain measurement or
  recommendation logic itself.
- **The upload → report flow is implemented for real**, not stubbed, and
  verified against live Postgres/Redis/MinIO + a real arq worker (see
  `scripts/smoke_test_api_flow.py`):
  `POST /analysis-sessions` (creates the session + PhotoUpload rows,
  returns a presigned MinIO POST per requested capture context — a
  presigned POST, not a plain PUT, so MinIO enforces a server-side
  Content-Length-Range cap before bytes are stored; see the CSO-fix note
  below) → client uploads bytes directly to that URL (never through the
  API) →
  `POST /analysis-sessions/{id}/photos/{id}/complete` enqueues
  `validate_photo_task` → each worker task enqueues the next
  (`validate_photo_task` → `extract_landmarks_task` →
  `run_measurement_recommendation_dag_task`) via `ctx["redis"]`, so a
  failure in one stage doesn't require redoing the others → the last task
  persists Measurement/Recommendation rows and assembles a `Report`, whose
  `rendered_content` is a `ReportPublic.model_dump()` (only
  `visibility=public` measurements included — the belt-and-suspenders
  filter from the architecture plan section 7, enforced in
  `workers/worker.py`, not just at the schema layer) → client polls
  `GET /analysis-sessions/{id}/report` (404 until ready). The
  "upload complete" step is a client-called endpoint, not an S3 event
  webhook — simpler for local MinIO dev, revisit if a client that never
  calls back becomes a real problem. Worker tasks offload blocking CV/DB
  calls via `asyncio.to_thread` rather than a proper async DB
  driver/process pool — fine for Phase 1 throughput, revisit if it
  becomes a bottleneck.
- **Alembic migrations live in `apps/api/alembic/`**, targeting only our
  domain tables (`apps/api/app/models.py` → `Base.metadata`) — Supabase's
  `auth.users` etc. have their own migrations inside `infra/supabase/`,
  entirely separate. `apps/api/alembic/env.py` pulls `sqlalchemy.url` from
  `Settings` (so it stays in sync with `infra/.env`) rather than a
  hardcoded value in `alembic.ini`.
- **Host-vs-container hostnames**: `infra/.env`'s `DATABASE_URL`/
  `REDIS_URL`/`S3_ENDPOINT_URL` use Docker service names (`postgres`,
  `redis`, `minio`) that only resolve *inside* the `infra/docker-compose.yml`
  network. Running `alembic`, `pytest`-adjacent scripts, the API, or a
  worker directly on the host (not in a container) needs those three
  overridden to `localhost` — real environment variables take precedence
  over `infra/.env` in `apps/api/app/config.py`'s `Settings`, so exporting
  them before the command is enough; see `scripts/smoke_test_api_flow.py`'s
  docstring for the exact values.
- **Auth is fully self-hosted Supabase** (`infra/supabase/`, vendored
  ~as-is from the official `supabase/supabase` `docker/` bundle — don't
  hand-edit the vendored files beyond what's already changed; re-vendor
  instead of drifting). It runs as its own docker-compose project with
  its own Postgres (identity/credentials only — never our domain data).
  `apps/api` never talks to it over the network on the request path: it
  verifies GoTrue-issued JWTs directly with a shared secret
  (`apps/api/app/deps.py`, `SUPABASE_JWT_SECRET`), reading `date_of_birth`
  out of the token's `app_metadata` claim (admin/service-role write
  only — see the CSO-fix note below; **not** `user_metadata`, which is
  GoTrue's standard user-self-editable field). The 18+ gate
  (principle 5) has two independent enforcement layers: a Postgres
  "before user created" hook (`infra/supabase/volumes/db/age_gate_hook.sql`)
  refuses account creation outright — the earliest possible point — and
  `require_adult_verified_user` re-checks on every photo-touching route as
  defense in depth. **CSO-audit fix (this session):** a security review
  found that reading `date_of_birth` from `user_metadata` let any
  authenticated user self-edit it after signup via GoTrue's own
  `PATCH /auth/v1/user`, defeating the age gate with zero re-validation —
  a real contradiction of the "two independent enforcement layers"
  claim. Fixed with a Postgres `before insert on auth.users` trigger
  (`mirror_date_of_birth_to_app_metadata`, same file as the signup hook)
  that mirrors `date_of_birth` into `app_metadata` at creation time;
  `deps.py` now reads only `app_metadata`, which standard user tokens
  cannot write. Covered by a regression test
  (`apps/api/tests/test_deps.py::test_get_current_user_ignores_user_metadata_date_of_birth`)
  proving a token carrying `date_of_birth` only in `user_metadata` is
  now ignored. **Not yet re-verified against the live Supabase stack**
  (the earlier "confirmed against real GoTrue output" claim below was
  true for the old `user_metadata`-based shape; this changes that shape
  and needs a fresh live signup + JWT inspection before trusting it to
  the same standard). `ConsentRecord` (audit trail) lives in *our* domain
  Postgres, not Supabase's, referencing the Supabase user id as a plain
  UUID column (no FK — it's a different physical database). Written by
  `POST /consent` (`apps/api/app/routers/consent.py`) — the frontend calls
  it right after a successful signup, so the consent checkbox in the UI
  actually persists something rather than being decorative.
- **`apps/web/` (Next.js, App Router) is a real, wired frontend**, not a
  placeholder: `/signup` and `/login` call self-hosted Supabase Auth
  directly through Kong (`apps/web/lib/auth.ts`) — never through
  `apps/api`, matching the backend's own auth split — while `/upload`
  drives the real ingestion flow (`apps/web/lib/api.ts`): create session →
  POST the photo straight to the presigned MinIO URL (presigned POST,
  size-capped — see the CSO-fix note above) → mark complete → poll
  `GET .../report`. `ReportView` (`apps/web/app/upload/ReportView.tsx`)
  renders each recommendation with an expandable "Why?" that resolves
  `input_measurement_ids` back to their `display_value`s — principle 4
  (traceability) as an actual UI feature, not just a data-model property;
  an id with no matching public measurement (e.g. `1.5_symmetry`) renders
  as "internal measurement (not displayed)" rather than silently
  disappearing.
  **Verified in a real browser** (Playwright + Chromium, driven headlessly
  — no browser extension/MCP bridge was available, so this repo's actual
  verification path is a throwaway Playwright script against the running
  dev stack, not committed since it's a one-off harness rather than a
  maintained test suite): full signup-error → login-error →
  seeded-auth-upload → poll → report → expand-"Why?" flow, screenshotted
  at each step. This is what caught the one real bug in this feature:
  **`apps/api` had no CORS middleware**, so every browser-originated
  request from `apps/web` was blocked by the browser itself — invisible to
  every earlier test in this repo (`TestClient`, Node `fetch` scripts,
  curl) because CORS is a browser-only enforcement, not a server-side
  check. Fixed in `apps/api/app/main.py` via `CORSMiddleware`, origins
  from `Settings.cors_allowed_origins` (comma-separated, defaults cover
  Next's dev-server fallback ports 3000/3001). **Lesson: HTTP-client-level
  testing (Python, Node scripts, `TestClient`) cannot catch CORS bugs —
  only a real browser can.** Also fixed in the same pass: `VARIABLE_LABELS`
  was missing an entry for `1.5_symmetry`, so the "Why?" panel showed the
  raw id instead of "Facial symmetry" (the *value* was already correctly
  hidden — this was a label gap, not a leak).
  **Since then, the live Supabase stack has also been verified**, closing
  the gap above: real `generate-keys.sh` secrets, all 11 containers
  healthy (see the `db`-first-boot gotcha in Commands), and a Playwright
  run through the actual `/signup` and `/login` pages against that live
  stack — real signup → real session → log out → log back in with the
  same credentials → full upload → worker → report cycle, all real, no
  seeded tokens. Confirmed directly via `curl` beforehand too: an
  under-18 signup gets refused by the Postgres hook with the exact
  configured message (`403`, "This service is restricted to users 18 and
  older."), an adult signup succeeds and the resulting JWT has exactly
  the shape `apps/api/app/deps.py` assumes (`aud: "authenticated"`,
  `user_metadata.date_of_birth`) — those assumptions were guesses when
  first written and are now confirmed against real GoTrue output. No
  application-code bugs surfaced in this pass — every issue was a local
  dev-environment/orchestration one (the `db` startup race above; a
  stray Next.js process left over from an earlier session holding port
  3000 and a lock on `.next/trace`, unrelated to this feature).
  **`/upload` now supports an optional second (profile) photo** — a
  second `<input type=file>` ("Profile photo (optional...)"), and
  `handleAnalyze` requests `capture_contexts: ["frontal", "profile"]`
  and uploads/completes both when one is chosen, matching the backend's
  two-photo pipeline (see the Phase 2 note above). `VARIABLE_LABELS`
  gained `1.6_ear_shape`/`1.7_chin`/`1.8_nose_profile`. Verified the same
  way as the rest of this feature — real browser (Playwright), two real
  upscaled AFLW2000-3D photos, seeded auth token — and this run caught
  two more real bugs, same "only a real browser catches this" lesson as
  the CORS one above:
  - **Presigned upload URLs used the docker-internal MinIO hostname**,
    unresolvable by a browser running on the host
    (`net::ERR_NAME_NOT_RESOLVED` on the PUT). `S3_ENDPOINT_URL=http://minio:9000`
    is correct for the API/worker containers' own server-to-MinIO calls
    but was also being used to *sign* the URL the browser has to follow
    directly. Fixed with a second setting,
    `S3_PUBLIC_ENDPOINT_URL` (`apps/api/app/config.py`, defaults to
    `s3_endpoint_url` if unset so every non-browser caller is
    unaffected) — `storage.generate_presigned_upload_post` now signs
    with it specifically, while `download_to_path`/`delete_object` keep
    using the internal one. Set to `http://localhost:9000` in
    `infra/.env`(.example) since MinIO's ports are published to the host.
  - **`services/pipeline/recommendations/beard.py` never actually
    consumed chin projection (1.7)**, despite SPEC.md's own 1.7 section
    explicitly saying its output is "used alongside 1.3, not standalone"
    and "refines beard fullness recommendation" — a real violation of
    CLAUDE.md principle 1/3 (every measurement ships with a consuming
    recommendation) that the registry's traceability mechanism can't
    catch on its own, since it only enforces that declared `requires`
    get traced, not that a measurement SPEC says should be consumed
    actually is anywhere. Found while checking why the new `1.7_chin`
    variable had no recommendation surfacing it in the UI. Fixed:
    `4.1_beard_shape` now also `requires=(..., "1.7_chin", ...)` and adds
    a note for "weaker projection" (recommend fuller chin coverage) or
    "strong projection" (either trimmed or full works) — no note for
    "average" or "not assessed". `1.8_nose_profile` has no equivalent fix
    yet: SPEC maps it to makeup contouring guidance, which is §6 (color/
    wardrobe) and genuinely unbuilt — that's an honest scope gap, not a
    bug, tracked alongside the rest of §6 below, not a measurement
    silently going nowhere by oversight. Confirmed in the real-browser
    report: the beard recommendation's "Why?" panel now lists "Chin
    projection & width: average · weaker projection" and its notes
    include the new chin-driven line, alongside symmetry still correctly
    hidden as "internal measurement (not displayed)".
- **Photo retention/purge is implemented** (`workers/retention.py`) —
  closes the architecture plan §7 gap that existed since Phase 0 (the
  `retain_until` timestamp was on `PhotoUpload` from the start, but
  nothing ever acted on it). Deletes the S3 object once
  `retain_until` has passed, and — once every photo in a session is
  purged — also clears that session's `LandmarkSet.points` to `{}`
  (landmark coordinates are biometric identifiers even without the
  source image). DB rows are kept as an audit trail (upload/purge
  timestamps); only the sensitive payloads are deleted. Wired as an arq
  cron job (`WorkerSettings.cron_jobs`, daily at 03:00) and also directly
  callable (`scripts/run_retention_purge.py`, or `enqueue_job` — it's in
  `functions` too, not just `cron_jobs`). **Real bug found and fixed via
  real-infra testing**: the first version silently purged zero landmark
  sets, ever — `apps/api/app/db.py`'s `SessionLocal` is `autoflush=False`,
  so the "are all of this session's photos purged yet" count query inside
  the same function ran *before* the just-made `photo.purged_at = now`
  assignments were visible to it, always counting the photo as
  not-yet-purged. Fixed with an explicit `db.flush()` between the two
  loops. Verified against real Postgres + MinIO: an expired photo gets
  its object deleted and both rows correctly marked; a not-yet-expired
  photo in the same run is left untouched; re-running with nothing left
  to purge is a clean no-op.
- **Phase 1 is implemented for real** (not stubs): face shape (1.1),
  forehead ratio (1.2), jaw shape (1.3), cheekbone (1.4), symmetry (1.5),
  beard shape (4.1), and glasses frames (5.1) — pure-geometry rule-based
  classifiers with real threshold logic, unit-tested against synthetic
  `LandmarkSet`s in `services/pipeline/tests/` (no CV runtime needed for
  these tests). Hair density (3.1) is a deliberate placeholder (always
  returns "medium", flagged via `raw_value["placeholder"]`) until Phase 4's
  trained classifier exists — needed so 4.1's graph is computable now.
  **CALIBRATION STATUS (updated after real-photo testing + landmark
  visual verification — see `data/test-photos/`, 130 synthetic faces,
  MIT-licensed, see NOTICE.md for provenance):** `forehead_ratio` and
  `cheekbone` bands were rebased on real output (30-photo batch) after the
  original SPEC-derived numbers put 100% of real photos in a single band
  each — see the CALIBRATION NOTE comments in those two files. `face_shape`
  was tested and found skewed (25/30 "heart", zero of 5 other categories);
  rather than threshold-patch it blind, the landmark indices were visually
  verified by overlaying them on real photos (draw each named point +
  index number on the image, cross-check against MediaPipe's own
  `FACE_LANDMARKS_FACE_OVAL` contour) — this found a real bug:
  `TEMPLE_LEFT/RIGHT` (mediapipe_points.py) sat almost on top of
  `CHEEKBONE_LEFT/RIGHT`, both near the ear, so forehead_width ≈
  cheek_width always. Fixed (127/356 → 21/251, verified numerically
  narrower than cheek width across 15 photos, matching real anthropometry).
  Re-tested: face_shape distribution shifted to 27/30 "oval", 2/30
  "diamond", 1/30 "heart" — far more plausible for a curated/idealized
  synthetic face set. `jaw_corner_left/right`, `cheekbone_left/right`,
  `forehead_top`, and `chin` were all visually confirmed correctly placed
  in the same pass — not changed. Square/round/triangle/oblong remain
  unreached in this sample (jaw_width still runs ~75-85% of cheek/forehead
  width) but that now looks like real dataset composition (SFHQ curation
  bias) rather than a landmark bug, since the jaw landmarks check out
  visually — left as an open question, not patched. `jaw_shape` and
  `symmetry` showed reasonable variety throughout and were never changed.
  All of this is n=15-30 from one curated synthetic dataset — real
  evidence, but still thin; re-validate against a larger, demographically
  varied, ideally real-camera-photo batch before trusting any of it in
  production, per SPEC.md's own "tunable per demographic calibration data"
  caveat.
- **Phase 2 (SPEC 1.6 ear shape, 1.7 chin, 1.8 nose profile) is
  implemented for real**, with several real findings along the way:
  - **1.6 ear shape is an honest, permanent stub, not a calibration
    gap.** Direct inspection of all 478 points MediaPipe's FaceLandmarker
    produces (on a real photo with a clearly visible ear) confirmed the
    mesh has zero ear landmarks — it stops at the jaw/cheek boundary.
    `services/pipeline/measurements/ear_shape.py` registers into the DAG
    and always raises `NotImplementedError` documenting this; building
    1.6 for real needs a dedicated ear-detection model that isn't in this
    stack, not a threshold or photo fix like the rest of Phase 2.
  - **This exposed a real DAG-engine bug, now fixed.** Before Phase 2,
    every registered module either worked or hadn't been registered yet
    — no stub had ever been wired into the live registry. Registering
    ear_shape's `NotImplementedError` would have crashed
    `Registry.run()` outright, taking down every other
    measurement/recommendation in the same report, not just ear_shape.
    Fixed in `services/pipeline/engine/registry.py`: `run()` now wraps
    each node's `compute()` in try/except, tracks failed node ids, and
    skips (rather than crashing on) any node depending on a failed one —
    verified with synthetic-registry unit tests
    (`services/pipeline/tests/test_engine.py`) and by running the real
    full graph (`test_pipeline_end_to_end.py`): `1.6_ear_shape` is absent
    from the output, everything else still computes. Exceptions are
    swallowed, not logged, by design for now — fine for a known stub,
    but means a genuine bug in a real module would also fail silently;
    revisit with real logging if that becomes a problem in practice.
  - **1.7 chin width is calibrated against real photos.** New landmarks
    `CHIN_LEFT`/`CHIN_RIGHT` (`mediapipe_points.py`, indices 176/400)
    were visually and numerically verified against candidate indices
    before use (closer to the menton's true height than 150/379 or
    149/378). Ran the real extractor + pose guard across all 150 real
    AFLW2000-3D photos; 101 passed the pose guard. Initial SPEC-derived
    bands (<0.40/0.40-0.50/>0.50) would have put 100/101 in "narrow" —
    the same single-bucket failure `forehead_ratio.py`/`cheekbone.py`
    already hit — so bands were rebased on the real distribution
    (<0.31 narrow / 0.31-0.34 average / >0.34 wide, a real 28/51/22
    split across the sample).
  - **Chin projection (1.7) and nose profile (1.8) are implemented but
    provisional**, both gated on an optional profile photo and reporting
    `"not assessed (no profile photo provided)"` without one. Real
    end-to-end tested — two real AFLW2000-3D photos run through
    `extract_landmark_set(frontal, profile)` then the full registry
    (mismatched identity, since AFLW2000-3D has no matched frontal/
    profile pairs — a plumbing test, not an accuracy one) — confirmed
    both fields produce an assessed value when profile data exists and
    correctly fall back to "not assessed" when it doesn't. Their actual
    band boundaries (projection <0.3/0.3-0.7/>0.7, nasofrontal angle
    </>=160°) remain **unverified against true profile submissions** —
    starting guesses, not calibrated measurements, same caveat as the
    rest of this file's calibration notes.
  - **Added a pose guard that Phase 1 needed all along.** Direct testing
    found FaceLandmarker doesn't fail on a moderately turned face — it
    *extrapolates* the far-side landmarks onto where they'd sit on a
    frontal face instead of flagging uncertainty (confirmed by
    overlaying points on real angled photos). Every Phase 1 bilateral
    measurement (face_shape, jaw_shape, cheekbone, symmetry) was
    silently exposed to this before now.
    `services/pipeline/validation/photo_quality.py`'s `validate_photo()`
    now takes a `capture_context` and, for `"frontal"`, runs a full
    FaceLandmarker pass and rejects anything below
    `MIN_FRONTALITY_RATIO = 0.25` — calibrated against 8 real photos
    (clean frontals 0.78-0.93, a confirmed ~30-40° turn at 0.14, a
    hair-occluded side at 0.23). A `"profile"` photo skips this guard
    entirely (it's supposed to be turned) and skips the FaceLandmarker
    call altogether. n=8 is thin; revisit with more real
    accepted/rejected photos.
  - **"Profile photo" in this pipeline means a strong 3/4 turn, not a
    true ~90° profile** — FaceLandmarker fails outright ("no face
    detected") on a true side-on shot, confirmed by direct testing. Only
    midline points (`profile_forehead_top/nose_bridge/nose_tip/chin`)
    are ever extracted from it; bilateral points are never taken from a
    turned photo, for the same extrapolation reason the pose guard
    above exists.
  - **The worker pipeline now actually processes a second photo.**
    `workers/worker.py`'s `validate_photo_task` passes `capture_context`
    into `validate_photo()` and, after each photo (frontal or profile)
    finishes validating, checks a new `_ready_for_extraction()`: ready
    once the required frontal photo is `valid` AND every other requested
    photo has left `pending` (valid or rejected — a rejected or
    never-submitted profile doesn't block the report, it just means
    chin/nose_profile report "not assessed"). `extract_landmarks_task`
    now fetches the latest valid frontal and (if any) profile photo and
    calls `extract_landmark_set(frontal_path, profile_path)`.
    **Since verified live**: `scripts/smoke_test_api_flow.py` now takes
    an optional second (profile) photo argument and asserts
    `1.7_chin`/`1.8_nose_profile` come back assessed, not stubbed. Run
    against the real dockerized stack (`infra/docker-compose.yml` —
    Postgres/Redis/MinIO/api/worker all real, migrations applied) with
    two real upscaled AFLW2000-3D photos (mismatched identity, a
    plumbing test): full `POST /analysis-sessions` → two presigned
    MinIO PUTs → two `.../complete` calls → poll → report, all real.
    `_ready_for_extraction()`'s gate worked correctly (extraction waited
    for both photos). The two-photo gate's exact race behavior if both
    validations finish in the same instant (each independently deciding
    "ready" and enqueueing extraction twice) wasn't specifically
    provoked, but is low-risk given `extract_landmarks_task`/the DAG task
    already pick "latest" rows and upsert the Report.
  - **This run caught a real, previously-latent Docker-image bug,
    unrelated to Phase 2's own logic but blocking every containerized
    photo validation, Phase 1 included.** `apps/api/Dockerfile` (shared
    by both the `api` and `worker` services) installed `libgl1`/
    `libglib2.0-0` for opencv/mediapipe but not the GL/EGL chain
    mediapipe's Tasks API natively dlopen's even for CPU-only inference.
    First real run failed every `validate_photo_task` with
    `OSError: libEGL.so.1: cannot open shared object file`; adding only
    `libegl1` then surfaced `libGLESv2.so.2` missing next. Fixed by
    installing the full chain at once: `libegl1 libgles2 libsm6 libxext6
    libxrender1`, confirmed by rebuilding both images and getting a real
    report back. This had apparently never been caught because earlier
    Phase 0/1 live-infra verification (see the upload→report flow note
    below) used a worker process run directly on the host, not the
    dockerized `worker` service — the container path itself was untested
    until this run.
  - **Dataset**: DigiFace-1M (checked via `remotezip` over its Azure
    blob host) turned out to be 112×112 frontal-only face-recognition
    crops — useless for pose-angle work regardless of license. Pivoted
    to AFLW2000-3D (`data/test-photos/aflw2000-3d-sample/`, 150 real
    photos + ground truth, see its `NOTICE.md`) once the
    portfolio-not-commercial framing above relaxed licensing strictness
    — real photos of real people, used here for dev/calibration only;
    revisit before any commercial use.
- **Phase 3 (SPEC §2, skin analysis) is implemented for real** — all six
  variables (2.1 skin tone/undertone, 2.2 acne, 2.3 hyperpigmentation,
  2.4 redness, 2.5 texture/pores, 2.6 under-eye) plus a consolidated
  `2.7_skincare_routine` recommendation (SPEC never numbers this one —
  2.2 through 2.6 each independently describe "skincare routine" as
  their mapping, the same pattern 4.1/5.1 follow for their own
  sections; `2.7` is this project's own id, chosen to read as "the §2
  recommendation," documented as such in skincare.py). Skin tone (2.1)
  isn't consumed by it — SPEC maps 2.1 to the clothing/makeup color
  palette, §6.1, which is still unbuilt, an honest gap in the same
  category as 1.8_nose_profile's.
  - **Required a real architecture extension**: Phase 1/2 measurement
    modules are pure landmark geometry with zero pixel access; §2 needs
    actual skin color/texture. Rather than hand raw images to measurement
    modules (which would break the "Layer A is CV-dependency-free, unit
    tests need zero MediaPipe/OpenCV" property Phase 0 deliberately
    built), the extractor now precomputes a `SkinPatchStats` (mean
    CIELAB L*/a*/b* + grayscale Laplacian-variance texture) for six
    landmark-anchored patches (forehead, cheek_left/right, under_eye_
    left/right, chin) and stores them in a new `LandmarkSet.skin_samples`
    dict (`services/pipeline/landmarks/types.py`) — §2 modules consume
    plain floats from it exactly like Phase 1 modules consume
    `landmark_set.points`, so they're just as synthetic-fixture-testable
    (see `landmark_fixtures.DEFAULT_SKIN_SAMPLES`/`make_landmark_set`'s
    new `skin_overrides` param). No hair/eye/lip segmentation mask is
    built — patch *centers* (`mediapipe_points.SKIN_SAMPLE_INDICES`)
    were chosen and visually verified (3 real photos, including the
    already-trusted `CHEEKBONE_LEFT/RIGHT` as a left/right sanity
    anchor) to sit on open skin with clearance from those features
    instead, the same landmark-anchored-proxy approach as
    `forehead_top` standing in for a true hairline.
  - **Calibrated against 37 real AFLW2000-3D photos** (3 of 40 failed
    extraction, excluded): acne (2.2) and hyperpigmentation (2.3) hit
    the exact same "100% in one bucket" failure as forehead_ratio/
    cheekbone/chin before them — guessed bands put 30/37 and 28/37
    respectively in "notable". Rebased on the real quartile spread
    (acne max_score 8.2-3756.1, p25/p50/p75 47.7/128.0/319.1;
    hyperpigmentation max_deviation 1.9-64.6, p25/p50/p75
    7.0/16.8/27.2) — both now split roughly 25% per band across the
    sample. Redness, texture, and under-eye bands were reasonable on
    the first guess (real spread across all bands, no rebasing done).
    Skin tone's undertone skews warm (30/37) even after this — flagged
    as a known limitation (no lighting/white-balance normalization, a
    simplified `mean_a + mean_b` warmth proxy rather than true
    colorimetric undertone classification) rather than blind-patched,
    since there's no ground-truth undertone label to calibrate against,
    unlike acne/hyperpigmentation's self-evident single-bucket failure.
  - **Two real bugs found via live-infra verification** (real Docker
    stack, real browser, real photo — the same discipline that caught
    the GL-library and presigned-URL bugs earlier), neither in the new
    CV logic itself:
    - `apps/api/app/models.py` isn't bind-mounted into the `worker`
      service (`infra/docker-compose.yml` only mounts `workers/` and
      `services/` there — `apps/api` is baked into the image at build
      time). Adding the `skin_samples` column and editing `models.py`
      had no effect on a restarted worker container — it was still
      running the pre-edit code baked into the old image, crashing
      every `extract_landmarks_task` with `TypeError: 'skin_samples' is
      an invalid keyword argument for LandmarkSet`. Every prior
      iteration this session only touched `services/`/`workers/` files,
      which *are* live-mounted, so a plain restart had always been
      enough — this is the first time an `apps/api` change needed to
      reach the worker, and it needs an image rebuild
      (`docker compose build worker`), not just a restart. Worth
      remembering for any future `apps/api/app/models.py` change.
    - An interrupted `npm run build` (run earlier to sanity-check the
      Phase 2 frontend change) left `apps/web/.next/` in a corrupted
      mixed dev/build state, causing every `/upload` request to 500
      with `Cannot find module './102.js'` — unrelated to this
      feature's code, fixed by stopping the dev server, deleting
      `.next/`, and restarting clean.
  - Verified live end-to-end (real dockerized stack + real browser,
    same harness as the Phase 2 profile-photo verification): a real
    photo with genuinely visible forehead texture/blemishes (the same
    AFLW2000-3D sample used to visually verify landmark placement
    earlier, data/test-photos/aflw2000-3d-sample/image00061.jpg)
    correctly came back `2.2_acne: "notable visible texture/redness in
    the forehead area, consistent with visible blemishes"` — real
    signal matching a real visible condition in the photo, not noise.
    `ReportView.tsx` needed two fixes to render `2.7_skincare_routine`
    cleanly: `RECOMMENDATION_LABELS`/`VARIABLE_LABELS` were missing
    entries for it and all six §2 ids (showed raw ids otherwise), and
    its `output.routine`/`output.suggestions` shape wasn't handled by
    the existing `mainValue` fallback chain (fell through to
    `formatDisplayValue(output)`, which flattened routine text +
    suggestions + notes into one run-on paragraph that then duplicated
    the notes bullet list below it) — fixed by adding a `routine`
    branch to `mainValue` and a dedicated `suggestions` bullet list
    alongside the existing `notes` one.
- **Phase 4 (SPEC §6, color & wardrobe) is implemented, closing out
  SPEC.md's full variable set** — every section (§1-6) this pipeline
  can honestly build without a trained model now has real logic, not a
  stub. §6.1 (seasonal color palette), §6.1a (feature distinctiveness),
  §6.1b (expression coaching), and §6.2 (gendered styling tendency) are
  real; §6.3 (age bracket) is an honest stub, same category as 1.6 ear
  shape — SPEC explicitly requires "a standard age-estimation model,"
  which doesn't exist in this pipeline, and geometry-based age guessing
  would be a fabricated signal, not a threshold-tuning gap. 3.1 hair
  density also got a real implementation in this pass (previously a
  pure placeholder) — curl pattern remains honestly unassessed
  (`raw_value["curl_assessed"] = False` always), same reasoning as 6.3.
  - **Required a second architecture extension**, on top of §2's
    skin-patch one: §6.1 needs hair color and eye color, neither of
    which has a face-mesh landmark. Eye color reuses MediaPipe's iris
    refinement points (indices 468/473 — confirmed the installed model
    outputs 478 points, not just 468, i.e. iris landmarks are already
    there) at a much smaller patch size than skin patches (an iris is
    only ~8% of face width across; reusing the skin patch size would
    spill past it). Hair color (and the real 3.1 density signal) reuses
    an *extrapolated* point above `forehead_top` — no landmark exists on
    hair at all — visually verified across 4 real photos (a full
    hairline, a high updo, a short fringe, and a short/borderline
    hairline) to land in hair, not forehead skin or background; a
    genuinely receding hairline isn't covered and would land this on
    skin instead, an acknowledged limitation. Both reuse the existing
    `LandmarkSet.skin_samples` dict/`SkinPatchStats` shape (hair/iris
    aren't literally skin, but share the exact CIELAB+texture
    mechanics) rather than adding new types.
  - **Three real bugs caught by running against 37 real AFLW2000-3D
    photos** (same discipline as every other calibration pass this
    session): hair color's red/auburn check (`a > 14 and a > b*0.7`)
    fired on 35% of photos — inspecting the actual a/b values showed
    most were warm blonde/brown hair where *both* channels run high
    together, not red-dominant; `a > b*0.7` is satisfied by almost any
    warm color. Tightened to `a > 18 and a > b`. Eye color's "gray"
    check (`saturation < 6`) fired on 38% — those rows were mostly also
    very low-L* (near-black), almost certainly the small iris patch
    catching pupil-edge pixels rather than genuinely gray/light eyes;
    fixed by requiring `L >= 20` too, so dark+desaturated falls through
    to "brown" instead. **Most significant: 6.1b's mouth-corner-lift
    note had the comparison direction backwards** — `upturn_fraction`
    is *lower* when corners already sit lifted toward the nose, but the
    code fired "try lifting your corners" when the fraction was *low*,
    telling people who already read as smiling to smile more, while
    staying silent on genuinely neutral photos. Caught the same way as
    the others — real photos, real numbers, checking the direction made
    sense — not something a synthetic fixture would have surfaced,
    since a hand-picked fixture is exactly where an author's own
    directional assumption goes unchallenged.
  - **`client_preferences` is now wired through for real**, not just
    structurally supported by the DAG engine. 6.1a/6.2 are the first
    nodes in this codebase to actually use `client_preference:<key>`,
    and until this pass nothing on the API/worker path ever passed a
    `client_preferences` dict into `registry.run()` at all — it always
    silently defaulted to `{}`. Closed the loop: `AnalysisSession` gained
    a `client_preferences` JSONB column (migration
    `a33c227dfa75_add_client_preferences_to_analysis_` — same
    `server_default='{}'` fix autogenerate needed for the `skin_samples`
    migration before it), `POST /analysis-sessions` accepts and
    validates it (`uploads.py`'s `VALID_CLIENT_PREFERENCES`,
    `attention_goal`/`presentation_goal`, each a closed set of values),
    and `run_measurement_recommendation_dag_task` loads
    `session.client_preferences` and passes it through. `apps/web/upload`
    gained two optional `<select>`s for these goals. Verified live (real
    browser, real two preferences selected): both recommendations
    correctly reflected the chosen goals in the resulting report.
  - **Fixed a real, pre-existing frontend gap while verifying this
    live**: `ReportView.tsx` only ever rendered measurements referenced
    by some recommendation's `input_measurement_ids` — any PUBLIC
    measurement nothing consumes (1.8_nose_profile since Phase 2, now
    also 6.1b_expression_coaching by design, since its own output *is*
    the final coaching text with no separate recommendation module)
    was computed, stored, present in the report JSON, and never shown
    anywhere in the UI. Not a new bug, but newly consequential —6.1b
    made it a real, user-visible gap rather than a one-off edge case.
    Fixed with a small "Other findings" section rendering any public
    measurement not already referenced above — confirmed live: Nose
    profile and Expression-in-this-photo both now actually appear.
  - **This closes out every SPEC.md section this pipeline can honestly
    build.** What's left, all explicitly flagged rather than silently
    missing: 1.6 ear shape and 6.3 age bracket (both need a model this
    stack doesn't have), 3.1's curl-pattern half, and every calibration
    note's own "provisional, revisit with more/better data" caveat
    throughout §1-6 — this is a working, tested, live-verified
    full-stack application built on honestly-scoped classical CV, not a
    production-accuracy-verified one; see each module's own docstring
    for its specific confidence level before trusting it beyond a
    portfolio/demo context.
- `services/pipeline/landmarks/extractor.py` and
  `services/pipeline/validation/photo_quality.py` use MediaPipe's **Tasks
  API** (`mp.tasks.vision.FaceLandmarker` / `FaceDetector`), not the
  legacy `mp.solutions` API — real-environment testing found `mp.solutions`
  doesn't exist at all in the installed mediapipe (1.0.0); an earlier
  version of this code targeted it on a stale assumption and crashed
  immediately. Model assets (`.task`/`.tflite`) aren't vendored in the repo
  (multi-MB binaries) — `services/pipeline/landmarks/model_cache.py`
  downloads and caches them on first use from Google's public model
  storage; prefer pre-fetching in the Docker image build for production so
  container startup doesn't need outbound network access. Also: OpenCV's
  bundled Haar cascade (`cv2.data.haarcascades`) was tried first for face
  counting and doesn't work — `opencv-python-headless` doesn't reliably
  ship the cascade XML files (confirmed empty on a real install) — don't
  reintroduce that approach.
- `extractor.py`/`model_cache.py` are deliberately **not** imported by
  `services/pipeline/landmarks/__init__.py`, so that package (and anything
  built on `landmarks.types`) stays importable without pulling in
  mediapipe/opencv — import the extractor explicitly where actually needed.
  Same reasoning kept `services/pipeline/measurements/`/`recommendations/`
  CV-dependency-free — all Phase 1 unit tests run against synthetic
  `LandmarkSet`s with zero MediaPipe/OpenCV install required.