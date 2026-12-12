# Step 13: P13 aisle_buttresses — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold body | PASS | status NoError |
| manifold trim | PASS | status NoError |
| manifold pinnacles | PASS | status NoError |
| bbox within massing +0.35 | PASS | x -21.93..17.93 y -14.68..14.68 z -0.50..22.14; overshoot x0.18 y0.18 z0.14 |
| foundation course to z=-0.5 | PASS | min z -0.500 |
| buttress height x=-21 (body top 16) | PASS | z=16.000 |
| buttress height x=-14 (body top 16) | PASS | z=16.000 |
| buttress height x=-7 (body top 16) | PASS | z=16.000 |
| buttress height x=17 (body top 16) | PASS | z=16.000 |
| pinnacle tip x=-21 N (22) | PASS | z=22.144 |
| pinnacle tip x=-21 S (22) | PASS | z=22.144 |
| pinnacle tip x=-14 N (broken) | PASS | z=20.900 |
| pinnacle tip x=-14 S (22) | PASS | z=22.144 |
| pinnacle tip x=-7 N (22) | PASS | z=22.144 |
| pinnacle tip x=-7 S (22) | PASS | z=22.144 |
| pinnacle tip x=17 N (22) | PASS | z=22.144 |
| pinnacle tip x=17 S (22) | PASS | z=22.144 |
| P13 back face at |y|=11.5 | PASS | min |y| 11.500 |
| P13-P11 touch (vs built P11 GLB): wall face at y=11.5 behind every probe | PASS | 0 deviating of 126 probes |
| P13 body does not overlap P11 (built GLB) | PASS | overlap 0.0000 m3 |
| sockets written (8 gargoyles + 8 saints) | PASS | 16 sockets |
| triangle budget 160k | PASS | {'body': 14292, 'trim': 37100, 'pin': 87364} total 138756 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_AisleButtresses | M_Stone_Sandstone_Soot | 14292 |
| SM_AisleButtresses_Trim | M_Stone_Trim_Carved | 37100 |
| SM_AisleButtresses_Pinnacles_Trim | M_Stone_Trim_Carved | 87318 |

Export dropped 4 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Stepped buttress: A x+-0.75/y to 14.5 (z -0.5..6), weathering wedge to B x+-0.68/y 14.1 (6.7..12), wedge to C x+-0.60/y 13.7 (12.7..16); back face stays at y=11.5. Blind panels (A front+sides, B sides, C sides), saint niche on B front (socket z 7.5), gargoyle seat z 13.0 on C, gablet, drip courses, plinth course. Pinnacle 16.15..22 (coping slab 16..16.15 under it), 1 of 8 tips broken (north x=-14). Deviations: stage C front face is y 13.7 (not 14.5) so the pinnacle sits on a narrowed head; the flyer water groove ends at the pinnacle base (conduit to the gargoyle is implied inside the masonry, a spout trough is cut into the gargoyle seat).
