# Step 3: P07 piers_crossing — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| SM_PiersCrossing manifold, non-empty | PASS | status NoError, volume 256.96 m3, genus -14 |
| SM_PiersCrossing_Trim manifold, non-empty | PASS | status NoError, volume 52.71 m3, genus -214 |
| triangle budget | PASS | 7034 + 38270 = 45304 <= 80000 |
| crossing piers: capital band 6.0, vault capitals 19.0 (ray probes) | PASS | 4 piers; failures [] |
| bbox overshoot vs massing prism <= 0.35 | PASS | worst 0.000 m |
| z range 0..19.0 | PASS | z 0.000..19.000 |
| clearance P07 vs pool rim >= 1.0 m | PASS | 3D min 3.01 m, plan min 2.96 m (pool rim af 5.0 + plinth) |
| P08 walls embed in crossing piers (nave/choir walls run into them) | PASS | overlap per pier m3 14.69, 14.69, 14.69, 14.69 |
| clear gap crossing pier to adjacent nave/choir pier >= 1.2 m | PASS | min 4.40 m |
| crossing arch opening between paired piers (y) >= 1.2 m | PASS | clear 7.00 m |
| Nodes list | PASS | SM_PiersCrossing: 7034 tris, SM_PiersCrossing_Trim: 38270 tris |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_PiersCrossing | M_Stone_Sandstone_Soot | 7034 |
| SM_PiersCrossing_Trim | M_Stone_Trim_Carved | 38266 |

Export dropped 1 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: 16-gon cores are rotated so flats (af) face the axes (so the af is the arch-seat width); shafts beyond the core flat: pier AABB half-width 1.1 (P06), 0.7 (apse), 1.5 (P07) within 0.35 m of the massing prisms. Chips (about 30 per pier) keep z>1.0 intact so plinth/base top faces stay clean.
