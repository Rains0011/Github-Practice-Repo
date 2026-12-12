# Step 14: P18 crossing_fleche — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold lead | PASS | status NoError, genus 8 |
| manifold trim | PASS | status NoError, genus 17 |
| manifold iron | PASS | status NoError, genus -8 |
| manifold lining | PASS | status NoError, genus 1 |
| finial top 56 (iron spike tip) | PASS | top hit z=56.0 |
| spire starts at 42 (drum top) | PASS | lead bbox z 33.50..54.00 |
| lead top = 54 (spire tip), iron finial 54..56 | PASS | lead max z 54.003; finial z 53.970..56.000 |
| drum top at 42 (cornice top) | PASS | first hit under 41.9 at x=+1.99: 40.75 (cornice/spire base 42.0) |
| drum base z 33.5 | PASS | lead min z 33.500 |
| shaft lining z 28.48..33.5 (af 2.2 outer / 2.0 inner) | PASS | lining z 28.480..33.500 |
| light shaft open: ray (5,0,33) down hits none of P18 | PASS | hits [None, None, None, None] |
| shaft clear inside: horizontal rays at z=31 reach the lining at 1.0 m (flat) | PASS | first hits [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0] |
| bore clear up the drum (z 34/35): first lead hit at bore flat 1.0 | PASS | hits [1.0, 1.0] |
| 8 W_fleche openings pierced (ray from inside through centre hits no lead) | PASS | hits [None, None, None, None, None, None, None, None] |
| openings registered: 8 W_fleche (width 1.0, lights 1) | PASS | builds/openings/P18.json |
| lead bbox within massing + 0.35 (cornice 0.2, crockets, gablets) | PASS | max radial overshoot 0.281 m |
| trim (buttresses/pinnacles) within massing + 0.35 (radial, vertex radius) | PASS | max radial overshoot 0.348 m (buttress to r 2.5, pinnacle tips) |
| triangle budget 80k (nanite) | PASS | {'lead': 26742, 'trim': 23588, 'iron': 740, 'lining': 256} total 51326 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Fleche | M_Roof_Lead | 26742 |
| SM_Fleche_Trim | M_Stone_Trim_Carved | 23580 |
| SM_Fleche_Iron | M_Iron_Wrought | 740 |
| SM_Fleche_ShaftLining | M_Stone_Sandstone_Soot | 256 |

Export dropped 1 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) the light-shaft lining starts at z 28.48 (top of the P09 oculus ring) instead of 28.2, so it sits on the ring instead of inside it; (2) the drum is a hollow bored shell (bore af 2.0 below the 36.0 ledge, stage cavity af 3.0), the lantern buttresses project to r 2.5 (0.34 beyond the drum corner) and the pinnacles rise to z ~43.5 beside the spire base; (3) the roof shell (P21) has a hole exactly the footprint of drum + buttresses, so the two parts touch without overlap.
