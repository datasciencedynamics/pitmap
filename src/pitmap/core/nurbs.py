"""Tensor-product NURBS surface over a regular control grid.

Implements the surface of Zelensky & Lysenko (2023), eqs. 10-11: a B-spline
surface whose control net is the regular interpolation grid, evaluated with
the truncated basis (only the ``order`` basis functions that are non-zero at a
parameter value) and an arbitrary parameter step, so the surface is smooth
even with few control points.
"""

from __future__ import annotations

from typing import Optional, Tuple

import numpy as np
from scipy.interpolate import BSpline

from pitmap.core.interpolation import NearestRegion, _check_query, _check_xy_z


def _clamped_knots(n_ctrl: int, order: int) -> np.ndarray:
    """Standard clamped knot vector T = (0,...,0, 1, 2, ..., tmax,...,tmax).

    ``order`` zeros, the integers up to ``tmax = n_ctrl - order + 1``, and
    ``order`` copies of ``tmax``; the paper's T = (0,0,0,0,1,2,3,4,5,5,5,5) for
    8 control points and m = 4.
    """
    if n_ctrl < order:
        raise ValueError(f"need at least {order} control points along each axis")
    tmax = n_ctrl - order + 1
    return np.concatenate([np.zeros(order), np.arange(1, tmax), np.full(order, tmax)])


def _basis(t: np.ndarray, knots: np.ndarray, order: int) -> np.ndarray:
    """Dense (len(t), n_ctrl) matrix of B-spline basis values N_{k,m}(t).

    scipy's design matrix is sparse with exactly ``order`` non-zeros per row,
    which is the truncated sum of eq. 9: only the basis functions whose
    support contains t take part.
    """
    tmax = knots[-1]
    t = np.clip(t, 0.0, tmax)
    # scipy treats the last knot as open on the right; nudge exact endpoint in
    t = np.where(t >= tmax, np.nextafter(tmax, 0.0), t)
    return BSpline.design_matrix(t, knots, order - 1).toarray()


