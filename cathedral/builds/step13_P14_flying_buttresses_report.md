# Step 13: P14 flying_buttresses — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold body | PASS | status NoError |
| manifold trim | PASS | status NoError |
| flyer envelope within strut massing +0.35 (oriented box, north set, outside the buttress y<11.5) | PASS | max distance outside strut box 0.278 m (head finial/crockets/coping included) |
| P14-P08 touch N x=-21 | PASS | flyer min y 6.300, P08 face y {6.3} |
| P14-P08 touch N x=-14 | PASS | flyer min y 6.300, P08 face y {6.3} |
| P14-P08 touch N x=-7 | PASS | flyer min y 6.300, P08 face y {6.3} |
| P14-P08 touch N x=17 | PASS | flyer min y 6.300, P08 face y {6.3} |
| P14-P20 touch radial -54 deg | PASS | flyer min r 6.300, P20 strip face r {6.3} |
| P14-P20 touch radial -18 deg | PASS | flyer min r 6.300, P20 strip face r {6.3} |
| P14-P20 touch radial 18 deg | PASS | flyer min r 6.300, P20 strip face r {6.3} |
| P14-P20 touch radial 54 deg | PASS | flyer min r 6.300, P20 strip face r {6.3} |
| P14-P13 embed (tails bonded into buttress heads) | PASS | overlap with P13 body 3.232 m3 (8 flyers) |
| P14 does not cut through P13 pinnacle shafts | PASS | overlap with P13 pinnacles 0.0000 m3 |
| P14 radial tails embed in P20 buttress bodies (overlap > 0, small) | PASS | overlap with P20 2.110 m3 |
| P14 radial flyers do not cut the P20 pinnacle shafts | PASS | overlap with P20 pinnacle node 0.0000 m3 |
| P14 does not overlap P08 (touch only) | PASS | overlap -0.0000 m3 |
| P14 does not overlap P11 aisle wall/parapet | PASS | overlap 0.0000 m3 |
| soffit clearance to aisle lean-to roof plane >= 0.3 (all vertices incl. soffit roll) | PASS | min clearance 3.755 m |
| soffit clearance to ambulatory lean-to plane >= 0.3 | PASS | min clearance 3.755 m |
| flyer heads clear of P08 gargoyle seats (z 27.8..28.5) | PASS | flyer max z 22.263 |
| flyer top over y=8 (coping apex ~) | PASS | body top z 20.453 at y=8, line z 20.453 |
| web openings pierce through (16 probes along x) | PASS | 0 blocked |
| triangle budget 120k | PASS | {'body': 16178, 'trim': 72608} total 88786 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_FlyingButtresses | M_Stone_Sandstone_Soot | 16174 |
| SM_FlyingButtresses_Trim | M_Stone_Trim_Carved | 72608 |

Export dropped 1 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

One canonical flyer (head face y=6.3, tail y=12.45, ends 0.05 into the pinnacle base) reused for 8 straight and 4 radial flyers. Top line 22.25 (head) -> 16.15 (tail, = buttress coping top); arched soffit bows 0.18 above the chord, 4 pierced quatrefoil/trefoil roundels with moulded rims, coping with water groove along the ridge, alternating crockets, finial near the head. Deviations: tail end at 12.45 instead of 13.0 (13.0 is the pinnacle axis; the flyer abuts the pinnacle shaft and bonds into the buttress body below z 16); body is 0.7 wide, coping 0.8 (radial landing strips are ~1.0 wide).
