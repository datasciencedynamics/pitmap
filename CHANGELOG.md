# Changelog

## 0.0.0a8 (2026-12-17)

- `NURBSSurface.grid(step)` samples the surface on an evenly spaced x, y grid,
  ready for `prism_volume` and `cut_fill`. `evaluate()` now documents that its
  cells are uneven and should not be used for volumes.
- `NURBSSurface` rejects a `grid_step` of zero or less.
- `PolynomialSurface.predict()` before `fit()` raises `RuntimeError`, like the
  other interpolators.
- `SectorIDW` no longer emits a divide warning when a query node sits exactly
  on a survey point.
- `pitmap.__version__` is read from the installed package metadata.
- Removed the unused `kernel`, `nurbs` and `data` extras.
- README: volume workflow example; repository layout matches the repo.
- CI checks formatting with black.

## 0.0.0a7 (2026-12-01)

- `NURBSSurface` (Zelensky & Lysenko, 2023) and `prism_volume` / `cut_fill`.

## 0.0.0a6 and earlier (November 2026)

- `NearestRegion`, `SectorIDW` (vectorised), `PolynomialSurface` with
  `select_degree`, `autocorrelation`, `lag1_autocorrelation`,
  `critical_radius`, and the synthetic terraced pit.
