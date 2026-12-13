# Step 16: P23 doors_altar_ironwork — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold SM_Doors | PASS | NoError, 3098 tris, vol 17.451 |
| manifold SM_Doors_Iron | PASS | NoError, 33142 tris, vol 0.274 |
| manifold SM_Altar | PASS | NoError, 2726 tris, vol 12.180 |
| manifold SM_Altar_Trim | PASS | NoError, 16506 tris, vol 5.044 |
| manifold SM_Altar_Iron | PASS | NoError, 2236 tris, vol 0.012 |
| manifold SM_Altar_Candles | PASS | NoError, 576 tris, vol 0.010 |
| manifold SM_Ironwork | PASS | NoError, 12220 tris, vol 0.636 |
| manifold SM_Ironwork_Chains | PASS | NoError, 17046 tris, vol 0.214 |
| fill D_main [-37.0, 0.0] gap<=0.02 | PASS | opening volume not covered by a leaf within 2 cm: 0.00002 m3 |
| no wall intersection D_main [-37.0, 0.0] | PASS | overlap 0.000000 m3 |
| fill D_side [-37.0, 9.5] gap<=0.02 | PASS | opening volume not covered by a leaf within 2 cm: 0.00000 m3 |
| no wall intersection D_side [-37.0, 9.5] (ajar) | PASS | overlap 0.000003 m3 |
| ajar clearance D_side [-37.0, 9.5] | PASS | clear width 1.38 m (s -0.10..1.28), tested z up to 2.2 m |
| fill D_side [-37.0, -9.5] gap<=0.02 | PASS | opening volume not covered by a leaf within 2 cm: 0.00000 m3 |
| no wall intersection D_side [-37.0, -9.5] | PASS | overlap 0.000019 m3 |
| fill D_transept [5.0, 21.5] gap<=0.02 | PASS | opening volume not covered by a leaf within 2 cm: 0.00000 m3 |
| no wall intersection D_transept [5.0, 21.5] (ajar) | PASS | overlap 0.000000 m3 |
| ajar clearance D_transept [5.0, 21.5] | PASS | clear width 1.98 m (s -0.18..1.80), tested z up to 2.2 m |
| fill D_transept [5.0, -21.5] gap<=0.02 | PASS | opening volume not covered by a leaf within 2 cm: 0.00000 m3 |
| no wall intersection D_transept [5.0, -21.5] | PASS | overlap 0.000053 m3 |
| platform height 0.45 | PASS | probe 0.45 |
| platform steps 0.15/0.30/0.45 | PASS | treads [0.15, 0.3, 0.45] |
| mensa height 1.5 | PASS | probe 1.5 |
| altar+platform within P23 massing (<=0.35 overshoot) | PASS | max overshoot 0.000 m |
| reredos x 27.2..27.6 (+0.35 detail) | PASS | x 26.94..27.66, top z 7.35, y +-1.80 |
| no overlap with apse columns/floor: platform+altar | PASS | overlap 0.000000 m3 |
| no overlap with apse columns/floor: reredos | PASS | overlap 0.000000 m3 |
| no overlap with apse columns/floor: candle stands | PASS | overlap 0.000000 m3 |
| no overlap with apse columns/floor: candle stands wax | PASS | overlap 0.000000 m3 |
| bottom >= 2.5 m: chains+chandelier | PASS | lowest point z 2.77 |
| bottom >= 2.5 m: corona wax | PASS | lowest point z 8.72 |
| no intersection with built GLBs: chains+chandelier | PASS | overlap 0.000017 m3 (anchor lugs touch only) |
| chandelier chain top z | PASS | top z 14.92; hub ring z 8.6 |
| chandelier clear of apse arcade/vault | PASS | no overlap with apse arcade nodes in z 8..16 |
| gate screen N no overlap with piers/walls/vault | PASS | overlap 0.000000 m3, spans y 6.09..10.16, top z 5.75 |
| gate clearance N (one leaf ajar) | PASS | clear width 1.32 m y 8.12..9.44, headroom to 2.2 m |
| gate screen S no overlap with piers/walls/vault | PASS | overlap 0.000000 m3, spans y -10.16..-6.09, top z 5.75 |
| gate clearance S (one leaf ajar) | PASS | clear width 1.32 m y -9.44..-8.12, headroom to 2.2 m |
| triangle budget (<=90k accepted, blueprint 60k) | PASS | 87550 tris total |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Doors | M_Wood_Door | 3098 |
| SM_Doors_Iron | M_Iron_Wrought | 33062 |
| SM_Altar | M_Stone_PoolMarble | 2726 |
| SM_Altar_Trim | M_Stone_Trim_Carved | 16506 |
| SM_Altar_Iron | M_Iron_Wrought | 2236 |
| SM_Altar_Candles | M_Wax_Candle | 576 |
| SM_Ironwork | M_Iron_Wrought | 12220 |
| SM_Ironwork_Chains | M_Iron_Wrought | 17046 |

Export dropped 9 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Deviations: ajar doorways use leaf A at 30 deg and leaf B at 90 deg (a lone 25-30 deg leaf frees <0.5 m); gates: one leaf ajar 75 deg; chandelier chain top is tied by 4 stay rods to the apse columns because no apse vault exists; saint sockets in builds/sockets/P23.json; triangle budget above the blueprint 60k; altar marble/steps are inside the P23 massing.
