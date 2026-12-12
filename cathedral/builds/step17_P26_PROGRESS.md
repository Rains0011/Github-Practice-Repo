# P26 decay_dressing progress (paused at usage limit)

STATUS: research done, NO src/p26_dressing.py written yet, nothing built or rendered.

## Findings
- pip installed shapely and matplotlib (not in requirements.txt). No embree, so trimesh rtree ray casting (slow, batch it).
- GLBs are Y-up. To get Z-up: v -> (x, -z, y); also flip face winding.
- Structure footprints: slice GLBs with m.section(z) -> to_2D -> unary_union(polygons_full) at z 0.3, 1.0, 1.8 (P06,P07,P08,P11,P15,P16,P02,P05). For P20 use only z 1.2 and 2.0 (z 0.3 slice is a bogus filled mass). Floor polygon = slice of step02 floor at z=-0.25. Scratch prototype: /tmp/claude-0/s/134267433131/scratchpad/plan.py.
- Floor top is z=0 everywhere. Pool: centre (5,0), oct flats face axes, rim top 0.45 at apothem 2.0-2.5 (plinth to 2.56), 4 lamp posts at 45/135/225/315 deg, apothem 2.25. Ground-probe against SM_BaptismalPool only (not lamps/water).
- P23 (step16) does not exist: assume altar platform half-disc r=4 east of x=24 at (24,0), top z 0.45 (candles only at r<=3.0); altar box x 26-27.2, y +-1.5, top 1.5. Assume gates zone x 23-25.5, |y| 5.2-10.5.
- Vault underside probes (ray up from z=2.5): nave bosses (-17.5,0) z 26.76, (-3.25,0) 26.76; choir (13.25,0); transept (5,+-17); aisle boss bays (x -24.5,-17.5,-10.5,-3.5,13.5,20.5 at y=+-8) first hit ~11.5-11.6. Use 5-point spread check <=0.02 and attach at that z.
- Doors: D_main (-37,0) w5; D_side (-37,+-9.5) w3.2; D_transept (5,+-21.5) w4.2.
- Aisles: y 5.8..10.5 (walls inner face 10.5). Piers at y=+-5, x -21,-14,-7,17,24 (r~0.9-1.0); crossing piers (0|10, +-5) af 2.4.
- manifold3d API: trim_by_plane keeps the +normal side; CrossSection.revolve(quality, revolve_degrees) revolves about Y into Z axis; extrude has scale_top; warp_batch exists.
- render.html: V.lights [{p:[x,y,z],color,intensity,range}], V.fog (FogExp2 density, colour V.bg), V.hemi, V.env, sunIntensity for darkness.

## Design decided (to implement)
Placement by shapely regions (floor minus structure minus aisle strip |y|<2.25 x -37..24 minus pool zone minus door discs r>=1.5 minus platform minus gates), occupancy polygon updated in order: pews, coffins, stands, heaps, candle clusters, bones. Families/nodes: SM_P26_Rubble, _Rubble_Trim, Candles_Wax, Candles_Iron, Stands_Iron (banner stands with shroud), Coffins, Biers, Chains, Cages, Bones, Shrouds, Pews_Broken. Coffins: 5 chapels + 2 aisles + 1 tipped in N transept; hexagonal plan; skeletons in 2 open. Chains: torus links pitch 0.092, alternate 90 deg, top collar touching vault, cage bottoms >=3 m; swags between aisle bosses. Heaps via heightmap drop, <=0.6 m, feature heap <=1.2 m at (-10.5,9.3) N aisle with rib fragments. Pews x -26.5..-2.2 step 1.15, y 2.3..4.1 each side, hull-overlap rejection. Candles ~450 (altar, rim, pool ring, piers, stands, coffins, chapels), lights JSON builds/sockets/P26_lights.json. Checks: counts, grounded gap (probe floor+pool), hang top gap and min bottom, aisle strip (vertex z<=0.15), door, pool, structure overlap (vertex-in-polygon buffer -0.05), tri budget<=350k, lights written.

## Next steps
1. Write src/p26_dressing.py per the design; run; fix.
2. Write tools/render/views_step17_P26.json (dark, fog, subset of lights nearest camera, <=24) and render 6 views; inspect each with Read; iterate.
3. Final report in AGENT_GUIDE format. Deviations to state: P23 absent (assumed platform/gates), no hole in P09 for fallen rib, shapely dependency.
