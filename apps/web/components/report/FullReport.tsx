import { Mark } from "../Mark";
import { COLOR_NAME_HEX } from "../../lib/colorNames";
import { HAIR_COLOR_HEX, EYE_COLOR_HEX } from "../../lib/colorSwatchMap";
import { GaugeBar } from "./GaugeBar";
import { BarCompare } from "./BarCompare";
import { ColorSwatch } from "./ColorSwatch";
import { FaceMini } from "./FaceMini";

interface EnrichedMeasurement {
  variable_id: string;
  raw_value: Record<string, unknown>;
  display_value: Record<string, unknown>;
}
interface EnrichedRecommendation {
  recommendation_id: string;
  output: Record<string, unknown>;
  input_measurement_ids: string[];
}
export interface EnrichedReport {
  analysis_session_id: string;
  measurements: EnrichedMeasurement[];
  recommendations: EnrichedRecommendation[];
  generated_at: string;
}

const RECOMMENDATION_TITLES: Record<string, string> = {
  "4.1_beard_shape": "Beard shape",
  "6.1_color_palette": "Color palette",
  "6.1a_feature_distinctiveness": "Attention & styling",
  "6.2_gendered_styling": "Presentation styling",
  "5.1_glasses_frames": "Glasses frames",
  "2.7_skincare_routine": "Skincare routine",
};

interface FaceConfig {
  points: string[];
  lines?: [string, string][];
  accentPoints?: string[];
}

function Section({
  id,
  number,
  title,
  explanation,
  result,
  face,
  children,
}: {
  id: string;
  number: string;
  title: string;
  explanation: string;
  result: string;
  face?: FaceConfig;
  children?: React.ReactNode;
}) {
  return (
    <div className="measure-section" id={id}>
      <div className="measure-grid">
        {face && (
          <div className="measure-face">
            <FaceMini points={face.points} lines={face.lines} accentPoints={face.accentPoints} />
          </div>
        )}
        <div className="measure-body">
          <h3>
            <span className="measure-number">{number}</span> {title}
          </h3>
          <p className="measure-explanation">{explanation}</p>
          {children}
          <p className="measure-result">
            <strong>Result:</strong> {result}
          </p>
        </div>
      </div>
    </div>
  );
}

