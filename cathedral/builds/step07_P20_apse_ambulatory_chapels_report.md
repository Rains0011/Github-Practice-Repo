# Step 7: P20 apse_ambulatory_chapels — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold walls | PASS | status NoError, genus 151 |
| manifold trim | PASS | status NoError, genus -71 |
| manifold pinnacles | PASS | status NoError, genus 48 |
| manifold roofs | PASS | status NoError, genus -4 |
| manifold iron | PASS | status NoError, genus -4 |
| bbox walls within massing +0.35 (declared parapet heights allowed) | PASS | volume outside massing 7.309 m3 (mouldings), outside massing+0.35 horizontal 0.0000 m3; bounds x 23.25..40.00 y -15.59..15.59 z -0.50..30.40 |
| bbox trim within massing +0.35 (declared parapet heights allowed) | PASS | volume outside massing 18.243 m3 (mouldings), outside massing+0.35 horizontal 0.1026 m3; bounds x 23.17..40.32 y -15.89..15.89 z 0.00..30.60 |
| roofs within chapel envelope r<=16.35, z 12.5..~17.5 | PASS | roof z 12.50..16.64 |
| apse arcade width facet 0 (z=5.0) | PASS | 1.790 (want 1.790) |
| apse arcade apex facet 0 | PASS | apex 10.700 (want 10.7) |
| apse arcade springing 6.0 facet 0 | PASS | width z5.95 1.790, z6.6 1.761 |
| apse arcade clear z=1.0 facet 0 | PASS | first hit 12.064716974739671 |
| apse arcade clear z=2.0 facet 0 | PASS | first hit 12.064717700014134 |
| W_apse sill/apex facet 0 | PASS | sill 14.500, apex 25.500 |
| W_apse pierced facet 0 | PASS | ray hit None |
| W_apse width facet 0 (z 18.9) | PASS | 2.400 |
| apse arcade width facet 1 (z=5.0) | PASS | 2.090 (want 2.090) |
| apse arcade apex facet 1 | PASS | apex 10.700 (want 10.7) |
| apse arcade springing 6.0 facet 1 | PASS | width z5.95 2.090, z6.6 2.056 |
| apse arcade clear z=1.0 facet 1 | PASS | first hit 12.064717254514292 |
| apse arcade clear z=2.0 facet 1 | PASS | first hit 12.064717312762921 |
| W_apse sill/apex facet 1 | PASS | sill 14.500, apex 25.500 |
| W_apse pierced facet 1 | PASS | ray hit None |
| W_apse width facet 1 (z 18.9) | PASS | 2.400 |
| apse arcade width facet 2 (z=5.0) | PASS | 2.090 (want 2.090) |
| apse arcade apex facet 2 | PASS | apex 10.700 (want 10.7) |
| apse arcade springing 6.0 facet 2 | PASS | width z5.95 2.090, z6.6 2.056 |
| apse arcade clear z=1.0 facet 2 | PASS | first hit 12.06471711334845 |
| apse arcade clear z=2.0 facet 2 | PASS | first hit 12.06471711334845 |
| W_apse sill/apex facet 2 | PASS | sill 14.500, apex 25.500 |
| W_apse pierced facet 2 | PASS | ray hit None |
| W_apse width facet 2 (z 18.9) | PASS | 2.400 |
| apse arcade width facet 3 (z=5.0) | PASS | 2.090 (want 2.090) |
| apse arcade apex facet 3 | PASS | apex 10.700 (want 10.7) |
| apse arcade springing 6.0 facet 3 | PASS | width z5.95 2.090, z6.6 2.056 |
| apse arcade clear z=1.0 facet 3 | PASS | first hit 12.064717297482288 |
| apse arcade clear z=2.0 facet 3 | PASS | first hit 12.064717270671462 |
| W_apse sill/apex facet 3 | PASS | sill 14.500, apex 25.500 |
| W_apse pierced facet 3 | PASS | ray hit None |
| W_apse width facet 3 (z 18.9) | PASS | 2.400 |
| apse arcade width facet 4 (z=5.0) | PASS | 1.790 (want 1.790) |
| apse arcade apex facet 4 | PASS | apex 10.700 (want 10.7) |
| apse arcade springing 6.0 facet 4 | PASS | width z5.95 1.790, z6.6 1.761 |
| apse arcade clear z=1.0 facet 4 | PASS | first hit 12.064716974739671 |
| apse arcade clear z=2.0 facet 4 | PASS | first hit 12.064717700014134 |
| W_apse sill/apex facet 4 | PASS | sill 14.500, apex 25.500 |
| W_apse pierced facet 4 | PASS | ray hit None |
| W_apse width facet 4 (z 18.9) | PASS | 2.400 |
| apse ring wall top 28.6 (roof seat, inner half) | PASS | z=28.600000381469727 |
| apse parapet top 30.4 / kerb solid to 29.2 (top of solid facet) | PASS | max 30.400, min 30.400 |
| P08 joint: ring wall end face at x=24 spanning |y| 4.5..5.5 (N) | PASS | 30/30 rays from x=22 hit the end face at x=24 (rest are arcade opening / chips) |
| P08 joint: ring wall end face at x=24 spanning |y| 4.5..5.5 (S) | PASS | 30/30 rays from x=22 hit the end face at x=24 (rest are arcade opening / chips) |
| P08 built GLB: wall touches, overlap < 0.5 m3 | PASS | overlap 0.3648 m3 |
| P14 touch: strip landing face r=6.3 at -54 deg | PASS | r hits [6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3] |
| P14 touch: strip landing face r=6.3 at -18 deg | PASS | r hits [6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3] |
| P14 touch: strip landing face r=6.3 at 18 deg | PASS | r hits [6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3] |
| P14 touch: strip landing face r=6.3 at 54 deg | PASS | r hits [6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3, 6.3] |
| ambulatory wall eave z=12.5 (inner half) | PASS | z=12.5 |
| chapel wall top 12.5 (side wall, inside parapet inner edge) | PASS | z=12.5 |
| chapel parapet top 13.4 | PASS | z=13.399999618530273 |
| radial buttress top 16.0 at -90 deg | PASS | z=16.0 |
| radial buttress top 16.0 at -54 deg | PASS | z=16.0 |
| radial buttress top 16.0 at -18 deg | PASS | z=16.0 |
| radial buttress top 16.0 at 18 deg | PASS | z=16.0 |
| radial buttress top 16.0 at 54 deg | PASS | z=16.0 |
| radial buttress top 16.0 at 90 deg | PASS | z=16.0 |
| buttress pinnacle tip ~22 at -90 deg | PASS | tip z=21.993999481201172 |
| buttress pinnacle tip ~22 at -54 deg | PASS | tip z=21.993999481201172 |
| buttress pinnacle tip ~22 at -18 deg (broken stub) | PASS | tip z=19.700000762939453 |
| buttress pinnacle tip ~22 at 18 deg | PASS | tip z=21.993999481201172 |
| buttress pinnacle tip ~22 at 54 deg | PASS | tip z=21.993999481201172 |
| buttress pinnacle tip ~22 at 90 deg | PASS | tip z=21.993999481201172 |
| chapel -72 entrance clear width >= 3.4 (z=2, mid-wall) | PASS | 3.600 m |
| chapel -72 entrance apex 9.4 (>=6 clear) | PASS | 9.400 |
| chapel -72 sight-line 3 m into apse..end wall | PASS | end wall at a=15.320 (want 15.2) |
| chapel -72 interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3) | PASS | 4.000 |
| chapel -36 entrance clear width >= 3.4 (z=2, mid-wall) | PASS | 3.600 m |
| chapel -36 entrance apex 9.4 (>=6 clear) | PASS | 9.400 |
| chapel -36 sight-line 3 m into apse..end wall | PASS | end wall at a=15.320 (want 15.2) |
| chapel -36 interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3) | PASS | 4.000 |
| chapel 0 entrance clear width >= 3.4 (z=2, mid-wall) | PASS | 3.600 m |
| chapel 0 entrance apex 9.4 (>=6 clear) | PASS | 9.400 |
| chapel 0 sight-line 3 m into apse..end wall | PASS | end wall at a=15.320 (want 15.2) |
| chapel 0 interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3) | PASS | 4.000 |
| chapel 36 entrance clear width >= 3.4 (z=2, mid-wall) | PASS | 3.600 m |
| chapel 36 entrance apex 9.4 (>=6 clear) | PASS | 9.400 |
| chapel 36 sight-line 3 m into apse..end wall | PASS | end wall at a=15.320 (want 15.2) |
| chapel 36 interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3) | PASS | 4.000 |
| chapel 72 entrance clear width >= 3.4 (z=2, mid-wall) | PASS | 3.600 m |
| chapel 72 entrance apex 9.4 (>=6 clear) | PASS | 9.400 |
| chapel 72 sight-line 3 m into apse..end wall | PASS | end wall at a=15.320 (want 15.2) |
| chapel 72 interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3) | PASS | 4.000 |
| W_chapel: 15 registered windows all pierce, sill 3.0, apex 10.0 | PASS | 15 windows probed |
| openings registered: 5 W_apse + 15 W_chapel | PASS | 20 registered |
| ambulatory passage: tangential rays z=1,2 clear >= 1.3 m (r 6/7.5/9, -84..84 deg) | PASS | 180 rays, 0 blocked [] |
| ambulatory radial rays r5.7 outward blocked only by outer wall (>=4.5 m free) between entrances | PASS | 0 short [] |
| P01 touch: no overlap with slab footprint volume | PASS | overlap 0.00000 m3 |
| foundation course to z=-0.5 | PASS | min z -0.500 |
| P01 touch: ambulatory wall face at slab edge r=10.5 (apothem 9.986) z=-0.25 | PASS | a=9.986 |
| P01 touch: chapel wall at slab edge t=2.0 (z=-0.25) | PASS | t=2.0 |
| triangle budget 320k | PASS | {'walls': 73100, 'trim': 88648, 'pinnacles': 38380, 'roofs': 80, 'iron': 1576} total 201784 |
| sockets written (gargoyle/saint/corbel/chimera) | PASS | {'gargoyle': 30, 'chimera': 10, 'saint': 6, 'corbel': 20} |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Chevet_Walls | M_Stone_Sandstone_Soot | 73080 |
| SM_Chevet_Walls_Trim | M_Stone_Trim_Carved | 88648 |
| SM_Chevet_Pinnacles_Trim | M_Stone_Trim_Carved | 38366 |
| SM_Chevet_ChapelRoofs | M_Roof_Lead | 80 |
| SM_Chevet_Iron | M_Iron_Wrought | 1576 |

