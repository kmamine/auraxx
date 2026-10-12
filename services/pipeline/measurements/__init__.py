"""Importing this package registers every Layer A measurement module
(SPEC.md sections 1-3) into services.pipeline.engine.registry.

Add a new SPEC variable by adding one module here with an `@registry.register`
call — the DAG orchestrator and traceability plumbing don't change.
"""

from . import (  # noqa: F401  (imported for registration side-effects)
    acne,
    cheekbone,
    chin,
    ear_shape,
    face_shape,
    forehead_ratio,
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
