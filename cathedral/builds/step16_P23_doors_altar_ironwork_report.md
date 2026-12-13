# Step 16: P23 doors_altar_ironwork — build checks

Overall: **FAIL**

| Check | Result | Detail |
|---|---|---|
| manifold SM_Doors | PASS | NoError, 3098 tris, vol 17.451 |
| manifold SM_Doors_Iron | PASS | NoError, 39836 tris, vol 0.210 |
| manifold SM_Altar | PASS | NoError, 2718 tris, vol 12.190 |
| manifold SM_Altar_Trim | PASS | NoError, 16506 tris, vol 5.044 |
| manifold SM_Altar_Iron | PASS | NoError, 2236 tris, vol 0.012 |
| manifold SM_Altar_Candles | PASS | NoError, 576 tris, vol 0.010 |
| manifold SM_Ironwork | PASS | NoError, 17642 tris, vol 0.658 |
| manifold SM_Ironwork_Chains | PASS | NoError, 23106 tris, vol 0.237 |
| fill D_main [-37.0, 0.0] gap<=0.02 | **FAIL** | unfilled ring volume 0.04187 m3 (0 = leaves touch/within 2 cm of reveal everywhere) |
| no wall intersection D_main [-37.0, 0.0] | PASS | overlap 0.000000 m3 |
| fill D_side [-37.0, 9.5] gap<=0.02 | **FAIL** | unfilled ring volume 0.05077 m3 (0 = leaves touch/within 2 cm of reveal everywhere) |
| no wall intersection D_side [-37.0, 9.5] (ajar) | PASS | overlap 0.000002 m3 |
| ajar clearance D_side [-37.0, 9.5] | **FAIL** | clear width 1.12 m (s -0.04..1.08), tested z up to 2.2 m |
| fill D_side [-37.0, -9.5] gap<=0.02 | **FAIL** | unfilled ring volume 0.05077 m3 (0 = leaves touch/within 2 cm of reveal everywhere) |
| no wall intersection D_side [-37.0, -9.5] | **FAIL** | overlap 0.000249 m3 |
| fill D_transept [5.0, 21.5] gap<=0.02 | **FAIL** | unfilled ring volume 0.04690 m3 (0 = leaves touch/within 2 cm of reveal everywhere) |
| no wall intersection D_transept [5.0, 21.5] (ajar) | PASS | overlap 0.000001 m3 |
| ajar clearance D_transept [5.0, 21.5] | PASS | clear width 1.66 m (s -0.10..1.56), tested z up to 2.2 m |
| fill D_transept [5.0, -21.5] gap<=0.02 | **FAIL** | unfilled ring volume 0.04690 m3 (0 = leaves touch/within 2 cm of reveal everywhere) |
| no wall intersection D_transept [5.0, -21.5] | **FAIL** | overlap 0.000403 m3 |
| platform height 0.45 | PASS | probe 0.45 |
| platform steps 0.15/0.30/0.45 | PASS | treads [0.15, 0.3, 0.45] |
| mensa height 1.5 | PASS | probe 1.5 |
| altar+platform within P23 massing (<=0.35 overshoot) | PASS | max overshoot 0.000 m |
| reredos x 27.2..27.6 (+0.35 detail) | PASS | x 26.94..27.66, top z 7.35, y +-1.80 |
| no overlap with apse columns/floor: platform+altar | **FAIL** | overlap 0.004382 m3 |
| no overlap with apse columns/floor: reredos | PASS | overlap 0.000000 m3 |
| no overlap with apse columns/floor: candle stands | PASS | overlap 0.000000 m3 |
| no overlap with apse columns/floor: candle stands wax | PASS | overlap 0.000000 m3 |
| bottom >= 2.5 m: chains+chandelier | PASS | lowest point z 2.77 |
| bottom >= 2.5 m: corona wax | PASS | lowest point z 8.72 |
| no intersection with built GLBs: chains+chandelier | **FAIL** | overlap 0.000444 m3 (anchor lugs touch only) |
| chandelier chain top z | PASS | top z 14.92; hub ring z 8.6 |
| chandelier clear of apse arcade/vault | PASS | no overlap with apse arcade nodes in z 8..16 |
| gate screen N no overlap with piers/walls/vault | **FAIL** | overlap 0.001127 m3, spans y 6.04..10.16, top z 5.75 |
| gate clearance N (one leaf ajar) | PASS | clear width 1.34 m y 8.10..9.44, headroom to 2.2 m |
| gate screen S no overlap with piers/walls/vault | **FAIL** | overlap 0.001127 m3, spans y -10.16..-6.04, top z 5.75 |
| gate clearance S (one leaf ajar) | PASS | clear width 1.34 m y -9.44..-8.10, headroom to 2.2 m |
| triangle budget (<=90k accepted, blueprint 60k) | **FAIL** | 105718 tris total |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Doors | M_Wood_Door | 3098 |
| SM_Doors_Iron | M_Iron_Wrought | 39756 |
| SM_Altar | M_Stone_PoolMarble | 2718 |
| SM_Altar_Trim | M_Stone_Trim_Carved | 16506 |
| SM_Altar_Iron | M_Iron_Wrought | 2236 |
| SM_Altar_Candles | M_Wax_Candle | 576 |
| SM_Ironwork | M_Iron_Wrought | 17642 |
| SM_Ironwork_Chains | M_Iron_Wrought | 23106 |

Export dropped 9 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Deviations: ajar doorways use leaf A at 25 deg and leaf B at 82 deg (a lone 25 deg leaf frees <0.4 m); triangle budget above the blueprint 60k; altar marble/steps are inside the P23 massing.
