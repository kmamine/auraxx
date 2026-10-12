"""Runs the real Phase 1 pipeline (photo validation -> MediaPipe landmark
extraction -> full DAG) against every photo under data/test-photos/, and
prints a summary — including a face_shape category distribution, since
that's the specific measurement flagged as needing landmark-verification
in CLAUDE.md's calibration status note.

Requires the CV extras (mediapipe, opencv-python-headless) installed —
these aren't in the default dev install because they're heavy; run:
    pip install mediapipe opencv-python-headless numpy

Usage: python scripts/smoke_test_pipeline.py [n]
  n: optional max number of photos to test (default: all)
"""

from __future__ import annotations

import sys
import traceback
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from services.pipeline import measurements, recommendations  # noqa: F401  registration
from services.pipeline.engine import registry as default_registry
from services.pipeline.landmarks.extractor import extract_landmark_set
from services.pipeline.validation.photo_quality import validate_photo


def main() -> None:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    photos_dir = REPO_ROOT / "data" / "test-photos"
    photo_paths = sorted(photos_dir.rglob("*.jpg")) + sorted(photos_dir.rglob("*.png"))
    if limit:
        photo_paths = photo_paths[:limit]

    if not photo_paths:
        print(f"No .jpg/.png files found under {photos_dir} — see its NOTICE.md or add your own.")
        return

    print(f"Testing on {len(photo_paths)} photos\n")

    counts = {"ok": 0, "validation_fail": 0, "extraction_fail": 0, "pipeline_fail": 0}
    face_shape_distribution: dict[str, int] = {}

    for path in photo_paths:
        validation = validate_photo(path)
        if not validation.is_valid:
            counts["validation_fail"] += 1
            print(f"[VALIDATION FAIL] {path.name}: {validation.rejection_reason}")
            continue

        try:
            landmark_set = extract_landmark_set(path)
        except Exception as exc:  # noqa: BLE001 — smoke test, want to keep going
            counts["extraction_fail"] += 1
            print(f"[EXTRACTION FAIL] {path.name}: {exc}")
            continue

        try:
            meas, recs = default_registry.run(landmark_set)
        except Exception:  # noqa: BLE001
            counts["pipeline_fail"] += 1
            print(f"[PIPELINE FAIL] {path.name}:")
            traceback.print_exc()
            continue

        counts["ok"] += 1
        face_shape = meas["1.1_face_shape"].display_value["category"]
        jaw_shape = meas["1.3_jaw_shape"].display_value["category"]
        forehead_band = meas["1.2_forehead_ratio"].display_value["band"]
        cheekbone = meas["1.4_cheekbone"].display_value["prominence"]
        symmetry_band = meas["1.5_symmetry"].raw_value["band"]
        face_shape_distribution[face_shape] = face_shape_distribution.get(face_shape, 0) + 1

        print(
            f"[OK] {path.name}: face={face_shape} jaw={jaw_shape} "
            f"forehead={forehead_band} cheekbone={cheekbone} symmetry={symmetry_band}"
        )
        print(f"       beard='{recs['4.1_beard_shape'].output['beard_shape']}' "
              f"glasses={recs['5.1_glasses_frames'].output['recommended_frame_shapes']}")

    print("\n--- Summary ---")
    print(f"total={len(photo_paths)} " + " ".join(f"{k}={v}" for k, v in counts.items()))
    print(f"face_shape distribution: {face_shape_distribution}")


if __name__ == "__main__":
    main()
