"""Named semantic points derived from MediaPipe Face Mesh's 468-point
topology.

CALIBRATION STATUS (visually verified — see the git history / CLAUDE.md
for the annotated-overlay method used): indices were plotted on real test
photos (data/test-photos/) with a script that draws the point + its
index number directly on the image, cross-referenced against MediaPipe's
own `FACE_LANDMARKS_FACE_OVAL` contour (the definitive face-silhouette
index set) to sanity-check placement. Findings:

- `FOREHEAD_TOP`, `CHIN`, `CHEEKBONE_LEFT/RIGHT`, `JAW_CORNER_LEFT/RIGHT`,
  and the eye/mouth/brow points all land where their names claim —
  confirmed correct, no change from the original best-effort guess.
- `TEMPLE_LEFT/RIGHT` were **wrong** and have been corrected (127/356 →
  21/251). The original indices sat almost exactly on top of
  `CHEEKBONE_LEFT/RIGHT` (both near the ear, at the head's widest point),
  so "forehead width" and "cheek width" were really measuring the same
  thing — confirmed numerically across 15 real photos: forehead_width was
  ~100-101% of cheek_width with the old indices vs. a consistent ~92-98%
  with the corrected ones, which matches expected anthropometry
  (bitemporal width < bizygomatic width). This directly explains why
  face_shape's classification skewed almost entirely to "heart" before
  this fix — see face_shape.py's calibration note for the follow-up
  finding on that.

Still open: `square`/`round` face_shape categories remain hard to reach
because jaw_width consistently runs ~75-85% of cheek/forehead width in
the test sample — not yet determined whether that's a real population
pattern (square/round jaws are less common than oval/heart/diamond) or a
sample artifact (n=15-30, one synthetic dataset). Not threshold-patched;
see face_shape.py.

`CHIN_LEFT/RIGHT` (added for SPEC 1.7 chin width) were picked by
numerically + visually comparing three candidates along the face-oval
contour between `JAW_CORNER` and `CHIN` (150/379, 149/378, 176/400) on a
real photo: 176/400 sits closest to `CHIN`'s own vertical height — the
others sit notably higher, closer to jaw-into-chin transition height
than true menton width. Verified on a bearded subject (beard partly
obscures the exact skin-point mapping) — revisit on a clean-shaven photo
if 1.7's width numbers look off.

`FOREHEAD_MID`/`CHEEK_LEFT/RIGHT`/`UNDER_EYE_LEFT/RIGHT` (added for
SPEC §2 skin analysis — see landmarks/extractor.py's skin-patch sampling
and mediapipe_points.SKIN_SAMPLE_INDICES) were chosen from several
candidates per region and visually verified by rendering all candidates
+ the already-trusted `CHEEKBONE_LEFT/RIGHT` as a left/right sanity
anchor on 3 real photos (one heavily styled/makeup, two clean frontals —
data/test-photos/aflw2000-3d-sample/). Candidates considered and
rejected: cheek 101 (too close to the under-eye sample point), 187/411
(too close to the mouth corner/nasolabial fold); under-eye 203 (too low,
reads as upper-cheek rather than infraorbital, not what SPEC 2.6 means);
forehead 9 (too close to the brow/glabella). The chosen set sits
consistently on open, unambiguous facial skin — away from eyes, nose,
mouth, and (on the two clean photos) hair — across all 3 test photos.
Not yet verified across a demographically varied or non-frontal sample;
same thin-n caveat as every other index in this file.

`IRIS_LEFT_CENTER`/`IRIS_RIGHT_CENTER` (468/473, added for SPEC §6.1 eye
color) and the hair-patch sampling point (extrapolated above
`FOREHEAD_MID` by a face-height fraction, computed in extractor.py since
it isn't a real landmark — no MediaPipe point exists on hair) were both
visually verified the same way, across 4 real photos spanning a very
full hairline, a high updo exposing forehead, a short fringe, and a
short/receding-looking hairline — the 0.14×face-height hair offset
landed cleanly in hair on all 4; 0.08 was borderline/on-the-hairline on
two of them. A genuinely receding hairline or male-pattern baldness at
the crown could still land this on forehead skin instead of hair — not
tested, flagged as a real limitation same as forehead_top's hairline
proxy.

"Left"/"right" below mean the subject's own anatomical left/right (as if
you were facing them), not raw image left/right.
"""

