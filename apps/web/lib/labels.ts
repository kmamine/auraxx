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
  "2.1_skin_tone": "Skin tone & undertone",
  "2.2_acne": "Acne / blemishes",
  "2.3_hyperpigmentation": "Hyperpigmentation",
  "2.4_redness": "Redness",
  "2.5_skin_texture": "Skin texture",
  "2.6_under_eye": "Under-eye condition",
  "2.8_hair_color": "Hair color",
  "2.9_eye_color": "Eye color",
  "3.1_hair_density": "Hair density",
  "6.1b_expression_coaching": "Expression in this photo",
  "6.3_age_bracket": "Age-appropriate styling bracket",
};

export const RECOMMENDATION_LABELS: Record<string, string> = {
  "4.1_beard_shape": "Beard shape",
  "5.1_glasses_frames": "Glasses frames",
  "2.7_skincare_routine": "Skincare routine",
  "6.1_color_palette": "Color palette",
  "6.1a_feature_distinctiveness": "Attention & styling",
  "6.2_gendered_styling": "Presentation styling",
};

export function formatDisplayValue(value: unknown): string {
  if (value == null) return "n/a";
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(formatDisplayValue).join(", ");
  if (typeof value === "object") {
    return Object.values(value as Record<string, unknown>).map(formatDisplayValue).join(" · ");
  }
  return String(value);
}
