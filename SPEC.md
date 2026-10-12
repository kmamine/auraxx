# SPEC.md — Feature & Analysis Variable Specification

Every variable below follows the same template:

- **Definition** — what it is, in plain terms
- **Computation** — how it's derived from the input photo(s)
- **Output** — what's shown to the user (always paired with a recommendation)
- **Recommendation mapping** — example outputs the variable feeds

General pipeline assumption: a face-landmark model (e.g., MediaPipe Face
Mesh, dlib 68/81-point, or a custom-trained landmarker) extracts a set of 2D
(or 3D, if depth/multiple angles are captured) keypoints per photo. All ratio
and distance variables below are computed from these keypoints. Photos should
include a neutral-expression frontal shot at minimum; profile shots improve
accuracy for projection/angle-dependent variables but most of what's in scope
here only needs frontal.

---

## 1. Face Shape & Structural Inputs

### 1.1 Face Shape Classification
- **Definition:** Overall face outline category (oval, round, square,
  heart, diamond, oblong, triangle).
- **Computation:** Measure forehead width (temple-to-temple), cheekbone
  width (zygomatic points), jaw width (gonion-to-gonion), and face length
  (hairline-to-chin midpoints). Compute ratios between these four values;
  classify via rule-based thresholds or a trained classifier (e.g., small
  CNN or gradient-boosted model on the ratio vector, trained on a labeled
  dataset).
- **Output:** Single categorical label + short description.
- **Recommendation mapping:** Drives hairstyle volume placement, beard
  shape, and glasses frame shape recommendations (see 4.1, 5.1).

### 1.2 Forehead Height Ratio
- **Definition:** Forehead height relative to total face height.
- **Computation:** Distance from brow line to hairline, divided by total
  face length (hairline to chin). Threshold bands (e.g., <0.30 = short,
  0.30–0.38 = average, >0.38 = tall) — bands tunable per demographic
  calibration data.
- **Output:** Category (short/average/tall) + bangs suitability note.
- **Recommendation mapping:** Tall forehead → bangs/fringe suitable, options
  for style. Short forehead → bangs discouraged, volume-at-crown styles
  suggested instead.

### 1.3 Jaw Shape Classification
- **Definition:** Jaw outline category (round, square/angular, tapered,
  pointed).
- **Computation:** Angle and curvature analysis along the jawline landmark
  chain (gonion to menton to gonion); classify via curvature/angle
  thresholds or trained classifier.
- **Output:** Category label.
- **Recommendation mapping:** Round jaw → beard shaping to add angularity
  (squared-off, sharper cheek line). Square/angular jaw → closer shave or
  rounded beard line to soften, per client preference for softened vs.
  emphasized look.

### 1.4 Cheekbone Prominence & Position
- **Definition:** How prominent cheekbones are and their vertical
  placement on the face.
- **Computation:** Distance from zygomatic landmark to a reference facial
  plane (using shading/depth cues from a single 2D photo as a proxy, or true
  3D if multiple angles are available); vertical position relative to
  eye-to-chin distance.
- **Output:** Descriptive category (e.g., "high and prominent," "subtle").
- **Recommendation mapping:** Feeds contouring/highlighting placement for
  makeup recommendations, and hairstyle volume/part placement.

### 1.5 Facial Symmetry (internal use only)
- **Definition:** Degree of left/right landmark mirror-symmetry.
- **Computation:** Mirror the landmark set across the vertical midline and
  compute average landmark displacement between original and mirrored set,
  normalized by face width.
- **Output:** **Not displayed as a raw percentage.** Bucketed into a
  qualitative band (low / moderate / high asymmetry) shown alongside the
  recommendation. Used to decide (a) whether a symmetrical part/cut or an
  asymmetric style is recommended, and (b) how much a client needs to
  actively manage camera angle in photos.
- **Recommendation mapping:** Higher asymmetry band → recommend a side
  part or asymmetric cut/beard styling that works with the natural
  asymmetry, plus explicit guidance to consistently favor a specific
  side/angle in photos (useful for social media, professional headshots).
  Lower asymmetry band → note that camera angle matters less; either
  style works and angle can be chosen for other reasons.