# Midline points
FOREHEAD_TOP = 10  # forehead skin near the hairline — proxy for "hairline";
# Face Mesh has no hair landmarks, so this consistently underestimates true
# hairline height. See forehead_ratio.py for how this is used.
NOSE_BRIDGE = 6  # bridge of the nose, between the eyes
NOSE_TIP = 1
CHIN = 152  # menton — lowest point of the chin

# Bilateral points
TEMPLE_LEFT = 21  # corrected from 127 — see CALIBRATION STATUS above
TEMPLE_RIGHT = 251  # corrected from 356
CHEEKBONE_LEFT = 234  # zygomatic arch
CHEEKBONE_RIGHT = 454
JAW_CORNER_LEFT = 172  # gonion
JAW_CORNER_RIGHT = 397
CHIN_LEFT = 176  # across the menton region, narrower than JAW_CORNER
CHIN_RIGHT = 400
EYE_OUTER_LEFT = 33
EYE_OUTER_RIGHT = 263
EYE_INNER_LEFT = 133
EYE_INNER_RIGHT = 362
MOUTH_CORNER_LEFT = 61
MOUTH_CORNER_RIGHT = 291
BROW_LEFT = 105  # mid-brow
BROW_RIGHT = 334

# Skin-patch sample anchors (SPEC §2) — see CALIBRATION STATUS above.
FOREHEAD_MID = 151
CHEEK_LEFT = 50
CHEEK_RIGHT = 280
UNDER_EYE_LEFT = 230
UNDER_EYE_RIGHT = 450

# Iris centers (SPEC §6.1 hair/eye color sampling) — MediaPipe's
# FaceLandmarker outputs 478 points total (468 base + 10 iris refinement
# points), standard topology: 468-472 left iris (468=center), 473-477
# right iris (473=center). Visually verified landing dead-center on the
# pupil/iris on the same 4 real photos used for the skin-patch points
# above (data/test-photos/aflw2000-3d-sample/) — see extractor.py for
# the (deliberately small) patch size used around these.
IRIS_LEFT_CENTER = 468
IRIS_RIGHT_CENTER = 473

# Names used for skin-patch sampling in extractor.py — "chin" reuses the
# existing CHIN point (already confirmed to sit on chin skin, not just the
# geometric boundary) rather than adding a redundant index.
SKIN_SAMPLE_INDICES: dict[str, int] = {
    "forehead": FOREHEAD_MID,
    "cheek_left": CHEEK_LEFT,
    "cheek_right": CHEEK_RIGHT,
    "under_eye_left": UNDER_EYE_LEFT,
    "under_eye_right": UNDER_EYE_RIGHT,
    "chin": CHIN,
}

NAMED_INDICES: dict[str, int] = {
    "forehead_top": FOREHEAD_TOP,
    "nose_bridge": NOSE_BRIDGE,
    "nose_tip": NOSE_TIP,
    "chin": CHIN,
    "temple_left": TEMPLE_LEFT,
    "temple_right": TEMPLE_RIGHT,
    "cheekbone_left": CHEEKBONE_LEFT,
    "cheekbone_right": CHEEKBONE_RIGHT,
    "jaw_corner_left": JAW_CORNER_LEFT,
    "jaw_corner_right": JAW_CORNER_RIGHT,
    "chin_left": CHIN_LEFT,
    "chin_right": CHIN_RIGHT,
    "eye_outer_left": EYE_OUTER_LEFT,
    "eye_outer_right": EYE_OUTER_RIGHT,
    "eye_inner_left": EYE_INNER_LEFT,
    "eye_inner_right": EYE_INNER_RIGHT,
    "mouth_corner_left": MOUTH_CORNER_LEFT,
    "mouth_corner_right": MOUTH_CORNER_RIGHT,
    "brow_left": BROW_LEFT,
    "brow_right": BROW_RIGHT,
}
