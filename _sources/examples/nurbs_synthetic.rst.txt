NURBS surface and prism volumes
===============================

Reproduces the surface construction of Zelensky and Lysenko (2023) on the
synthetic pit. Notebook:
`notebooks/03_nurbs_and_volumes.ipynb
<https://github.com/datasciencedynamics/pitmap/blob/main/notebooks/03_nurbs_and_volumes.ipynb>`_,
or run it directly:

.. image:: https://colab.research.google.com/assets/colab-badge.svg
   :target: https://colab.research.google.com/github/datasciencedynamics/pitmap/blob/main/notebooks/03_nurbs_and_volumes.ipynb
   :alt: Open in Colab

The paper's basis
-----------------

Eight control points, cubic splines, knot vector (0,0,0,0,1,2,3,4,5,5,5,5).
At t = 1.7 only N1 to N4 are non-zero, so the modified formula sums over
those four.

.. image:: ../_static/example_nurbs_basis.png
   :width: 80%
   :alt: Eight cubic B-spline basis functions

From survey points to a surface
-------------------------------

.. code-block:: python

   from pitmap import NURBSSurface, SectorIDW, prism_volume, cut_fill
   from pitmap.synthetic import grid, sample_survey_points, true_surface

   xy, z = sample_survey_points(n=300, seed=0)
   ax_x, ax_y, nodes = grid(step=30.0)

   base = SectorIDW(radius=250.0)
   nurbs = NURBSSurface(order=4, grid_step=30.0, base=base).fit(xy, z)

.. image:: ../_static/example_nurbs_surfaces.png
   :width: 100%
   :alt: True surface, sector IDW grid, NURBS over the grid

RMSE against the true surface: sector IDW 4.02 m, NURBS over the same grid
3.90 m. The spline removes the grid's blockiness without adding error, which
is its job in the original system: the interpolator carries the information,
the spline carries the drawing.

Weights
-------

Raising one control node's weight pulls the surface toward it. Here the pit
floor node gets weight 30; the section through the pit centre shows the
effect confined to that node's neighbourhood.

.. image:: ../_static/example_nurbs_weights.png
   :width: 70%
   :alt: Section through the pit centre with and without a heavy node

Volumes
-------

With a datum 5 m below the pit floor, the prism volume above it is
103.75 million m³ for the true surface and 103.92 million m³ for the NURBS
model from 300 survey points, a difference of 0.16 percent. The cut and fill
of the true surface relative to the model are 1.23 and 1.40 million m³: the
local errors are much larger than the net error, which is the usual picture
and the reason both numbers are reported.

Reference
---------

Zelensky, O., and Lysenko, V. (2023). Economics and Technical Engineering,
1(1), 87-102. https://doi.org/10.62911/ete.2023.01.01.07
