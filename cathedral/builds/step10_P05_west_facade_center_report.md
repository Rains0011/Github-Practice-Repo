# Step 10: P05 west_facade_center — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold wall | PASS | status NoError, genus 27 |
| manifold trim | PASS | status NoError, genus -38 |
| manifold finials | PASS | status NoError, genus 46 |
| bbox wall within massing +0.35 | PASS | x -39.00..-36.00 y -4.50..4.50 z -0.50..38.40; max overshoot x0.000 y0.000 z0.000 |
| bbox trim within massing +0.35 | PASS | x -39.32..-35.66 y -4.70..4.68 z 0.00..38.60; max overshoot x0.340 y0.196 z0.199 |
| bbox finials within massing +0.35 | PASS | x -39.04..-36.31 y -4.52..4.52 z 12.90..40.85; max overshoot x0.037 y0.016 z0.000 |
| gable top 38.4 (ridge, wall node) | PASS | z=38.360 |
| gable rake slope matches roof profile (y=4.2) | PASS | z=29.972 want ~30.065 |
| facade eave z=29.47 at the gable foot (y=4.45) | PASS | z=29.470 |
| canopy top z=13 (wimperg foot, y=3.8) | PASS | z=13.000 |
| wimperg apex 20 (rake at y=0.1 -> 19.82) | PASS | z=19.816 |
| main portal width 5.0 (jamb to jamb at z=2, measured from the 0.6 m trumeau faces) | PASS | half-widths 2.500 / 2.500 |
| main portal clear at z=1 (rays y=-1.5,-1,1,1.5 through to x=-30) | PASS | hits [None, None, None, None] |
| main portal clear leaf width >= 1.2 at z=1 (trumeau face to jamb) | PASS | 2.190 m |
| main portal clear at z=2 (rays y=-1.5,-1,1,1.5 through to x=-30) | PASS | hits [None, None, None, None] |
| main portal clear leaf width >= 1.2 at z=2 (trumeau face to jamb) | PASS | 2.190 m |
| main portal apex z=10.5 | PASS | apex samples [10.5, 10.5, 10.5, 10.5] |
| trumeau at y=0 (ray z=2 hits it) | PASS | hit at x=-37.00 |
| W_west sill 14.0 / apex 28.0 (rays at 0.15 m inside the outer face) | PASS | sill 14.000 apex 28.000 |
| W_west width 6.5 | PASS | 6.500 |
| W_west pierced: ray through the window centre at z=24 hits nothing | PASS | first hit None |
| W_west pierced behind the open-work wimperg (y=1.5 through a pierced light, z=15) | PASS | first hit None |
| P02-P05 touch face y=+4.5 at z=6 | PASS | |y|=4.500 |
| P02-P05 touch face y=+4.5 at z=12 | PASS | |y|=4.500 |
| P02-P05 touch face y=-4.5 at z=6 | PASS | |y|=4.500 |
| P02-P05 touch face y=-4.5 at z=12 | PASS | |y|=4.500 |
| P02 (built GLB) touch: nearest tower face at |y|=4.5, overlap volume ~0 | PASS | tower min |y| over x -38..-36 = 4.500, overlap 0.000 m3 |
| interior wall shaft at y=4.15 (trim) | PASS | hit x=-35.750 |
| interior string course z=11.44 (profile top 11.5) | PASS | face x=-35.840 |
| openings registered: D_main + W_west | PASS | ['D_main', 'W_west'] |
| triangle budget 400k | PASS | {'wall': 23638, 'trim': 23376, 'finials': 36178} total 83192 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_WestFacadeCenter | M_Stone_Sandstone_Soot | 23638 |
| SM_WestFacadeCenter_Trim | M_Stone_Trim_Carved | 22536 |
| SM_WestFacadeCenter_Finials_Trim | M_Stone_Trim_Carved | 36134 |

Export dropped 16 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) the canopy is 7.7 m wide (|y| <= 3.85, within the 0.35 m surface allowance beyond the 7.0 m massing) so five portal orders with jamb statues fit. (2) The wimperg is open-work (pierced lancets and a quatrefoil) so the lower lights of the great window stay visible behind it. (3) Finial node: apex finial and flank pinnacles rise above the 38.4 massing top (to ~40.8) and the wimperg/gable pinnacles above their massing; exempt from the z bbox. (4) The doorway is closed by a lintel at z 4.3..4.8 and a tympanum x -36.75..-36.0; the door leaves come in step 16. The nave roof P21 starts at x -36 and meets the interior face above the eave course.