Export dropped 6 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) openwork parapet top is 30.4 (assignment) vs apse ring massing top 29.2: wall mass inner half stops at the 28.6 roof seat, the outer half carries a solid kerb 28.6..29.2 and the pierced band 29.2..30.4 (z overshoot 1.2 m above massing, parapet only). (2) Landing strips are 0.90-1.00 m wide (massing 1.2) because the W_apse window (2.4 m) leaves only 0.5 m between its jamb and the facet vertex on a 3.4 m facet; the P14 face r=6.3 is unchanged. (3) Arcade clear width is the true gap between the built P06 faces: 2.09 m on the three middle facets, 1.79 m on the two end facets (pier af 1.6 at (24,+-5)). (4) Chapel plan is a rectangle with two 45 deg chamfers at the end (3 facets, 3 windows): the half-hexagon of the first idea cannot enclose the P01 chapel floor (4.0 x r10.5..15.2); the P01 floor corners therefore sit inside the chamfered corner wall mass (walls are subtracted from the slab footprint, no overlap). (5) Chapel/ambulatory wall meshes stop at the slab edge: wall solids have the P01 footprint subtracted (touch, no overlap) so the apse ring wall starts at z=0 and the ambulatory/chapel walls carry the foundation course to -0.5 beside the slab. (6) Pinnacle shafts are rotated square (4-sided) with an 8-sided spirelet. Chapel roofs are solid 60 deg lead hips on the chapel plan behind the pierced parapet; ambulatory lean-to and apse hip roof are P21. Ambulatory and chapel vaults are shells 0.2 m thick, crown extrados <= 11.9.
