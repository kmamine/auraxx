"""Runs the real pipeline (photo validation -> MediaPipe landmark
extraction -> full measurement/recommendation DAG) against a real photo
and saves an enriched report JSON for the long-form, educational
"instructive" example report, not a mockup.

Unlike the production API's ReportPublic (apps/api/app/schemas.py), which
deliberately excludes raw_value from what's returned to a live user (see
CLAUDE.md's internal_only/display_value split -- that's a real privacy
decision, not an oversight), this script keeps raw_value alongside
display_value for every PUBLIC measurement. That's intentional and
specific to this one illustrative document: a teaching document showing
"here is the actual number, and here is the calibrated band it falls
into" is the traceability principle (CLAUDE.md principle 4) taken to its
fullest, not a privacy regression, since it's never wired into the real
per-user report endpoint. Internal-only measurements (1.5 symmetry) are
still never exposed here, same as production.

Requires the CV extras (mediapipe, opencv-python-headless) -- see
scripts/smoke_test_pipeline.py's own docstring.

Usage: python scripts/generate_example_report.py <photo.jpg> [out.json] [--profile <profile.jpg>]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from services.pipeline import measurements, recommendations  # noqa: F401,E402  registration
from services.pipeline.engine import Visibility as EngineVisibility  # noqa: E402
from services.pipeline.engine import registry as default_registry  # noqa: E402
from services.pipeline.landmarks.extractor import extract_landmark_set  # noqa: E402
from services.pipeline.validation.photo_quality import validate_photo  # noqa: E402


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    photo_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("example-report.json")
    profile_path = None
    if "--profile" in sys.argv:
        profile_path = Path(sys.argv[sys.argv.index("--profile") + 1])

    validation = validate_photo(photo_path, capture_context="frontal")
    if not validation.is_valid:
        print(f"REJECTED: {validation.rejection_reason}")
        sys.exit(1)
    print(f"Photo passed validation: {photo_path}")

    if profile_path is not None:
        profile_validation = validate_photo(profile_path, capture_context="profile")
        if not profile_validation.is_valid:
            print(f"PROFILE REJECTED: {profile_validation.rejection_reason}")
            profile_path = None

    landmark_set = extract_landmark_set(photo_path, profile_path)
    print(f"Extracted {len(landmark_set.points)} landmark points")

    measurements_out, recommendations_out = default_registry.run(landmark_set, {})

    measurement_public: list[dict] = []
    for variable_id, m in measurements_out.items():
        if m.visibility is EngineVisibility.PUBLIC:
            measurement_public.append(
                {
                    "variable_id": variable_id,
                    "raw_value": m.raw_value,
                    "display_value": m.display_value,
                }
            )

    recommendation_public: list[dict] = []
    for recommendation_id, r in recommendations_out.items():
        recommendation_public.append(
            {
                "recommendation_id": recommendation_id,
                "output": r.output,
                "input_measurement_ids": list(r.input_measurement_ids),
            }
        )

    report = {
        "analysis_session_id": "example",
        "measurements": measurement_public,
        "recommendations": recommendation_public,
        "generated_at": "2026-10-16T00:00:00Z",
    }

    out_path.write_text(json.dumps(report, indent=2))
    print(
        f"Wrote {out_path} -- {len(measurement_public)} public measurements, "
        f"{len(recommendation_public)} recommendations"
    )


if __name__ == "__main__":
    main()
