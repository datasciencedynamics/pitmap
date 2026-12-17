Changelog
=========

0.0.0a8
-------

- ``NURBSSurface.grid(step)``: the surface on an evenly spaced x, y grid, ready for ``prism_volume`` and ``cut_fill``. ``evaluate`` is documented as unsuitable for volumes.
- ``NURBSSurface`` rejects a ``grid_step`` of zero or less.
- ``PolynomialSurface.predict`` before ``fit`` raises ``RuntimeError``, like the other interpolators.
- ``SectorIDW`` no longer warns when a node sits exactly on a survey point.
- ``pitmap.__version__`` is read from the installed package.
- Removed the unused ``kernel``, ``nurbs`` and ``data`` install extras.

0.0.0a7
-------

- ``NURBSSurface``: tensor-product NURBS with the interpolation grid as control net, truncated-basis evaluation, per-node weights (2023 paper).
- ``prism_volume`` and ``cut_fill``.
- SciPy floor raised to 1.8.

0.0.0a6
-------

- ``SectorIDW.predict`` vectorised (4-10x faster, identical results).

0.0.0a5
-------

- ``PolynomialSurface`` with the 2025 adequacy indicators and ``select_degree``.
- ``autocorrelation``, ``lag1_autocorrelation`` and ``critical_radius``.
- ``pitmap.synthetic`` terraced-pit generator; example notebooks.
- License metadata in table form so Python 3.8 installs work.

0.0.0a4
-------

- ``src/`` layout; minimum Python lowered to 3.8.
- Documentation at https://datasciencedynamics.com/pitmap/; acknowledgements and ``CITATION.cff``.

0.0.0a3
-------

- Same content as a2 (tagged by mistake).

0.0.0a2
-------

- Published through GitHub Actions trusted publishing from ``datasciencedynamics/pitmap``.
- SPDX license metadata.

0.0.0a1
-------

- First release: ``NearestRegion`` and ``SectorIDW`` interpolators.
