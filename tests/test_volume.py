import numpy as np
import pytest

from pitmap import cut_fill, prism_volume


def test_flat_slab():
    z = np.full((4, 5), 2.0)
    assert prism_volume(z, 0.0, step=10.0) == pytest.approx(20 * 100 * 2.0)


def test_between_two_surfaces_and_nan_skipped():
    top = np.array([[3.0, 3.0], [3.0, np.nan]])
    bottom = np.ones((2, 2))
    assert prism_volume(top, bottom, step=2.0) == pytest.approx(3 * 4 * 2.0)


def test_cut_fill_split():
    design = np.zeros((2, 2))
    existing = np.array([[1.0, -2.0], [0.0, 3.0]])
    cut, fill = cut_fill(design, existing, step=1.0)
    assert cut == pytest.approx(4.0) and fill == pytest.approx(2.0)
    assert prism_volume(existing, design) == pytest.approx(cut - fill)
