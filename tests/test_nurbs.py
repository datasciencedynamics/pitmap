import numpy as np
import pytest

from pitmap import NURBSSurface, SectorIDW
from pitmap.core.nurbs import _basis, _clamped_knots
from pitmap.synthetic import grid, sample_survey_points, true_surface


def test_paper_knot_vector():
    # 8 control points, cubic (m = 4): T = (0,0,0,0,1,2,3,4,5,5,5,5)
    assert _clamped_knots(8, 4).tolist() == [0, 0, 0, 0, 1, 2, 3, 4, 5, 5, 5, 5]


def test_truncated_basis_has_order_nonzeros_and_sums_to_one():
    knots = _clamped_knots(8, 4)
    N = _basis(np.array([1.7, 0.0, 4.9]), knots, 4)
    assert N.shape == (3, 8)
    assert np.all((N > 0).sum(axis=1) <= 4)
    assert (N[0] > 0).sum() == 4
    assert np.allclose(N.sum(axis=1), 1.0)
    # t = 1.7 uses N1..N4 exactly as in the paper (int(t) = 1)
    assert np.flatnonzero(N[0]).tolist() == [1, 2, 3, 4]


def test_plane_is_reproduced_exactly():
    # a B-spline surface reproduces a linear control net exactly
    x = np.arange(0, 100, 10.0)
    y = np.arange(0, 60, 10.0)
    gx, gy = np.meshgrid(x, y)
    z = 2.0 + 0.1 * gx - 0.05 * gy
    m = NURBSSurface(order=4).fit_grid(x, y, z)
    q = np.array([[33.3, 12.1], [0.0, 0.0], [90.0, 50.0], [71.0, 44.0]])
    assert np.allclose(m.predict(q), 2.0 + 0.1 * q[:, 0] - 0.05 * q[:, 1], atol=1e-4)


def test_heavier_weight_pulls_surface_toward_node():
    x = np.arange(0, 80, 10.0)
    y = np.arange(0, 80, 10.0)
    z = np.zeros((8, 8))
    z[4, 4] = 10.0
    flat = NURBSSurface(order=4).fit_grid(x, y, z).predict([[40.0, 40.0]])[0]
    w = np.ones_like(z)
    w[4, 4] = 20.0
    pulled = (
        NURBSSurface(order=4).fit_grid(x, y, z, weights=w).predict([[40.0, 40.0]])[0]
    )
    assert pulled > flat


def test_fit_from_survey_points_smooths_sector_idw():
    xy, z = sample_survey_points(300, seed=2)
    _, _, nodes = grid(30.0)
    zt = true_surface(nodes[:, 0], nodes[:, 1])
    base = SectorIDW(radius=250.0)
    m = NURBSSurface(order=4, grid_step=30.0, base=base).fit(xy, z)
    pred = m.predict(nodes)
    assert np.isfinite(pred).all()
    rmse = np.sqrt(np.mean((pred - zt) ** 2))
    assert rmse < 15.0


def test_evaluate_shape():
    x = np.arange(0, 80, 10.0)
    y = np.arange(0, 50, 10.0)
    m = NURBSSurface(order=3).fit_grid(x, y, np.zeros((5, 8)))
    X, Y, Z = m.evaluate(step=0.5)
    assert X.shape == Y.shape == Z.shape
    assert np.allclose(Z, 0.0)


def test_too_few_control_points():
    with pytest.raises(ValueError):
        NURBSSurface(order=4).fit_grid(np.arange(3.0), np.arange(5.0), np.zeros((5, 3)))


def test_grid_is_evenly_spaced_and_matches_predict():
    xy, z = sample_survey_points(300, seed=1)
    m = NURBSSurface(grid_step=50.0).fit(xy, z)
    X, Y, Z = m.grid(step=10.0)
    assert np.allclose(np.diff(X[0]), 10.0) and np.allclose(np.diff(Y[:, 0]), 10.0)
    assert np.allclose(Z[3, 4], m.predict(np.array([[X[3, 4], Y[3, 4]]]))[0])


def test_rejects_bad_steps():
    with pytest.raises(ValueError):
        NURBSSurface(grid_step=0.0)
    xy, z = sample_survey_points(100, seed=2)
    m = NURBSSurface(grid_step=100.0).fit(xy, z)
    with pytest.raises(ValueError):
        m.grid(step=-1.0)


def test_grid_before_fit_raises():
    with pytest.raises(RuntimeError):
        NURBSSurface().grid(step=10.0)
