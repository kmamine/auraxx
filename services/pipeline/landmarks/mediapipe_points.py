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
