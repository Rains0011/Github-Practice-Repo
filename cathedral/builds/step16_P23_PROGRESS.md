# Step 16 P23 doors_altar_ironwork - PROGRESS (paused, usage limit)

## Files written (all in cathedral/src, none run end to end yet)
- p23_kit.py: primitives (poly, prism_sz door-local extrude, ext_x, tube via G.sweep, torus, spiral_pts, escutcheon with grotesque face + ring), built-GLB access (built_nodes/built_crop -> Manifold crops of all step*.glb except step16).
- p23_doors.py: lframe, swing, arch_hw, strap (thorned scrolls, studs), groove_cutters, leaf_wood, build_door(op, kind, ajar={'A':deg,'B':deg}). TESTED: builds for main/side/transept, all manifold NoError (iron 2.4k-5.5k tris per leaf, wood 0.2-0.7k).
- p23_altar.py: platform (3 tiers), altar_body (plinth, arcaded body, mensa top z=1.5), reredos (3 cusped niches, gablets, pinnacles), candle_stand, link_template/chain_along/catenary/anchor_lug/hook, corona, gate_pair. UNTESTED (never executed; expect syntax/API bugs, gate_pair has leftover junk lines to tidy).
- Missing: main script src/p23_doors_altar.py (assemble, checks, export_part step 16 PID P23 slug doors_altar_ironwork, sockets builds/sockets/P23.json), views_step16.json, renders.

## Probed facts (church coords)
- D_main (c=-37,0, n=-x): clear 5.0 wide at |y|<2.5 for x -37..-36.25; trumeau |y|<0.3 (plinth |y|<0.4, z<0.5, to x~-36.55); lintel underside z=4.3 for x>-36.78. Leaves plane d in [-0.38,-0.24] (d=-37-x), rect y 0.3..2.5, top 4.3. Wicket cut in leaf B.
- D_side: narrowest reveal d in [-1.0,-0.4], half width 1.6, apex 8.0; leaf plane d[-0.85,-0.70]. d positive = outward.
- D_transept: reveal d in [-0.5,-0.22], half width 2.1, apex 9.0; leaf plane d[-0.45,-0.33].
- Opening arch = G.arch_points exactly; floor top z=0.
- Local door frame u = z x n, so u x z = n.
- Ajar: a single leaf at 25 deg only frees ~0.15 m, so plan is leaf A 25 deg + leaf B ~82 deg (inward); clear ~1.5 m. Pivot offset (0.06 inward, d0-0.06) to keep the swung leaf out of the jamb; verify by boolean vs built_crop. Record as blueprint deviation.
- Choir aisle/ambulatory opening at x=24.0: free y 6.04..10.18 (N), mirror S; headroom >= 7.5. Gates at x=24, hinge on wall side, swing east into ambulatory, ajar leaf ~75 deg (clear >= 1.2).
- Crossing piers (0,+-5),(10,+-5) r=1.2 flats, capital z 5.4-6.1 r 1.5; nave piers r=1.0, capital z 5.5-6. Chains: hanging at crossing pier faces z 4.85->2.9; swags between nave piers (-14,5)-(-7,5), (-21,-5)-(-14,-5) at z~5, sag to bottom >= 2.9. Apse ring columns (26.94,+-4.045),(28.755,+-1.545) r 0.5 to z 19; no apse vault built, chandelier chain top z 14.8 tied with 4 stay rods to columns (end 0.01 short).
- Platform tiers R 4.0/3.95/3.9, west chord x 24/24.45/24.9, tops 0.15/0.30/0.45. Reredos x 27.2..27.6, niches y 0, +-1.05, sill 2.45 (saint sockets, facing -x, scale ~1.5/1.3).

## Next steps
1. Debug p23_altar.py functions one by one (tris per node, manifold status), tidy gate_pair.
2. Write p23_doors_altar.py with checks (leaf fill gap <=0.02 via dilated-outline minus walls, no wall overlap, ajar clearance via rays, heights 0.45/1.5, chain/chandelier bottoms >=2.5 and no overlap with built crops, gate clearance, budget <=150k record deviation), export nodes SM_Doors(M_Wood_Door), SM_Doors_Iron, SM_Altar(PoolMarble), SM_Altar_Trim, SM_Altar_Iron, SM_Altar_Candles, SM_Ironwork, SM_Ironwork_Chains.
3. views_step16.json (main portal exterior, side door ajar from outside, altar from choir, gates, chains in crossing; include builds/step*.glb), render with node tools/render/render.js, inspect PNGs, fix, re-render.
4. Final report per AGENT_GUIDE.
