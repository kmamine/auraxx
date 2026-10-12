"""Importing this package registers every Layer A measurement module
into services.pipeline.engine.registry. Layer A = "requires only
LANDMARK_SET_INPUT (+ optionally client_preference), never another
node" — the registry's actually-enforced rule — not a strict SPEC
section-number boundary; most of these are §1-3, but §2's skin modules,
§6.1's hair/eye-color sampling modules, and 6.1b's expression coaching
all fit this same "pure landmark-geometry classifier" shape and live
here too, each noting its own SPEC section in its own docstring.

Add a new SPEC variable by adding one module here with an `@registry.register`
call — the DAG orchestrator and traceability plumbing don't change.
"""

from . import (  # noqa: F401  (imported for registration side-effects)
    acne,
    age_bracket,
    cheekbone,
    chin,
    ear_shape,
    expression_coaching,
    eye_color,
    face_shape,
    forehead_ratio,
    hair_color,
    hair_density,
    hyperpigmentation,
    jaw_shape,
    nose_profile,
    redness,
    skin_texture,
    skin_tone,
    symmetry,
    under_eye,
)
