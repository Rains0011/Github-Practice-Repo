# Step 17: P26 decay_dressing — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| counts per family | PASS | candles 532, coffins 8, rubble heaps 26, chains 11, cages 8, pews 26 ({'over': 3, 'intact': 15, 'broken': 8}), stands 17 ({'pricket': 9, 'candelabrum': 4, 'banner': 4}), shrouds 4, bones 30, skulls 16 |
| grounded probe worst gap | PASS | 581 floor groups, worst |gap| 0.0188 m, 0 over 0.02 ([]) |
| hanging top-contact worst gap | PASS | 13 attachment points, worst gap 0.0135 m |
| hanging bottom height | PASS | min bottom z 3.86 m (>= 3.0) |
| aisle clearance |y|<2 (z<=0.15) | PASS | 437 verts in strip, max z 0.121 m |
| door clearance 1.5 m | PASS | min distance to a door centre 2.74 m |
| pool clearance (basin, steps, plinth) | PASS | 0 offending verts; rim candles allowed |
| gate clearance x=24, y 6..10.2 (1.5 m) | PASS | 0 verts inside the gate zone |
| off altar platform massing | PASS | 0 verts over platform/altar |
| overlap with structure (piers, walls) <= 0.05 m | PASS | 0 verts deeper than 0.05 m inside wall/pier slices |
| inside interior floor footprint | PASS | 0 verts outside |
| rubble heights | PASS | heaps max 0.55 m (<=0.6), feature heap 1.14 m (<=1.2) |
| every node valid manifold | PASS | 12 nodes, bad: [] |
| tri budget <= 350k | PASS | 221194 tris (pre-export) |
| lights JSON written | PASS | 532 entries == 532 candles |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_P26_Pews_Broken | M_Wood_Door | 6902 |
| SM_P26_Biers | M_Stone_Sandstone_Soot | 1396 |
| SM_P26_Coffins | M_Wood_Door | 644 |
| SM_P26_Bones | M_Bone | 11880 |
| SM_P26_Candles_Iron | M_Iron_Wrought | 6984 |
| SM_P26_Candles_Wax | M_Wax_Candle | 55756 |
| SM_P26_Stands_Iron | M_Iron_Wrought | 1488 |
| SM_P26_Shrouds | M_Cloth_Rotten | 2622 |
| SM_P26_Rubble | M_Stone_Sandstone_Soot | 6814 |
| SM_P26_Rubble_Trim | M_Stone_Trim_Carved | 4864 |
| SM_P26_Cages | M_Iron_Wrought | 19600 |
| SM_P26_Chains | M_Iron_Wrought | 102220 |

Export dropped 2 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Assumptions (P23 not built when this ran): altar platform = half disc r 4.0 east of (24,0) up to z 0.45 and the altar box from parts.json massing are kept clear; candles stand on the floor in a ring around the bottom step. Gate zone x 22.4..25.6, |y| 4.4..11.8 kept clear. Fallen vault rib: P09 has no hole, rib fragments, a boss and rubble are placed in the N aisle bay x -13..-8. Banner-stand shrouds hang from iron cross bars on grounded stands (counted as stand dressing, not 'hanging'). Needs shapely (pip install shapely). Candle 'scale' in P26_lights.json = flame/light scale hint (0.6 stub .. 1.0 tall).
