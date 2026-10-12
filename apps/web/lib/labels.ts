// Human-readable labels for SPEC.md variable/recommendation ids — keep in
// sync with services/pipeline/measurements/ and .../recommendations/ as
// Phase 2+ variables land.

export const VARIABLE_LABELS: Record<string, string> = {
  "1.1_face_shape": "Face shape",
  "1.2_forehead_ratio": "Forehead height",
  "1.3_jaw_shape": "Jaw shape",
  "1.4_cheekbone": "Cheekbone prominence",
  "1.5_symmetry": "Facial symmetry",
  "1.6_ear_shape": "Ear shape",
  "1.7_chin": "Chin projection & width",
  "1.8_nose_profile": "Nose profile",
  "3.1_hair_density": "Hair density",
};

export const RECOMMENDATION_LABELS: Record<string, string> = {
  "4.1_beard_shape": "Beard shape",
  "5.1_glasses_frames": "Glasses frames",
};

export function formatDisplayValue(value: unknown): string {
  if (value == null) return "—";
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(formatDisplayValue).join(", ");
  if (typeof value === "object") {
    return Object.values(value as Record<string, unknown>).map(formatDisplayValue).join(" · ");
  }
  return String(value);
}
