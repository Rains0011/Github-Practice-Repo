# Step 11: P03 tower_belfries — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold wall | PASS | status NoError, genus 17 |
| manifold trim | PASS | status NoError, genus 331 |
| bbox wall within massing +0.35 | PASS | x -37.32..-28.68 y -13.82..13.82 z 45.00..56.00; max overshoot 0.000 |
| bbox trim within massing +0.35 | PASS | x -37.73..-28.27 y -14.23..14.23 z 46.83..61.00; max overshoot 0.301 |
| belfry top 56 (wall top ring, both towers) | PASS | [56.0, 56.0] |
| pinnacle tips 61 (7 of 8 whole, 1 broken stub) | PASS | [61.0, 61.0, 61.0, 59.25, 61.0, 61.0, 61.0, 61.0] |
| W_belfry sill 47 / apex 54.5 (rays in the wall thickness) | PASS | sill 47.000 apex 54.500 |
| W_belfry width 1.6 | PASS | 1.600 |
| gablet crown above cornice (58.6) & gallery top 57.1 | PASS | probe tops [57.1, 57.1] |
| 16 openings pierced (rays through centre hit nothing) | PASS | blocked [] |
| openings registered 16 W_belfry | PASS | 16 |
| P03-P02 touch at z=45 (platform top vs belfry base, 18 probes, no gap) | PASS | platform 45.000..45.000, belfry base 45.000..45.000 |
| belfry footprint inside the parapet ring (|dx|,|dy| <= 4.5 below z 46.6) | PASS | max extent 4.200 (parapet inner face 4.5) |
| every component connected (no floating crockets) | PASS | 6 pieces, 2 main solids, worst gap of small pieces 0.0067 |
| triangle budget 240k | PASS | {'wall': 33472, 'trim': 188952} total 222424 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_TowerBelfries | M_Stone_Sandstone_Soot | 33440 |
| SM_TowerBelfries_Trim | M_Stone_Trim_Carved | 188388 |

Export dropped 20 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) the belfry interior is hollow and open to the sky above z 56 (the P04 openwork spire stands on the 56 ring); floor slab z 45..46, wall 0.8 m. (2) Gablets rise to 58.6 and the gallery balustrade to 57.1 above the 56 massing top (inside the 61 pinnacle top); the gablets lean against the P04 faces. (3) Gargoyle brackets project 0.29 m beyond the pinnacle massing at z 55.5; chimera seats on 4 of 8 pinnacles at z 57.1. (4) Flying struts end inside the P04 arrises (embed). (5) No bell frame (optional). Louvres come in step 15.
