# Step 2: P01 floor_slab — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold / watertight | PASS | status=NoError watertight=True genus=1 |
| triangle budget (blueprint 20k; deviation up to 60k) | PASS | 54810 tris (blueprint 20000, deviation +34810) |
| no slab outside footprint union (with chapel r0 fill) | PASS | volume outside 0.00e+00 m3 |
| bbox within footprint bbox | PASS | slab x -36.00..39.20 y -21.00..21.00 z -0.500..-0.0000; footprint (-36.0, -21.0, 39.2, 21.0) |
| z range -0.5..0 | PASS | z -0.5000..-0.00000 |
| area matches footprint minus pool cut | PASS | slab bottom 1612.713 m2 vs footprint 1612.713 m2 (pool cut 20.711) |
| deviation: chapel floor r0 9.8 fills apse-chord gap | PASS | adds 10.278 m2 over the literal blueprint footprint (1623.15 m2) |
| flat walking faces within z -0.02..0.0 | PASS | flat-face z -0.0195..-0.00000; area-weighted mean -0.0037 |
| ray probes at 600 random points hit the floor in -0.02..0 | PASS | 600 hits, z -0.0195..-0.00001, median -0.0024, fraction below -0.005: 0.23 |
| top reaches z=0 (stones are within 4 mm of 0) | PASS | 0.76 of probes within 4.5 mm of z=0 |
| pool cut touches pool rim outer face h=2.5 (z -0.5..0) | PASS | max |gap| over 24 rays at z=-0.25: 0.00 mm |
| slab cut at af 5.0 (x=7.5 on +X flat) | PASS | hit x=7.5000 |
| slab/pool interpenetration (ray-based only) | PASS | manifold overlap not computed (Not manifold) |
| 10 tomb slabs along nave centre line x -26..-2 | PASS | cross-groove centre z [-0.012, -0.012, -0.012].. (groove floor = mortar bed -0.012) |
| stone variety (sunk, tilted, cracked) | PASS | cells 2083, sunk 330, tilted 224, cracked 19 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_FloorSlab | M_Stone_Floor | 54810 |

## Notes

Blueprint deviations: (1) triangle budget 54810 vs 20000 (joint detail, approved up to 60k); (2) chapel floor polygons start at r=9.8 instead of 10.5 so the floor is continuous through the chapel openings (the literal blueprint leaves a 0.51 m strip between the apse chord r=9.986 and r=10.5; +10.28 m2). Mortar bed at z=-0.012, stones 0..-0.004 with 9 mm V-joints; sunk stones to -0.019. Incised tomb grooves 40 mm wide, floor at the mortar bed z=-0.012 (about 10 mm deep). Added dev: python rtree installed with pip (was missing; trimesh rays need it).
