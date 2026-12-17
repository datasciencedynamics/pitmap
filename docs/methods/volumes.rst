Prism volumes
=============

Once a surface is on a regular grid, volumes follow from unit prisms
(Zelensky and Lysenko, 2023): every grid node carries a square prism of side
equal to the grid step :math:`\Delta`, centred on the node, with height equal
to the value at the node. The volume between a surface and a datum, or
between two surfaces, is

.. math::

   V = \Delta^2 \sum_i \left( z^{top}_i - z^{bottom}_i \right)

Nodes where either surface is undefined are skipped. The cut and fill split
is the same sum with the positive and negative heights separated.

.. code-block:: python

   from pitmap import prism_volume, cut_fill

   v = prism_volume(z_grid, datum, step=30)            # above a datum level
   v = prism_volume(z_design, z_existing, step=30)     # between two surfaces
   cut, fill = cut_fill(z_design, z_existing, step=30)

``step`` must be the actual spacing of the grid. For a NURBS surface, take
the grid from ``NURBSSurface.grid(step)``, which is evenly spaced, and pass
the same step here; ``NURBSSurface.evaluate`` is not evenly spaced and gives
wrong volumes.

.. code-block:: python

   X, Y, Z = model.grid(step=30)
   v = prism_volume(Z, datum, step=30)

The 2020 paper found 30 m to be the practical grid step for this purpose:
finer grids add nodes without changing the volume beyond survey noise.