### 1.6 Ear Shape & Size
- **Definition:** Ear outline (round, oval, elongated) and relative size.
- **Computation:** Landmark detection on the visible ear region (helix,
  lobe, tragus points where visible); classify shape via geometric ratios
  (height/width) and lobe attachment (attached vs. free) via curvature at
  the lobe-jaw junction.
- **Output:** Category label.
- **Recommendation mapping:** Earring shape/size recommendations (e.g.,
  studs vs. drops for different lobe types), and hair-styling near the ear
  (fade height, whether hair covers or exposes the ear, side-part
  treatment).

### 1.7 Chin Projection & Width
- **Definition:** How far the chin projects and its width, as an input
  alongside jaw shape (1.3).
- **Computation:** Chin width from landmark distance across the menton
  region; projection estimated from profile photo if available, or
  approximated from frontal shading/contour cues.
- **Output:** Category label (used alongside 1.3, not standalone).
- **Recommendation mapping:** Refines beard fullness recommendation — e.g.,
  weaker chin projection → fuller beard at the chin to add visual
  projection; strong projection → more trimmed/defined options both work.

### 1.8 Nose Profile Classification
- **Definition:** General nose profile category (straight, curved bridge,
  etc.) based on bridge/tip angle.
- **Computation:** Angle between forehead-bridge landmarks and
  bridge-tip landmarks (approximating nasofrontal/nasolabial angle) from a
  profile or 3/4 photo; bucket into broad categories.
- **Output:** Category label.
- **Recommendation mapping:** Makeup contouring guidance — highlight/shadow
  placement along the bridge and tip to visually adjust perceived nose
  shape, a standard contouring technique.

---

## 2. Skin Analysis (dermatology-adjacent, descriptive framing)

### 2.1 Skin Tone & Undertone
- **Definition:** Overall lightness/darkness and warm/cool/neutral
  undertone.
- **Computation:** Sample skin-only pixel regions (cheeks, forehead) after
  masking out hair/eyes/lips; convert to a perceptually uniform color space
  (e.g., CIELAB); classify tone via L* value bands and undertone via a*/b*
  balance (positive a*/b* skew → warm, balanced/cool skew → cool, near-zero →
  neutral). Lighting normalization (white balance correction against a
  reference or the sclera/teeth as neutral anchors) is required for
  accuracy.
- **Output:** Tone category + undertone category.
- **Recommendation mapping:** Drives clothing color palette and makeup
  (foundation shade, complementary color) recommendations.

### 2.2 Acne / Blemishes
- **Definition:** Visible active breakouts, blackheads.
- **Computation:** Texture/color anomaly detection (e.g., blob detection on
  redness/inflammation channels, or a trained segmentation model
  distinguishing lesion regions from normal skin).
- **Output:** Descriptive severity band (mild/moderate/notable) + region map.
- **Recommendation mapping:** Skincare routine suggestions (cleansers,
  non-comedogenic products); standing note to see a dermatologist for
  moderate/notable findings — this is never framed as a diagnosis.

### 2.3 Hyperpigmentation / Dark Spots
- **Definition:** Areas darker than the person's baseline tone.
- **Computation:** Local deviation in L* value vs. the median skin tone
  sampled elsewhere on the face; cluster contiguous deviant regions.
- **Output:** Presence/severity + location.
- **Recommendation mapping:** Product suggestions (brightening
  ingredients), sun-protection guidance, makeup coverage tips.

### 2.4 Redness
- **Definition:** Pink/red tone from irritation or vascularity.
- **Computation:** a* channel elevation in CIELAB relative to baseline
  facial tone.
- **Output:** Presence/severity + region.
- **Recommendation mapping:** Color-correcting makeup (green-based
  corrector), soothing skincare ingredients, dermatologist referral note if
  severe/persistent.

### 2.5 Skin Texture / Smoothness / Pore Visibility
- **Definition:** Surface roughness and pore prominence.
- **Computation:** High-frequency texture analysis (e.g., local binary
  patterns or a frequency-domain filter) on a normalized-lighting close-up
  region.
