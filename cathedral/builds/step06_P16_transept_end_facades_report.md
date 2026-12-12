# Step 6: P16 transept_end_facades — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| SM_TransepFacades manifold | PASS | status NoError, watertight True, tris 40616 |
| SM_TransepFacades_Trim manifold | PASS | status NoError, watertight True, tris 30580 |
| SM_TransepFacades_Crown manifold | PASS | status NoError, watertight True, tris 108528 |
| bbox within massing +0.35 (walls+trim; foundation -0.5 ok) | PASS | max overshoot 0.164 m; bbox [-3.29, 20.72, -0.5]..[13.29, 24.29, 38.5], massing [-3.124, 20.876, 0.0]..[13.124, 24.124, 44.0] |
| crown node envelope (documented) | PASS | crown bbox [-3.08, 20.86, 4.86]..[13.08, 24.08, 44.0] |
| eave / cornice top 28.6 | PASS | probe down at (5,22.25) from z=33 -> 28.600000381469727 (wall 10.0) |
| gable apex 38.4 (coping top, +0.12 allowed) | PASS | probe down at (5,21.5) -> 38.502 |
| turret shaft/gallery top 34.0 | PASS | max z of turret body 34.000 |
| spire tip 44.0 (west turret) | PASS | max z of crown above west turret 44.000 |
| east turret finial broken (stub) | PASS | east tip 43.400 |
| portal apex 9.0 | PASS | upward probe at (5,21.2) -> [9.0] |
| portal clear 4.0 m wide at z=1.0 (x 3.0..7.0, ray along +y) | PASS | blocked x: [] |
| portal clear 4.0 m wide at z=2.0 (x 3.0..7.0, ray along +y) | PASS | blocked x: [] |
| pierce great window z=16 (x=3.5) | PASS | wall None, trim None |
| pierce portal z=3 centre | PASS | wall None, trim None |
| solid wall above window head (ray z=29.5 hits) | PASS | hit at 2.0 |
| attach P16-P15 touch at y=21 | PASS | P15 mesh max y 21.0, P16 wall-mass min |y| 21.000 (interior dressing projects 0.16 from x>=1.0, turret trim clipped at y=21) |
| triangle budget 600k | PASS | 179724 tris |
| every Crown component touches the facade solid (min_gap < 0.01) | PASS | 88 components, 0 detached, worst gap 0.000 |
| openings registered (2 portals + 2 great windows) | PASS | 4 registered |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_TransepFacades | M_Stone_Sandstone_Soot | 40608 |
| SM_TransepFacades_Trim | M_Stone_Trim_Carved | 30500 |
| SM_TransepFacades_Crown | M_Stone_Trim_Carved | 108528 |

Export dropped 10 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

North façade built, mirrored in y for the south.

Blueprint deviations:
- Portal canopy: the massing box x 3..7 (4.0 wide) cannot contain a 4.2 m portal plus four archivolt orders (outer order 5.96 m), so the
  porch is widened to x 1.3..8.7 (y 22..23, to z 10.0) and its gable (wimperg, ridge 15.0) spans the same width. All of it lies inside the
  façade bbox; the plan overshoot of the canopy massing is +/-1.7 m in x.
- Portal depth: door plane y 21..21.4 is 4.2 wide; four stepped orders (4.64, 5.08, 5.52, 5.96 wide) step outward to the porch face y=23.
- Great-window spring at z 21.0 (registered) so the 7.0 m rose (cv 22.5) sits inside the pointed head.
- Crowning elements (crockets, finials, turret spires, small pinnacles, capitals) are in the SM_TransepFacades_Crown node.
- Turret courses/plinth are clipped at y=21 so nothing of the turrets projects into the side wall P15 (touch only).
- One finial tip (east turret) is broken off, leaving a stub (z 43.4).

