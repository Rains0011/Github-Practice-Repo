# P24 sculpture_standins - PROGRESS (paused at usage limit)

## Files (all runnable; run `python3 src/p24_sculpture.py` from cathedral/, ~16 s)
- src/p24_kit.py   primitives (ell, ball, limb, cone, cube, plate, loft, robe, pivot_rot)
- src/p24_figs.py  builders gargoyle/chimera/saint/angel/corbel(var, dmg) in unit space (x=facing, z up, back plane x=0)
- src/p24_sculpture.py  sockets load, masters cache, fit (place), spigot, instance, door nudge, checks, export_part
- tools/render/views_step17_P24.json currently only has garg_chevet / garg_close test views
- builds/renders/scratch_p24_lineup.glb is a test lineup (rebuild in script later)
- Output builds/step17_P24_sculpture_standins.glb + _report.md exist (report currently FAIL)

## Status (last run): 259 sockets (not 277) -> 259 nodes
PASS: node count, manifold, size ratio 0.90-1.38. FAIL: attachment (85 bad, 21 no host hit), door intrusion (P05_saint_trumeau), tris 514k > 400k.
Gargoyle close-up on P20 reads well (crouching beast, claws on slab) but slab hangs unsupported.

## Known bugs / next steps
1. BUG in place(): attach gap = after shifting org by (xsurf-0.02), the vertical fit for gargoyles
   (surface_below -> org[2]+=dz) and/or xsurf from first-hit logic is wrong when the wall is BEHIND pos:
   debug showed P08_gargoyle_N_-21 xsurf=-0.025 although raw probes show wall at -0.25..-0.4 (median of mixed z samples,
   and surface_along window picks different surfaces); the probe then reports gap 0.255. Use the MAX x (outermost) of
   hits per z-row or only samples at gargoyle z in [-0.05,0.05]; also hits at rel -0.25 (z<=0) vs -0.4 (z>=0.1).
   Fix then re-check; hits list for P02 gargoyles shows two surfaces (-0.17 and +0.24) -> choose surface nearest pos.
2. Tri budget: 514k. Gargoyle ~2.65k, chimera 2.5k, angel 2.5k, saint 1.7k, corbel 0.85k. Need ~-25%: add detail
   factor (lower seg for ell/ball/limb, esp. gargoyle head/claws/spine; high gargoyles z>25 coarser).
3. Gargoyle: add wedge bracket under slab (hull back box z -0.45..0 to front z -0.1..0) and enlarge spigot z-range; lower the wing
   tips (currently look like horns).
4. Door check: P05_saint_trumeau sits in the door clear region (trumeau is mid-door; exempt or nudge/skip rule with note).
   6 statues nudged sideways already.
5. 21 sockets with no host hit (angels P05_angel_gable_*, P16 saint jamb, boss_aisleN_nave2_c...): need fallback fit
   (accept lo/hi window larger, or place at pos with spigot only) and report as deviations.
6. Not yet done: renders (P20 chevet row, P16 transept saints, P05 west portal saints/angels, P08 corbels from below,
   P03 chimeras, lineup of each kind on ground plane) + Read-inspect each; glass check implementation untested on real hits.
7. Final answer format per AGENT_GUIDE.md.