- **Output:** Descriptive category.
- **Recommendation mapping:** Skincare routine (exfoliation, pore-minimizing
  products), makeup finish recommendations (matte vs. dewy).

### 2.6 Under-Eye Condition (dark circles, puffiness)
- **Definition:** Discoloration or swelling in the infraorbital region.
- **Computation:** L*/a* deviation in the under-eye region vs. surrounding
  cheek tone (darkness), plus contour/shadow analysis for puffiness
  (bulge detection via landmark curvature under the eye).
- **Output:** Descriptive category.
- **Recommendation mapping:** Concealer shade/technique guidance, skincare
  (eye cream ingredients), general lifestyle note (sleep, hydration) — kept
  general, not medical.

---

## 3. Hair

### 3.1 Hair Density / Type (as visible in photo)
- **Definition:** Apparent hair thickness and curl pattern.
- **Computation:** Texture/edge-density analysis over the hair region mask;
  curl classification via a trained model on hair-region crops.
- **Output:** Descriptive category.
- **Recommendation mapping:** Feeds haircut recommendations compatible with
  density/texture (e.g., layering suggestions for fine hair, volume
  management for thick/curly hair).

---

## 4. Beard & Jaw-Adjacent Recommendations

### 4.1 Beard Shape Recommendation Engine
- **Inputs:** Jaw shape (1.3), face shape (1.1), facial symmetry (1.5),
  hair density (3.1).
