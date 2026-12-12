# Step 4: P08 nave_choir_upper_walls — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold wall | PASS | status NoError, genus 130 |
| manifold trim | PASS | status NoError, genus -92 |
| manifold pinnacles | PASS | status NoError, genus 24 |
| bbox wall within massing +0.35 | PASS | x -28.00..24.00 y -6.30..6.30 z -0.50..29.80; max overshoot x0.000 y0.000 z0.000 |
| bbox trim within massing +0.35 | PASS | x -28.00..24.00 y -6.65..6.65 z 6.00..29.80; max overshoot x0.000 y0.350 z0.000 |
| bbox pinnacles within massing +0.35 | PASS | x -21.45..17.45 y -6.03..6.03 z 29.80..33.66; max overshoot x0.000 y0.000 z3.856 |
| arcade clear x=-24.50 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=-24.50 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=-24.50 | PASS | 5.400 m vs 5.400 (bay minus piers) |
| arcade apex x=-24.50 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=-24.50 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=-24.50 N | PASS | ray hit None |
| clerestory pierced x=-24.50 S | PASS | ray hit None |
| triforium recess depth x=-24.50 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| arcade clear x=-17.50 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=-17.50 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=-17.50 | PASS | 5.400 m vs 5.400 (bay minus piers) |
| arcade apex x=-17.50 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=-17.50 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=-17.50 N | PASS | ray hit None |
| clerestory pierced x=-17.50 S | PASS | ray hit None |
| triforium recess depth x=-17.50 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| arcade clear x=-10.50 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=-10.50 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=-10.50 | PASS | 5.400 m vs 5.400 (bay minus piers) |
| arcade apex x=-10.50 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=-10.50 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=-10.50 N | PASS | ray hit None |
| clerestory pierced x=-10.50 S | PASS | ray hit None |
| triforium recess depth x=-10.50 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| arcade clear x=-3.70 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=-3.70 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=-3.70 | PASS | 5.000 m vs 5.000 (bay minus piers) |
| arcade apex x=-3.70 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=-3.70 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=-3.70 N | PASS | ray hit None |
| clerestory pierced x=-3.70 S | PASS | ray hit None |
| triforium recess depth x=-3.70 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| arcade clear x=13.70 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=13.70 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=13.70 | PASS | 5.000 m vs 5.000 (bay minus piers) |
| arcade apex x=13.70 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=13.70 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=13.70 N | PASS | ray hit None |
| clerestory pierced x=13.70 S | PASS | ray hit None |
| triforium recess depth x=13.70 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| arcade clear x=20.50 N: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade clear x=20.50 S: rays z1/2/6/9 | PASS | hits [None, None, None, None] |
| arcade width x=20.50 | PASS | 5.400 m vs 5.400 (bay minus piers) |
| arcade apex x=20.50 | PASS | apex 10.700 (want 10.7) |
| clerestory sill/apex x=20.50 | PASS | sill 14.500 apex 25.500 |
| clerestory pierced x=20.50 N | PASS | ray hit None |
| clerestory pierced x=20.50 S | PASS | ray hit None |
| triforium recess depth x=20.50 | PASS | recess back at y=4.900000095367432 (want 4.9) |
| wall top z=28.6 (roof seat, y=4.75) | PASS | z=28.600 |
| parapet top z=29.8 | PASS | z=29.800 |
| pinnacle top ~3-4 m above parapet | PASS | top z=33.66 (stub of broken one lower) |
| interior sill course z=14.5 present | PASS | face at y=4.350000492728951 |
| P21 touch: parapet inner face y=5.0 | PASS | y=5.0 |
| P14 touch: strip landing face y=6.3 at x=-21 | PASS | y=6.300000190734863 |
| P14 touch: strip landing face y=6.3 at x=-14 | PASS | y=6.300000190734863 |
| P14 touch: strip landing face y=6.3 at x=-7 | PASS | y=6.300000190734863 |
| P14 touch: strip landing face y=6.3 at x=17 | PASS | y=6.300000190734863 |
| P07 embed: wall overlaps crossing pier at x=0 | PASS | overlap 22.205 m3 |
| P07 embed: wall overlaps crossing pier at x=10 | PASS | overlap 22.205 m3 |
| P06 embed: wall overlaps pier at x=-21 | PASS | overlap 29.723 m3 |
| P06 embed: wall overlaps pier at x=-14 | PASS | overlap 29.716 m3 |
| P06 embed: wall overlaps pier at x=-7 | PASS | overlap 29.722 m3 |
| P06 embed: wall overlaps pier at x=17 | PASS | overlap 29.722 m3 |
| P06 embed: wall overlaps pier at x=24 | PASS | overlap 14.182 m3 |
| P07 crossing piers (built GLB): wall embeds, overlap > 0 | PASS | overlap 57.49 m3 |
| P06 nave/choir piers (built GLB): wall embeds, overlap > 0 | PASS | overlap 117.04 m3 |
| wall ends at x=-28 (tower butt) and x=24 | PASS | x -28.000..24.000 |
| openings registered: 12 W_clerestory | PASS | 12 openings |
| triangle budget 240k | PASS | {'wall': 43916, 'trim': 44596, 'pinnacles': 70428} total 158940 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_NaveChoirWalls | M_Stone_Sandstone_Soot | 43900 |
| SM_NaveChoirWalls_Trim | M_Stone_Trim_Carved | 44596 |
| SM_NaveChoirWalls_Pinnacles_Trim | M_Stone_Trim_Carved | 70246 |

Export dropped 6 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: pinnacles (assignment) rise to z ~33.8, above the parapet massing top 29.8 (bbox check allows this for the pinnacle node only). Arcade widths follow the real pier faces: 5.4 m in most bays, 5.0 m where the bay ends at a crossing pier (af 2.4). Clerestory/triforium are centred on the arcade opening of each bay. Gargoyle seats project 0.35 m beyond the strip landing face y=6.3 at z 27.8..28.5 (above the expected flyer heads).
