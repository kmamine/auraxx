// Real landmark coordinates extracted from the actual example-report
// photo by the real pipeline (see scripts/generate_example_report.py and
// the one-off extraction used to produce these). Normalized 0-100
// percentages of image width/height, used directly as CSS left/top. Not
// approximate: every section's face illustration below points at the
// exact pixels the measurement it illustrates was computed from.
export const EXAMPLE_PHOTO_SRC = "/example-report-photo.jpg";

export const EXAMPLE_POINTS: Record<string, { x: number; y: number }> = {
  forehead_top: { x: 50.67, y: 31.92 },
  nose_bridge: { x: 50.62, y: 49.29 },
  nose_tip: { x: 50.6, y: 59.38 },
  chin: { x: 50.18, y: 83.4 },
  temple_left: { x: 29.09, y: 41.04 },
  temple_right: { x: 71.08, y: 41.25 },
  cheekbone_left: { x: 27.37, y: 54.61 },
  cheekbone_right: { x: 72.11, y: 54.66 },
  jaw_corner_left: { x: 32.32, y: 73.55 },
  jaw_corner_right: { x: 67.27, y: 73.31 },
  chin_left: { x: 42.88, y: 82.14 },
  chin_right: { x: 57.22, y: 81.92 },
  eye_outer_left: { x: 36.34, y: 47.96 },
  eye_outer_right: { x: 64.3, y: 48.13 },
  eye_inner_left: { x: 45.39, y: 48.49 },
  eye_inner_right: { x: 55.41, y: 48.52 },
  mouth_corner_left: { x: 42.91, y: 69.68 },
  mouth_corner_right: { x: 58.01, y: 69.27 },
  brow_left: { x: 36.64, y: 40.58 },
  brow_right: { x: 64.5, y: 40.69 },
  // Skin/color sample patch centers (services/pipeline/landmarks/mediapipe_points.py
  // SKIN_SAMPLE_INDICES + iris + the extrapolated hair patch) -- different
  // points from the structural NAMED_INDICES above, this is literally
  // where each skin/hair/eye finding's pixels were read from.
  forehead_patch: { x: 50.67, y: 36.58 },
  cheek_left_patch: { x: 35.0, y: 58.63 },
  cheek_right_patch: { x: 65.59, y: 58.56 },
  under_eye_left_patch: { x: 39.89, y: 52.0 },
  under_eye_right_patch: { x: 60.74, y: 52.04 },
  iris_left: { x: 40.12, y: 47.49 },
  iris_right: { x: 60.39, y: 47.67 },
  hair_patch: { x: 50.67, y: 24.71 },
};
