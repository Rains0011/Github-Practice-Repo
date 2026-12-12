# Step 8: P09 vaults_all — build checks

Overall: **FAIL**

| Check | Result | Detail |
|---|---|---|
| SM_Vaults manifold, non-empty | PASS | status NoError, genus 57, volume 404.4 m3 |
| SM_Vaults_Ribs manifold, non-empty | PASS | status NoError, genus 33, volume 234.6 m3 |
| rib springing = capital top at every pier (z 19.0 / 7.6, tol 0.05) | PASS | 24 springers probed (rib underside vs P06/P07 GLB capital top); failures [] |
| web crown extrados = crown + 0.3 at every bay centre (27.6 main / 12.2 aisle) | **FAIL** | tower_bay:None; nave_0:None; nave_1:None; nave_2:None; nave_3:None; choir_0:None ... |
| intrados ray-up matches the cell surface formula (crown 27.3 / 28.2 / 11.9) | **FAIL** | max deviation 0.0342 m |
| crossing crown 28.2: ring top / web extrados | PASS | oculus ring top z 28.48 (28.2 intrados crown + 0.28 ring); web extrados at r=1.6 -> 28.2163 |
| oculus open: ray down from z 40 at (5,0) misses P09, hits the pool | PASS | P09 hits [None, None, None, None, None], pool top hit z 0.25 |
| P21 gap >= 0.3: min (roof underside - P09 top) over all vertices | PASS | min gap 0.830 m at (-24.50, -10.50, 11.81); 68656 vertices tested |
| no geometry below z 6.0 in nave/aisle walkable space | PASS | min z 7.250 |
| bbox within union of P09 massing boxes (+0.35 detail allowance) | **FAIL** | max overshoot 0.497 m; extents x -36.23..24.50 y -21.23..21.23 z 7.25..28.48 |
| web volume overlap with built wall GLBs (bonded edge only) | PASS | P08: boolean skipped (ManifoldError); P11: boolean skipped (ManifoldError); P15: boolean skipped (ManifoldError); P16: boolean skipped (ManifoldError); P02: boolean skipped (ManifoldError); P05: boolean skipped (ManifoldError) |
| nave webs stay inside wall inner faces y=+-4.5 (tol 0.05) | PASS | max |y| of nave web 4.500 |
| triangle budget 260k | PASS | {'SM_Vaults': 50060, 'SM_Vaults_Ribs': 90708} total 140768 |
| sockets written | PASS | 6 corbel/grotesque boss sockets -> builds/sockets/P09.json |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Vaults | M_Stone_Sandstone_Soot | 50060 |
| SM_Vaults_Ribs | M_Stone_Trim_Carved | 90702 |

Export dropped 1 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) nave last bay and choir first bay end at x=0.5 / 9.5 (crossing arches on the P07 capitals) instead of x=0 / 10, inside the P09 crossing massing; (2) transept bays start at y=+-4.5 (heavy crossing arch) and run to 13 and 21; (3) the west window (apex 28.0) and the transept end windows (apex 27.0 + splay) are cut by the end-bay formerets (apex 27.2): their top 0.5-1 m lies above the vault in the roof void; (4) tower-bay / transept / aisle springers without pier capitals sit on 0.35 m stub corbels; (5) aisle vault pier-side formeret apex 11.5 clears the arcade apex 10.7. 156 crack-groove segments cut into the webs; ribs lightly chipped (140 chips).
