# Step 6: P15 transept_side_walls — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| SM_TransepSideWalls manifold | PASS | status NoError, watertight True, tris 58356 |
| SM_TransepSideWalls_Trim manifold | PASS | status NoError, watertight True, tris 29612 |
| SM_TransepSideWalls_Pinnacles manifold | PASS | status NoError, watertight True, tris 28656 |
| bbox within massing +0.35 (walls+trim; foundation to -0.5 allowed) | PASS | max overshoot 0.350 m; bbox [-0.85, 5.5, -0.5]..[10.85, 21.0, 29.8], massing [-0.5, 5.5, 0.0]..[10.5, 21.0, 29.8] |
| pinnacle top (documented overshoot) | PASS | pinnacle tops z 33.27; xy within wall footprint |
| eave / wall top 28.6 | PASS | probe down at (0.3,15) -> 28.600000381469727 |
| parapet top 29.8 | PASS | probe down on parapet rail (-0.25,16.3) -> 29.799999237060547 |
| lancet sill 3.0 | PASS | sill top at window centre -> 3.0 |
| lancet apex 25.0: ray at z=24.8 clear | PASS | first hit None |
| lancet apex 25.0: ray at z=25.2 hits wall | PASS | first hit 2.5999999940395355 |
| opening pierce W_transept_side at [0.0, 17.0] nrm [-1.0, 0.0] | PASS | ray through window centre z=12.0: wall None, trim None |
| opening pierce W_transept_side at [10.0, 17.0] nrm [1.0, 0.0] | PASS | ray through window centre z=12.0: wall None, trim None |
| opening pierce W_transept_side at [0.0, -17.0] nrm [-1.0, 0.0] | PASS | ray through window centre z=12.0: wall None, trim None |
| opening pierce W_transept_side at [10.0, -17.0] nrm [1.0, 0.0] | PASS | ray through window centre z=12.0: wall None, trim None |
| aisle arch walk-through y=7.0 z=1.0 | PASS | first hit None |
| aisle arch walk-through y=7.0 z=2.0 | PASS | first hit None |
| aisle arch walk-through y=8.15 z=1.0 | PASS | first hit None |
| aisle arch walk-through y=8.15 z=2.0 | PASS | first hit None |
| aisle arch walk-through y=9.5 z=1.0 | PASS | first hit None |
| aisle arch walk-through y=9.5 z=2.0 | PASS | first hit None |
| aisle arch intrados apex 11.4 | PASS | upward probe at y=8.15 -> 11.400 |
| aisle arch springs ~7.6 (probe near right jamb) | PASS | upward probe at y=9.95 -> 8.292357384700736 |
| attach P11-P15 touch at x=-0.5 (west face) | PASS | P11 massing max x -0.5; ray from x=-1.0 hits my wall after 0.5 |
| attach P11-P15 touch at x=10.5 (east face, choir aisle wall) | PASS | P11 choir wall min x 10.5; ray hits my wall after 0.5 |
| attach P16-P15 touch at y=21 (end face) | PASS | max y of P15 walls+trim 21.000 |
| triangle budget 120k | PASS | 116624 tris |
| openings registered (blueprint W_transept_side count 4) | PASS | 4 registered |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_TransepSideWalls | M_Stone_Sandstone_Soot | 58300 |
| SM_TransepSideWalls_Trim | M_Stone_Trim_Carved | 29612 |
| SM_TransepSideWalls_Pinnacles | M_Stone_Trim_Carved | 28656 |

Export dropped 6 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Built for the north arm and mirrored in y for the south arm.

Blueprint deviations:
- The aisle-junction zone y 5.5..10.5 is massing-free below z 12.5. The pointed aisle arch needs its ring and spandrel
  (z 7.6..12.5) plus a 0.5 m respond (y 10.0..10.5, z 0..7.6) to carry the clerestory wall; both are inside the wall's x range.
  The arch opening is y 6.3..10.0, springing 7.6, apex 11.4. Left jamb is the crossing pier P07 (the wall embeds in it, as in the blueprint).
- Pinnacles at the parapet ends/bay line rise to ~32.4 (above the 29.8 massing top); they are their own node
  SM_TransepSideWalls_Pinnacles and are excluded from the 0.35 m envelope check.
- Wall shafts project 0.25 m into the transept and the dado string courses 0.16 m (surface detail inside the 0.35 m rule).

