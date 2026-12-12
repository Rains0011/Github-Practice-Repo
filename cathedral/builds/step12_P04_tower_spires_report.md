# Step 12: P04 tower_spires — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold spire | PASS | status NoError, genus 657 |
| manifold finial | PASS | status NoError, genus -1 |
| manifold iron | PASS | status NoError, genus -17 |
| bbox spire within massing +0.35 | PASS | x -37.38..-28.62 y -13.88..13.88 z 56.00..81.00; max overshoot 0.051 |
| bbox finial within massing +0.35 | PASS | x -33.70..-32.30 y -10.20..10.20 z 80.95..83.32; max overshoot 0.000 |
| bbox iron within massing +0.35 | PASS | x -33.74..-32.26 y -10.24..10.24 z 80.38..84.00; max overshoot 0.000 |
| spire base z=56 (min z of spire node) | PASS | min z 56.000 |
| spire top z=81 (crown, centre ray) | PASS | 81.000 |
| finial/spike top z=84 | PASS | 84.000 |
| taper: band face at z=59.13 (h 3.677 incl. 0.14 band projection) | PASS | h 3.677 |
| taper: band face at z=68.13 (h 2.345 incl. 0.14 band projection) | PASS | h 2.345 |
| taper: band face at z=77.13 (h 1.013 incl. 0.14 band projection) | PASS | h 1.013 |
| openwork area ratio (cut-outs / face trapezoid, all 8 faces identical) >= 0.40 | PASS | 0.465 (20.94 of 45.01 m2) |
| openwork ray test: daylight through face (rays normal to the face, plate + ribs + crockets) >= 0.40 | PASS | 0.442 of 3000 random face points |
| P04-P03 touch: belfry wall top ring z=56 vs spire base z=56 | PASS | ring tops [56.0, 56.0, 56.0, 56.0, 56.0, 56.0, 56.0, 56.0], spire min z 56.000 |
| P04-P03 embed (pinnacles + struts overlap the spire arrises) | PASS | overlap volume 5.6330 m3 (north tower) |
| every component connected (no floating crockets) | PASS | 2 pieces, 2 main solids (2 towers), worst gap of small pieces 0.0000 |
| crockets on arrises | PASS | 34 per arris x 8 x 2 towers, 4 per arris broken stubs (1 in 8) |
| triangle budget 500k | PASS | {'spire': 455304, 'finial': 3716, 'iron': 188} total 459208 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_TowerSpires | M_Stone_Trim_Carved | 455304 |
| SM_TowerSpires_Finial | M_Stone_Trim_Carved | 3716 |
| SM_TowerSpires_Iron | M_Iron_Wrought | 188 |

## Notes

Blueprint deviations: (1) the finial stone node starts 0.05 m below z 81 (embedded in the crown collar) so it is one connected solid; the iron spike runs z 82.7..84.0 into the finial bud. (2) The spire is trimmed to z 56..81 exactly (arris rib end caps are cut flat). (3) Arris ribs and crown collar project up to 0.35 beyond the octagonal massing faces; crockets sit within that allowance. (4) 1 in 8 crockets per arris is a broken stub.
