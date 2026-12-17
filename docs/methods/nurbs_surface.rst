NURBS surface
=============

The original system draws its surfaces as NURBS (non-uniform rational
B-splines) whose control net is the regular interpolation grid: any of the
other methods fills the grid, and the spline smooths it (Zelensky and Lysenko,
2023). ``pitmap`` does the same: ``NURBSSurface.fit`` builds the grid with a
base interpolator, then ``predict`` and ``evaluate`` give the spline surface.

Basis and knot vector
---------------------

With :math:`L + 1` control points along an axis and spline order :math:`m`
(degree :math:`m - 1`), the standard clamped knot vector is :math:`m` zeros,
the integers :math:`1 \dots t_{max} - 1`, and :math:`m` copies of
:math:`t_{max} = L - m + 2`. For eight control points and cubic splines:

.. math::

   T = (0, 0, 0, 0, 1, 2, 3, 4, 5, 5, 5, 5)

A curve is the weighted sum of control points under the basis functions
:math:`N_{k,m}(t)` (the paper's eq. 8):

.. math::

   P(t) = \frac{\sum_{k=0}^{L} P_k\, w_k\, N_{k,m}(t)}{\sum_{k=0}^{L} w_k\, N_{k,m}(t)}

The paper makes two changes. The parameter :math:`t` is stepped at an
arbitrary resolution (0.1 rather than 1), which makes the curve smooth with
few control points; and since only :math:`m` basis functions are non-zero at
any :math:`t`, the sums run over :math:`k = \lfloor t \rfloor \dots
\lfloor t \rfloor + m` only (eq. 9). ``pitmap`` evaluates the basis through
SciPy's sparse design matrix, which is exactly that truncated sum.

The surface is the tensor product (eqs. 10-11):

.. math::

   P(u, v) = \frac{\sum_i \sum_k w_{ik}\, P_{ik}\, N_{i,m}(u)\, N_{k,n}(v)}
                  {\sum_i \sum_k w_{ik}\, N_{i,m}(u)\, N_{k,n}(v)}

with one knot vector per axis.

Weights
-------

Equal weights give a plain B-spline. Raising the weight of one control node
pulls the surface toward it, which the paper uses to model bench edges and
the pit itself. Pass a ``(ny, nx)`` array of positive weights.

.. code-block:: python

   from pitmap import NURBSSurface, SectorIDW

   # fill a 30 m grid with sector IDW, then smooth it
   model = NURBSSurface(order=4, grid_step=30, base=SectorIDW(radius=250)).fit(xy, z)
   z_hat = model.predict(grid_xy)         # at arbitrary locations
   X, Y, Z = model.evaluate(step=0.1)     # sampled surface, ten samples per cell
   X, Y, Z = model.grid(step=10)          # evenly spaced 10 m grid, for volumes

   # an existing grid as the control net, with one heavy node
   model = NURBSSurface(order=4).fit_grid(x_axis, y_axis, z_grid, weights=w)

``evaluate`` samples in spline parameter space, the way the original system
draws the surface, so its x and y spacing is uneven: samples bunch up near
the edges of the control net. ``grid`` samples on an even x, y grid in the
units of the survey points. Use ``grid`` whenever the result goes into
``prism_volume`` or ``cut_fill``.

Parameters
----------

``order``
   Spline order :math:`m`. 4 (cubic) is the paper's choice.
``grid_step``
   Control grid spacing, used by ``fit``.
``base``
   Interpolator that fills the control grid. ``NearestRegion()`` by default.
``weights``
   Positive weights per control node, or ``None`` for equal weights.

``predict`` locates a query by inverting the surface's own :math:`x(u)` and
:math:`y(v)` maps, which is exact for equal weights and a close
approximation otherwise.
