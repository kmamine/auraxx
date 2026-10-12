"""Importing this package registers every Layer B recommendation module
(SPEC.md sections 4-6) into services.pipeline.engine.registry.

Layer B modules must only declare Layer A measurement ids (or
`client_preference:<key>`) in `requires` — never raw landmarks/photos
directly — so composite rules stay unit-testable against synthetic
measurement inputs, independent of the CV pipeline.
"""

from . import (  # noqa: F401  (imported for registration side-effects)
    beard,
    color_palette,
    feature_distinctiveness,
    gendered_styling,
    glasses,
    skincare,
)
