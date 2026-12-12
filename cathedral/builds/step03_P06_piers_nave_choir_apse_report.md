# Step 3: P06 piers_nave_choir_apse — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| SM_PiersNaveChoirApse manifold, non-empty | PASS | status NoError, volume 235.80 m3, genus -48 |
| SM_PiersNaveChoirApse_Trim manifold, non-empty | PASS | status NoError, volume 75.96 m3, genus -493 |
| triangle budget | PASS | 19784 + 89680 = 109464 <= 160000 |
| nave/choir piers: capitals 6.0 / vault 19.0 / aisle 7.6 (ray probes) | PASS | 10 piers probed at centre, nave-side shaft, aisle-side shaft; failures [] |
| apse ring columns: capitals 6.0 / 19.0 / 7.6 | PASS | 4 columns; failures [] |
| pier plan centres match blueprint | PASS | max bbox-centre offset 0.020 m over 14 piers |
| bbox overshoot vs massing prisms <= 0.35 | PASS | nave piers 0.000, apse columns 0.000 |
| z range 0..19.0 | PASS | z 0.000..19.000 |
| P08 walls embed in all 10 nave/choir piers (y 4.5..5.5) | PASS | overlap per pier m3 min 6.718 max 13.437 |
| abacus width >= 1.0 m wall (af 2.2) | PASS | abacus af 2.2 m vs P08 wall 1.0 m (0.6 m seat each side of the wall) |
| arcade clear width between adjacent piers >= 1.2 m | PASS | min clear gap 4.80 m over 6 pairs |
| corbel sockets written | PASS | 4 corbel sockets -> builds/sockets/P06.json with seat ledges at z 6.40..6.52 |
| Nodes list | PASS | SM_PiersNaveChoirApse: 19784 tris, SM_PiersNaveChoirApse_Trim: 89680 tris |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_PiersNaveChoirApse | M_Stone_Sandstone_Soot | 19784 |
| SM_PiersNaveChoirApse_Trim | M_Stone_Trim_Carved | 89668 |

Export dropped 2 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: 16-gon cores are rotated so flats (af) face the axes (so the af is the arch-seat width); shafts beyond the core flat: pier AABB half-width 1.1 (P06), 0.7 (apse), 1.5 (P07) within 0.35 m of the massing prisms. Chips (about 30 per pier) keep z>1.0 intact so plinth/base top faces stay clean.
