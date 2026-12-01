"""Volumes from gridded surfaces by unit prisms (Zelensky & Lysenko, 2023)."""

from __future__ import annotations

from typing import Tuple

import numpy as np


def prism_volume(z_top, z_bottom=0.0, step: float = 1.0) -> float:
    """Volume between two gridded surfaces, V = step**2 * sum(z_top - z_bottom).

    Each grid node carries a square prism of side ``step`` centred on it, so the
    volume is the grid cell area times the summed height difference. Nodes
    where either surface is NaN are skipped. ``z_bottom`` may be a scalar
    datum (for example the pit floor elevation) or an array like ``z_top``.
    """
    top = np.asarray(z_top, dtype=float)
    bottom = np.broadcast_to(np.asarray(z_bottom, dtype=float), top.shape)
    h = top - bottom
    return float(step * step * np.nansum(h))


def cut_fill(z_design, z_existing, step: float = 1.0) -> Tuple[float, float]:
    """Cut and fill volumes between a design surface and the existing ground.

    Returns ``(cut, fill)``, both positive: cut where the existing surface is
    above the design, fill where it is below.
    """
    design = np.asarray(z_design, dtype=float)
    existing = np.asarray(z_existing, dtype=float)
    h = existing - design
    cut = float(step * step * np.nansum(np.where(h > 0, h, 0.0)))
    fill = float(step * step * np.nansum(np.where(h < 0, -h, 0.0)))
    return cut, fill