class NURBSSurface:
    """NURBS surface with the interpolation grid as control net.

    ``fit(xy, z)`` first builds a regular grid of step ``grid_step`` over the
    survey points with ``base`` (any pitmap interpolator; nearest region by
    default so every node is covered) and uses the grid values as the control
    points. ``predict`` evaluates the smoothed surface at arbitrary locations;
    ``evaluate`` samples it on a parameter grid, which is how the original
    system draws it.

    Parameters
    ----------
    order
        Spline order m (degree m - 1). 4 is cubic, the paper's choice.
    grid_step
        Spacing of the control grid in the units of ``xy``.
    base
        Interpolator used to fill the control grid. Default ``NearestRegion()``.
    weights
        Optional (ny, nx) array of control-point weights w_ik. Equal weights
        give a plain B-spline; raising one weight pulls the surface toward
        that node, which the paper uses to model bench edges.
    """

    def __init__(
        self,
        order: int = 4,
        grid_step: float = 30.0,
        base=None,
        weights: Optional[np.ndarray] = None,
    ):
        if order < 2:
            raise ValueError("order must be at least 2")
        if grid_step <= 0:
            raise ValueError("grid_step must be positive")
        self.order = int(order)
        self.grid_step = float(grid_step)
        self.base = base
        self.weights = weights

    # -- control net -------------------------------------------------------
    def fit_grid(self, x_axis, y_axis, z_grid, weights=None) -> "NURBSSurface":
        """Use an existing regular grid as the control net.

        ``z_grid`` has shape (len(y_axis), len(x_axis)) like ``numpy.meshgrid``
        output. NaN nodes are filled from their nearest finite node.
        """
        x_axis = np.asarray(x_axis, dtype=float)
        y_axis = np.asarray(y_axis, dtype=float)
        z_grid = np.array(z_grid, dtype=float)
        if z_grid.shape != (y_axis.size, x_axis.size):
            raise ValueError("z_grid must have shape (len(y_axis), len(x_axis))")
        if np.isnan(z_grid).any():
            gx, gy = np.meshgrid(x_axis, y_axis)
            ok = ~np.isnan(z_grid)
            filler = NearestRegion().fit(np.column_stack([gx[ok], gy[ok]]), z_grid[ok])
            z_grid[~ok] = filler.predict(np.column_stack([gx[~ok], gy[~ok]]))
        w = (
            np.ones_like(z_grid)
            if weights is None
            else np.asarray(weights, dtype=float)
        )
        if w.shape != z_grid.shape or (w <= 0).any():
            raise ValueError("weights must be positive and match z_grid")
        self.x_axis_, self.y_axis_, self.ctrl_, self.w_ = x_axis, y_axis, z_grid, w
        self._ku = _clamped_knots(x_axis.size, self.order)
        self._kv = _clamped_knots(y_axis.size, self.order)
        return self

    def fit(self, xy, z) -> "NURBSSurface":
        xy, z = _check_xy_z(xy, z)
        base = self.base if self.base is not None else NearestRegion()
        base.fit(xy, z)
        lo, hi = xy.min(axis=0), xy.max(axis=0)
        x_axis = np.arange(lo[0], hi[0] + self.grid_step, self.grid_step)
        y_axis = np.arange(lo[1], hi[1] + self.grid_step, self.grid_step)
        gx, gy = np.meshgrid(x_axis, y_axis)
        z_grid = base.predict(np.column_stack([gx.ravel(), gy.ravel()])).reshape(
            gx.shape
        )
        return self.fit_grid(x_axis, y_axis, z_grid, self.weights)

    # -- evaluation --------------------------------------------------------
    def _coord_of_param(
        self, t: np.ndarray, axis: np.ndarray, knots: np.ndarray
    ) -> np.ndarray:
        """x(t) = sum_k N_k(t) x_k: the surface's own coordinate along one axis."""
        return _basis(t, knots, self.order) @ axis

    def _param(self, x: np.ndarray, axis: np.ndarray, knots: np.ndarray) -> np.ndarray:
        """Invert x(t) by table lookup (x(t) is monotone for a sorted axis).

        With non-uniform weights the true x depends weakly on both parameters;
        the unit-weight inverse is used, which is exact for plain B-splines.
        """
        t = np.linspace(0.0, knots[-1], 100 * axis.size + 1)
        return np.interp(x, self._coord_of_param(t, axis, knots), t)

    def _eval_uv(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        Nu = _basis(u, self._ku, self.order)  # (q, nx)
        Nv = _basis(v, self._kv, self.order)  # (q, ny)
        wp = self.w_ * self.ctrl_  # (ny, nx)
        num = np.einsum("qj,jk,qk->q", Nv, wp, Nu)
        den = np.einsum("qj,jk,qk->q", Nv, self.w_, Nu)
        return num / den

    def predict(self, xy) -> np.ndarray:
        if not hasattr(self, "ctrl_"):
            raise RuntimeError("call fit() or fit_grid() before predict()")
        xy = _check_query(xy)
        u = self._param(xy[:, 0], self.x_axis_, self._ku)
        v = self._param(xy[:, 1], self.y_axis_, self._kv)
        return self._eval_uv(u, v)

    def evaluate(self, step: float = 0.1) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Sample the surface on a parameter grid with the given step.

        Returns (X, Y, Z) 2-D arrays. ``step`` is in parameter units, so 0.1
        gives ten samples per control-grid cell, the paper's example.

        The returned X and Y are not evenly spaced (samples bunch up near the
        edges of the control net), so do not pass this Z to ``prism_volume``
        or ``cut_fill``. Use ``grid`` for volumes.
        """
        u = np.arange(0.0, self._ku[-1] + step / 2, step)
        v = np.arange(0.0, self._kv[-1] + step / 2, step)
        U, V = np.meshgrid(u, v)
        Z = self._eval_uv(U.ravel(), V.ravel()).reshape(U.shape)
        X = self._coord_of_param(u, self.x_axis_, self._ku)[None, :].repeat(v.size, 0)
        Y = self._coord_of_param(v, self.y_axis_, self._kv)[:, None].repeat(u.size, 1)
        return X, Y, Z

    def grid(self, step: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Sample the surface on an evenly spaced x, y grid.

        ``step`` is in the units of ``xy`` and covers the extent of the control
        net. Returns (X, Y, Z) 2-D arrays shaped like ``numpy.meshgrid``
        output; Z can go straight into ``prism_volume(Z, ..., step=step)``.
        """
        if not hasattr(self, "ctrl_"):
            raise RuntimeError("call fit() or fit_grid() before grid()")
        if step <= 0:
            raise ValueError("step must be positive")
        x = np.arange(self.x_axis_[0], self.x_axis_[-1] + step / 2, step)
        y = np.arange(self.y_axis_[0], self.y_axis_[-1] + step / 2, step)
        X, Y = np.meshgrid(x, y)
        Z = self.predict(np.column_stack([X.ravel(), Y.ravel()])).reshape(X.shape)
        return X, Y, Z
