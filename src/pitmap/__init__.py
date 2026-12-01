"""pitmap: surface construction from scattered survey points."""

from pitmap.core.interpolation import NearestRegion, SectorIDW
from pitmap.core.nurbs import NURBSSurface
from pitmap.core.polynomial import PolynomialSurface, select_degree
from pitmap.core.variability import (
    autocorrelation,
    critical_radius,
    lag1_autocorrelation,
)
from pitmap.core.volume import cut_fill, prism_volume

__all__ = [
    "NearestRegion",
    "SectorIDW",
    "PolynomialSurface",
    "NURBSSurface",
    "select_degree",
    "autocorrelation",
    "lag1_autocorrelation",
    "critical_radius",
    "prism_volume",
    "cut_fill",
]
__version__ = "0.0.0a7"