- **Output:** A specific beard shape/length recommendation with a short
  rationale referencing the inputs (e.g., "Your jawline reads as rounded —
  a beard tapered to a defined point along the chin will add length and
  angularity").

---

## 5. Glasses & Accessories

### 5.1 Glasses Frame Shape Recommendation
- **Inputs:** Face shape (1.1), forehead height (1.2), cheekbone prominence
  (1.4).
- **Computation:** Rule-based mapping (e.g., angular face → rounder frames
  for contrast; round face → angular frames for contrast), consistent with
  standard opticians'/stylists' guidance.
- **Output:** 2–3 recommended frame shapes with rationale.

---

## 6. Color & Wardrobe

### 6.1 Seasonal Color Palette
- **Inputs:** Skin tone/undertone (2.1), hair color (sampled similarly to
  skin tone via masked region), eye color (sampled from iris region).
- **Computation:** Classify into a standard seasonal color analysis bucket
  (e.g., the widely used 12-season or 4-season system) via rule-based
  matching on the combined tone/undertone/contrast profile.
- **Output:** Palette category + example colors.
- **Recommendation mapping:** Clothing color recommendations, makeup color
  recommendations.

### 6.1a Feature Distinctiveness & Attention Level (reframed from "Facial Averageness"/"Attractiveness")
- **Definition:** How much visual attention a client's current combination
  of features, coloring, and styling choices draws — used only to inform
  a blend-in vs. stand-out styling choice, not to grade the face. Covers
  both wanting to be memorable (networking, auditions) and wanting to
  reduce unwanted attention (street harassment, unwanted scrutiny,
  general comfort/safety preference).
- **Computation:** Distance of the client's normalized landmark ratio
  vector from a demographic-matched reference mean, plus contrast/boldness
  of current styling choices (color contrast, fit, makeup intensity),
  expressed as a relative internal value (not shown to the user as a
  number).
- **Output:** **Not displayed as a score.** Surfaces only as part of a
  styling choice the client actively picks: "want to draw more attention,
  less attention, or keep things as-is?" — the computed distinctiveness
  informs which specific pieces achieve whichever the client chooses.
- **Recommendation mapping:**
  - *Stand out* (networking, auditions): bolder colors/silhouettes,
    makeup that plays up distinctive features.
  - *Blend in* (safety/comfort, reducing unwanted attention): muted,
    lower-contrast colors, looser/less fitted silhouettes, minimal
    makeup, hairstyles that draw less focus.
  The system never asserts which direction a client should want — this
  is always the client's own stated goal, including a safety-motivated
  one.

### 6.1b Expression & First-Impression Coaching (reframed from "First Impression")
- **Definition:** How a client's *resting expression and smile* in a photo
  read to viewers — this is about controllable, momentary expression, not
  fixed bone structure.
- **Computation:** Detect brow position (furrowed vs. neutral) and mouth
  corner angle in the submitted photo(s) via landmark analysis; flag if
  resting expression reads as tense/frowning or if the smile is closed/
  asymmetric.
- **Output:** Descriptive coaching note (e.g., "brow reads slightly
  furrowed in this shot — a more relaxed brow and slight mouth-corner
  lift often reads as more approachable in headshots").
- **Recommendation mapping:** Photo/headshot coaching tips only (relax
  brow, smile calibration, chin angle relative to camera) — not a
  structural score, and not applied to anything other than photo
  guidance.

### 6.2 Gendered Styling Tendency
- **Definition:** Where a client's features currently read on a
  soft/rounded ↔ structured/angular presentation spectrum — used both to
  inform styling suggestions and, on request, to help a client shift their
  overall presentation toward a goal (professional blending, dating/
  self-presentation goals, gender-presentation exploration for queer
  clients, etc.).
- **Computation:** Derived from face shape (1.1), jaw shape (1.3), cheekbone
  prominence (1.4), and (optionally) hair/grooming choices already in
  place, as a weighted input vector.
- **Output:** Displayed as a **qualitative band**, not a numeric score —
  e.g., "currently reads as balanced," "leans moderately structured/
  masculine," "leans strongly soft/feminine." No 1–10 or percentage grade.
  Always paired with a client-selected goal (shift toward X, stay as-is,
  emphasize current presentation) rather than an unprompted verdict.
- **Recommendation mapping:** Hair length/texture, beard presence/style,
  clothing silhouette and color, and grooming choices (e.g., brow
  shaping) that move presentation toward the client's stated goal, or
  reinforce current presentation if that's what's wanted.

### 6.3 Age-Appropriate Styling Bracket
- **Definition:** A styling-era bracket based on perceived age range, used
  to keep clothing/hair suggestions era-appropriate — not a "youthfulness
  score."
- **Computation:** Age-bracket estimation via a standard age-estimation
  model, bucketed into finer bands (e.g., 18–23, 23–27, 27–33, 33–38,
  38–45, 45–55, 55+) — fine enough to be useful for styling purposes,
  without presenting a single precise age figure.
- **Output:** Bracket used to filter/prioritize suggested styles; not
  displayed as a single "you look X years old" number.
- **Recommendation mapping:** Adjusts clothing style suggestions (e.g.,
  classic tailoring vs. trend-forward pieces) toward what fits the
  bracket, with the professional-context use case (avoiding being read as
  too junior or being aged out of consideration) explicitly supported.

---


Note: ear shape/size, chin projection, nose profile angle, feature
distinctiveness, and expression/first-impression coaching are now **in
scope** (see 1.6, 1.7, 1.8, 6.1a, 6.1b) — each maps to a concrete
recommendation without requiring a displayed evaluative score. 

What remains include is narrower: displaying a bare evaluative grade of an
attractiveness-adjacent trait.

| Variable | explanation |
|---|---|
| Facial Masculinity/Femininity **as a displayed numeric score** | The styling use case only needs a direction (masc-leaning/fem-leaning),  a number adds a graded judgment to the recommendation |
| Perceived Youthfulness **as an exact age/headline score** | Styling use case (professional age-appropriate presentation)  an exact number |
| Facial Attractiveness  | feature served by skin, symmetry-informed angle choice, color palette, grooming, and expression coaching, and other numbers combined |
| Symmetry **displayed as a percentage/grade** |  the percentage itself is needed to act on it |

---

## Non-negotiable platform constraints (from CLAUDE.md, restated here for spec traceability)

- 18+ age gate on all analysis features.
- Skin findings use descriptive, non-diagnostic language, with a standing
  dermatologist-referral note for anything moderate/severe or persistent.
- All recommendation rationale is visible/traceable to the underlying
  measurement (no "trust us" black-box outputs).