export function FullReport({ report }: { report: EnrichedReport }) {
  const m = new Map(report.measurements.map((x) => [x.variable_id, x]));
  const get = (id: string) => m.get(id);

  const faceShape = get("1.1_face_shape");
  const foreheadRatio = get("1.2_forehead_ratio");
  const jawShape = get("1.3_jaw_shape");
  const cheekbone = get("1.4_cheekbone");
  const chin = get("1.7_chin");
  const noseProfile = get("1.8_nose_profile");
  const skinTone = get("2.1_skin_tone");
  const acne = get("2.2_acne");
  const hyperpigmentation = get("2.3_hyperpigmentation");
  const redness = get("2.4_redness");
  const skinTexture = get("2.5_skin_texture");
  const underEye = get("2.6_under_eye");
  const hairColor = get("2.8_hair_color");
  const eyeColor = get("2.9_eye_color");
  const hairDensity = get("3.1_hair_density");
  const expression = get("6.1b_expression_coaching");

  return (
    <div className="full-report">
      {/* SECTION 1: Face Shape & Structure */}
      <section className="report-group">
        <h2>1. Face shape & structure</h2>
        <p className="group-intro">
          These eight variables come from the real distances and angles between facial landmarks extracted from
          your photo, the geometric foundation everything else in the beard, glasses, and styling recommendations
          below is built on. Each one below shows exactly which points on your face it was measured from.
        </p>

        {faceShape && (
          <Section
            id="m-1-1"
            number="1.1"
            title="Face shape"
            explanation="Face shape is classified by comparing five real numbers against each other: forehead width, cheekbone width, jaw width, overall face length, and the jaw angle. It's not a single number, it's the relationship between several, which is why a visual comparison is more honest than a single gauge."
            result={`${String(faceShape.display_value.category)} (jaw angle ${Number(faceShape.raw_value.jaw_angle_degrees).toFixed(1)}°)`}
            face={{
              points: ["temple_left", "temple_right", "cheekbone_left", "cheekbone_right", "jaw_corner_left", "jaw_corner_right", "forehead_top", "chin"],
              lines: [
                ["temple_left", "temple_right"],
                ["cheekbone_left", "cheekbone_right"],
                ["jaw_corner_left", "jaw_corner_right"],
                ["forehead_top", "chin"],
              ],
            }}
          >
            <BarCompare
              items={[
                { label: "Forehead width", value: Number(faceShape.raw_value.forehead_width) },
                { label: "Cheekbone width", value: Number(faceShape.raw_value.cheek_width) },
                { label: "Jaw width", value: Number(faceShape.raw_value.jaw_width) },
                { label: "Face length", value: Number(faceShape.raw_value.face_length) },
              ]}
            />
          </Section>
        )}

        {foreheadRatio && (
          <Section
            id="m-1-2"
            number="1.2"
            title="Forehead height ratio"
            explanation="The vertical distance from your hairline to your brow, relative to your overall face length. This feeds directly into the glasses-frame recommendation, since frame height and forehead proportion interact visually."
            result={`${String(foreheadRatio.display_value.band)} (ratio ${Number(foreheadRatio.raw_value.ratio).toFixed(3)})`}
            face={{
              points: ["forehead_top", "brow_left", "brow_right"],
              lines: [["forehead_top", "brow_left"], ["forehead_top", "brow_right"]],
              accentPoints: ["forehead_top"],
            }}
          >
            <GaugeBar
              value={Number(foreheadRatio.raw_value.ratio)}
              min={0.12}
              max={0.24}
              bands={[
                { label: "short", min: 0.12, max: 0.165 },
                { label: "average", min: 0.165, max: 0.19 },
                { label: "tall", min: 0.19, max: 0.24 },
              ]}
            />
          </Section>
        )}

        {jawShape && (
          <Section
            id="m-1-3"
            number="1.3"
            title="Jaw shape"
            explanation={`The angle formed at your chin between the two jaw corners. A sharper angle reads as pointed, a wider one as rounded, with the jaw-to-cheekbone width ratio (here, your jaw is ${Number(jawShape.raw_value.jaw_to_cheek_ratio).toFixed(2)} of your cheekbone width) breaking the tie between square and tapered in the middle range. This is one of the two measurements (with face shape) that drives the beard-shape recommendation.`}
            result={`${String(jawShape.display_value.category)} (${Number(jawShape.raw_value.jaw_angle_degrees).toFixed(1)}°, jaw/cheek ratio ${Number(jawShape.raw_value.jaw_to_cheek_ratio).toFixed(3)})`}
            face={{
              points: ["jaw_corner_left", "jaw_corner_right", "chin"],
              lines: [["jaw_corner_left", "chin"], ["chin", "jaw_corner_right"]],
              accentPoints: ["chin"],
            }}
          >
            <GaugeBar
              value={Number(jawShape.raw_value.jaw_angle_degrees)}
              min={90}
              max={150}
              unit="°"
              bands={[
                { label: "pointed", min: 90, max: 110 },
                { label: "square/tapered", min: 110, max: 130 },
                { label: "round", min: 130, max: 150 },
              ]}
            />
          </Section>
        )}

        {cheekbone && (
          <Section
            id="m-1-4"
            number="1.4"
            title="Cheekbone prominence & position"
            explanation="Prominence compares your cheekbone width to the average of your forehead and jaw width. Position tracks how high or low your cheekbones sit between your eye line and chin. Both feed the glasses-frame and presentation-styling recommendations."
            result={`${String(cheekbone.display_value.prominence)}, ${String(cheekbone.display_value.vertical_position)}`}
            face={{
              points: ["cheekbone_left", "cheekbone_right", "eye_outer_left", "eye_outer_right", "chin"],
              lines: [["cheekbone_left", "cheekbone_right"]],
              accentPoints: ["cheekbone_left", "cheekbone_right"],
            }}
          >
            <GaugeBar
              value={Number(cheekbone.raw_value.prominence_ratio)}
              min={1.0}
              max={1.2}
              bands={[
                { label: "subtle", min: 1.0, max: 1.09 },
                { label: "moderate", min: 1.09, max: 1.11 },
                { label: "high/prominent", min: 1.11, max: 1.2 },
              ]}
            />
            <GaugeBar
              value={Number(cheekbone.raw_value.vertical_ratio)}
              min={0}
              max={1}
              bands={[
                { label: "near eyes", min: 0, max: 0.35 },
                { label: "mid-face", min: 0.35, max: 0.55 },
                { label: "near jaw", min: 0.55, max: 1 },
              ]}
            />
          </Section>
        )}

        <Section
          id="m-1-5"
          number="1.5"
          title="Facial symmetry"
          explanation="Measured and used internally to inform the beard-shape and attention-level recommendations, but never shown as a raw number or percentage here, by design. A bare symmetry score invites exactly the kind of verdict-on-your-face framing this product is built to avoid (see brand/positioning.md). You'll see its influence show up as a qualitative note in a recommendation's reasoning, never as a score of its own. No face illustration here either, for the same reason: there's nothing to point at that isn't the number itself."
          result="Internal only, used to inform recommendations, never displayed as a number"
        />

        {chin && (
          <Section
            id="m-1-7"
            number="1.7"
            title="Chin width & projection"
            explanation="Width compares your chin's width to your cheekbone width, and feeds the beard-shape recommendation directly (a narrower chin commonly pairs with added beard fullness to balance it). Projection, how far the chin extends forward in profile, needs a second, angled photo; without one it's honestly reported as not assessed rather than guessed."
            result={`width: ${String(chin.display_value.width)} (${Number(chin.raw_value.chin_width).toFixed(3)}); projection: ${String(chin.display_value.projection)}`}
            face={{
              points: ["chin_left", "chin_right", "cheekbone_left", "cheekbone_right"],
              lines: [["chin_left", "chin_right"]],
              accentPoints: ["chin_left", "chin_right"],
            }}
          >
            <GaugeBar
              value={Number(chin.raw_value.width_ratio)}
              min={0.25}
              max={0.4}
              bands={[
                { label: "narrow", min: 0.25, max: 0.31 },
                { label: "average", min: 0.31, max: 0.34 },
                { label: "wide", min: 0.34, max: 0.4 },
              ]}
            />
          </Section>
        )}

        <Section
          id="m-1-6"
          number="1.6"
          title="Ear shape & size"
          explanation="SPEC.md calls for this, but it's an honest, permanent gap rather than a calibration shortfall. MediaPipe's face mesh, the model this pipeline is built on, simply has no landmarks on the ear; the mesh stops at the jaw and cheek boundary. Building this for real would need a dedicated ear-detection model this stack doesn't have, not a threshold tweak."
          result="Not implemented, confirmed model-capability gap, not a calibration gap"
        />

        {noseProfile && (
          <Section
            id="m-1-8"
            number="1.8"
            title="Nose profile"
            explanation="The nasofrontal angle, how the bridge of the nose meets the forehead in profile, feeds makeup-contouring guidance in the full spec. It needs a genuinely angled second photo to measure; this example only has one frontal photo, so it's reported honestly as not assessed."
            result={String(noseProfile.display_value.category)}
            face={{ points: ["nose_bridge", "nose_tip"], lines: [["nose_bridge", "nose_tip"]] }}
          />
        )}
      </section>

      {/* SECTION 2: Skin Analysis */}
      <section className="report-group">
        <h2>2. Skin analysis</h2>
        <p className="group-intro">
          All six findings below come from real CIELAB color and texture sampling at specific points on your face
          (forehead, cheeks, under-eyes, chin), compared against your own skin as a baseline, not an external
          population average. Every finding here is descriptive, never diagnostic, with a standing note to see a
          dermatologist for anything persistent or severe. The highlighted points below are the exact pixels each
          finding was read from.
        </p>

        {skinTone && (
          <Section
            id="m-2-1"
            number="2.1"
            title="Skin tone & undertone"
            explanation={`Tone comes from measured lightness (CIELAB L*, read here as ${Number(skinTone.raw_value.mean_l).toFixed(1)}). Undertone comes from a warmth score combining the red (a*=${Number(skinTone.raw_value.mean_a).toFixed(1)}) and yellow (b*=${Number(skinTone.raw_value.mean_b).toFixed(1)}) channels into one warmth score of ${Number(skinTone.raw_value.warmth_score).toFixed(1)}. Both feed the color-palette recommendation directly.`}
            result={`${String(skinTone.display_value.tone)} tone, ${String(skinTone.display_value.undertone)} undertone`}
            face={{ points: ["forehead_patch", "cheek_left_patch", "cheek_right_patch"] }}
          >
            <GaugeBar
              value={Number(skinTone.raw_value.mean_l)}
              min={30}
              max={90}
              bands={[
                { label: "deep", min: 30, max: 45 },
                { label: "medium-deep", min: 45, max: 55 },
                { label: "medium", min: 55, max: 65 },
                { label: "light-medium", min: 65, max: 75 },
                { label: "light", min: 75, max: 90 },
              ]}
            />
          </Section>
        )}

        {acne && (
          <Section
            id="m-2-2"
            number="2.2"
            title="Acne / blemishes"
            explanation={`Compares redness and texture across four patches (forehead, both cheeks, chin) against each other; the patch with the highest combined score sets the finding. Here that was the ${String(acne.raw_value.region)} patch. Feeds the skincare routine recommendation.`}
            result={`${String(acne.display_value.severity)}, ${String(acne.display_value.finding)}`}
            face={{
              points: ["forehead_patch", "cheek_left_patch", "cheek_right_patch", "chin"],
              accentPoints: [String(acne.raw_value.region) === "chin" ? "chin" : `${acne.raw_value.region}_patch`],
            }}
          >
            <GaugeBar
              value={Number(acne.raw_value.max_score)}
              min={0}
              max={400}
              bands={[
                { label: "none", min: 0, max: 50 },
                { label: "mild", min: 50, max: 130 },
                { label: "moderate", min: 130, max: 320 },
                { label: "notable", min: 320, max: 400 },
              ]}
            />
          </Section>
        )}

        {hyperpigmentation && (
          <Section
            id="m-2-3"
            number="2.3"
            title="Hyperpigmentation / dark spots"
            explanation={`Looks for patches noticeably darker than your own median skin lightness across the same four sample points. The ${String(hyperpigmentation.raw_value.region)} patch deviated the most. A relative, same-face comparison, not a comparison to anyone else's skin.`}
            result={`${String(hyperpigmentation.display_value.severity)}, ${String(hyperpigmentation.display_value.finding)}`}
            face={{
              points: ["forehead_patch", "cheek_left_patch", "cheek_right_patch", "chin"],
              accentPoints: [String(hyperpigmentation.raw_value.region) === "chin" ? "chin" : `${hyperpigmentation.raw_value.region}_patch`],
            }}
          >
            <GaugeBar
              value={Number(hyperpigmentation.raw_value.max_deviation)}
              min={0}
              max={40}
              bands={[
                { label: "none", min: 0, max: 7 },
                { label: "mild", min: 7, max: 17 },
                { label: "moderate", min: 17, max: 27 },
                { label: "notable", min: 27, max: 40 },
              ]}
            />
          </Section>
        )}

        {redness && (
          <Section
            id="m-2-4"
            number="2.4"
            title="Redness"
            explanation="Compares the red channel (CIELAB a*) of your cheeks against your own forehead as a same-face baseline, so it's measuring elevation above your own normal, not an absolute redness scale."
            result={`${String(redness.display_value.severity)}, ${String(redness.display_value.finding)} (elevation ${Number(redness.raw_value.elevation).toFixed(2)})`}
            face={{
              points: ["forehead_patch", "cheek_left_patch", "cheek_right_patch"],
              accentPoints: ["cheek_left_patch", "cheek_right_patch"],
            }}
          >
            <GaugeBar
              value={Number(redness.raw_value.elevation)}
              min={0}
              max={16}
              bands={[
                { label: "minimal", min: 0, max: 3 },
                { label: "mild", min: 3, max: 7 },
                { label: "moderate", min: 7, max: 12 },
                { label: "notable", min: 12, max: 16 },
              ]}
            />
          </Section>
        )}

        {skinTexture && (
          <Section
            id="m-2-5"
            number="2.5"
            title="Skin texture / pore visibility"
            explanation="Uses a high-frequency image variance technique across forehead and cheek patches. Correlates with photo sharpness to some degree, a sharper photo can read slightly more textured, which is why this finding is framed as a general observation, not a precise pore count."
            result={String(skinTexture.display_value.texture)}
            face={{ points: ["forehead_patch", "cheek_left_patch", "cheek_right_patch"] }}
          >
            <GaugeBar
              value={Number(skinTexture.raw_value.mean_texture_variance)}
              min={0}
              max={100}
              bands={[
                { label: "smooth", min: 0, max: 25 },
                { label: "some texture", min: 25, max: 60 },
                { label: "more visible texture", min: 60, max: 100 },
              ]}
            />
          </Section>
        )}

        {underEye && (
          <Section
            id="m-2-6"
            number="2.6"
            title="Under-eye condition"
            explanation="Compares the lightness of your under-eye area to your own cheek as a baseline. Covers darkness only, puffiness isn't assessed since that needs a denser landmark set than this pipeline samples."
            result={`${String(underEye.display_value.finding)} (deviation ${Number(underEye.raw_value.darkness_deviation).toFixed(2)})`}
            face={{
              points: ["under_eye_left_patch", "under_eye_right_patch", "cheek_left_patch", "cheek_right_patch"],
              accentPoints: ["under_eye_left_patch", "under_eye_right_patch"],
            }}
          >
            <GaugeBar
              value={Number(underEye.raw_value.darkness_deviation)}
              min={0}
              max={14}
              bands={[
                { label: "minimal", min: 0, max: 3 },
                { label: "mild shadowing", min: 3, max: 7 },
                { label: "noticeable", min: 7, max: 14 },
              ]}
            />
          </Section>
        )}
      </section>

      {/* SECTION 3: Hair + 2.8/2.9 color */}
      <section className="report-group">
        <h2>3. Hair & color</h2>
        <p className="group-intro">
          Hair and eye color are sampled the same way as skin tone, real CIELAB values at a landmark-anchored patch,
          not a guess from a general description. Both feed the color-palette recommendation.
        </p>

        {hairColor && (
          <Section
            id="m-2-8"
            number="2.8"
            title="Hair color"
            explanation={`Sampled from a patch extrapolated just above the hairline landmark (CIELAB L*=${Number(hairColor.raw_value.mean_l).toFixed(1)}, a*=${Number(hairColor.raw_value.mean_a).toFixed(1)}, b*=${Number(hairColor.raw_value.mean_b).toFixed(1)}). MediaPipe has no landmark directly on hair, so this patch position was visually verified against real photos first.`}
            result={String(hairColor.display_value.color)}
            face={{ points: ["hair_patch"] }}
          >
            <ColorSwatch
              hex={HAIR_COLOR_HEX[String(hairColor.display_value.color)] ?? "#8A6239"}
              label={String(hairColor.display_value.color)}
            />
          </Section>
        )}

        {eyeColor && (
          <Section
            id="m-2-9"
            number="2.9"
            title="Eye color"
            explanation="Sampled from the iris landmarks MediaPipe's face mesh provides (478-point mode, not the base 468), at a patch small enough to stay inside the iris rather than spilling onto the sclera."
            result={String(eyeColor.display_value.color)}
            face={{ points: ["iris_left", "iris_right"] }}
          >
            <ColorSwatch
              hex={EYE_COLOR_HEX[String(eyeColor.display_value.color)] ?? "#4A3324"}
              label={String(eyeColor.display_value.color)}
            />
          </Section>
        )}

        {hairDensity && (
          <Section
            id="m-3-1"
            number="3.1"
            title="Hair density"
            explanation="Uses the same texture-variance technique as skin texture, applied to the hair patch instead. Feeds the beard-shape recommendation (finer growth commonly reads fuller at a shorter length). Curl pattern is honestly not assessed, no labeled dataset exists to calibrate it against."
            result={String(hairDensity.display_value.density)}
            face={{ points: ["hair_patch"] }}
          >
            <GaugeBar
              value={Number(hairDensity.raw_value.texture_variance)}
              min={0}
              max={260}
              bands={[
                { label: "fine/thin-reading", min: 0, max: 60 },
                { label: "medium", min: 60, max: 200 },
                { label: "thick/dense-reading", min: 200, max: 260 },
              ]}
            />
          </Section>
        )}
      </section>

      {/* SECTION 6: Expression + age */}
      <section className="report-group">
        <h2>6. Expression & presentation</h2>

        {expression && (
          <Section
            id="m-6-1b"
            number="6.1b"
            title="Expression in this photo"
            explanation={`Reads brow furrow (ratio ${Number(expression.raw_value.furrow_ratio).toFixed(3)}), mouth-corner lift (${Number(expression.raw_value.upturn_fraction).toFixed(3)}), and smile symmetry (${Number(expression.raw_value.asymmetry_ratio).toFixed(3)}) from this specific photo. This is coaching for your next photo, not a trait about your face, retake the shot and this finding changes.`}
            result={String(expression.display_value.finding)}
            face={{
              points: ["brow_left", "brow_right", "mouth_corner_left", "mouth_corner_right"],
              lines: [["brow_left", "brow_right"], ["mouth_corner_left", "mouth_corner_right"]],
            }}
          />
        )}

        <Section
          id="m-6-3"
          number="6.3"
          title="Age-appropriate styling bracket"
          explanation="SPEC.md calls for a standard age-estimation model here. This pipeline doesn't have one, and estimating age from pure landmark geometry would be an unreliable, fabricated signal, exactly the shortcut this project's engineering discipline exists to avoid. A wrong age guess is also reputationally costly in a way a wrong hair-color guess isn't, which raised the bar for shipping this honestly rather than approximately."
          result="Not implemented, a model-capability gap, not a calibration gap"
        />
      </section>

      {/* RECOMMENDATIONS */}
      <section className="report-group">
        <h2>Recommendations</h2>
        <p className="group-intro">
          Every recommendation below consumes a declared subset of the measurements above, never raw photos or
          landmarks directly, and never a measurement visibility marks internal-only. Each one explains its own
          reasoning in full, not just a one-line verdict.
        </p>

        {report.recommendations.map((rec) => {
          const output = rec.output as Record<string, unknown>;
          const exampleColors = Array.isArray(output.example_colors)
            ? (output.example_colors as string[]).filter((name) => name in COLOR_NAME_HEX)
            : [];
          return (
            <div className="recommendation full-report-rec" key={rec.recommendation_id} id={`rec-${rec.recommendation_id}`}>
              <h3>{RECOMMENDATION_TITLES[rec.recommendation_id] ?? rec.recommendation_id}</h3>
              {typeof output.beard_shape === "string" && <p className="main-value">{output.beard_shape}</p>}
              {Array.isArray(output.recommended_frame_shapes) && (
                <p className="main-value">{(output.recommended_frame_shapes as string[]).join(", ")}</p>
              )}
              {typeof output.routine === "string" && <p className="main-value">{output.routine}</p>}
              {typeof output.palette === "string" && (
                <p className="main-value">
                  {output.palette}: {exampleColors.join(", ")}
                </p>
              )}
              {typeof output.current_presentation === "string" && (
                <p className="main-value">{output.current_presentation}</p>
              )}
              {typeof output.status === "string" && <p className="main-value">{output.status}</p>}

              {exampleColors.length > 0 && (
                <div className="palette-swatches">
                  {exampleColors.map((name) => (
                    <div key={name} className="sw" style={{ background: COLOR_NAME_HEX[name] }} title={name} />
                  ))}
                </div>
              )}

              {typeof output.rationale === "string" && (
                <div className="rec-why">
                  <strong>Why this recommendation:</strong>
                  <p>{output.rationale}</p>
                </div>
              )}

              {Array.isArray(output.suggestions) && output.suggestions.length > 0 && (
                <>
                  <strong>Specific suggestions:</strong>
                  <ul>
                    {(output.suggestions as string[]).map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </>
              )}

              {Array.isArray(output.notes) && output.notes.length > 0 && (
                <>
                  <strong>Additional notes:</strong>
                  <ul>
                    {(output.notes as string[]).map((n) => (
                      <li key={n}>{n}</li>
                    ))}
                  </ul>
                </>
              )}

              <details className="why">
                <summary>
                  <Mark size={13} className="mark-icon" />
                  Why? (the measurements behind this)
                </summary>
                {rec.input_measurement_ids.map((variableId) => {
                  const anchorMap: Record<string, string> = {
                    "1.1_face_shape": "m-1-1",
                    "1.2_forehead_ratio": "m-1-2",
                    "1.3_jaw_shape": "m-1-3",
                    "1.4_cheekbone": "m-1-4",
                    "1.5_symmetry": "m-1-5",
                    "1.7_chin": "m-1-7",
                    "2.1_skin_tone": "m-2-1",
                    "2.2_acne": "m-2-2",
                    "2.3_hyperpigmentation": "m-2-3",
                    "2.4_redness": "m-2-4",
                    "2.5_skin_texture": "m-2-5",
                    "2.6_under_eye": "m-2-6",
                    "2.8_hair_color": "m-2-8",
                    "2.9_eye_color": "m-2-9",
                    "3.1_hair_density": "m-3-1",
                  };
                  const anchor = anchorMap[variableId];
                  const measurement = m.get(variableId);
                  return (
                    <div className="measurement-row" key={variableId}>
                      <span className="label">
                        {anchor ? <a href={`#${anchor}`}>{variableId}</a> : variableId}
                      </span>
                      <span className="value measurement">
                        {measurement ? JSON.stringify(measurement.display_value) : "internal, not displayed"}
                      </span>
                    </div>
                  );
                })}
              </details>
            </div>
          );
        })}
      </section>
    </div>
  );
}
