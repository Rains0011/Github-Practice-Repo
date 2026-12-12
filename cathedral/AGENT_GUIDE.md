# Part-builder guide

Read this before building any part. The project is a neo-gothic revival cathedral for
Unreal Engine 5. The look is Cologne Cathedral in massing, with a gothic-horror mood, and the
finish should match a modern dark-fantasy action game ("souls" quality).

Read `BRIEF.md`, `parts.json` (the blueprint, which is authoritative), `src/geom.py`,
`src/gothic.py` (the shared kit) and `src/p25_pool.py`, a finished part to use as a model.

Do not copy any specific game's assets, layouts or characters. Use the style only.

## Hard rules

1. **Units and frame.** Metres. Z-up, +X east, +Y north. Origin at the footprint's bottom
   centre, floor z = 0. Export with `gothic.export_part`, which converts to glTF Y-up. Keep
   church world coordinates so every part snaps into place at the origin in Unreal.
2. **Stay in your envelope.** Build only your part's ids. The geometry must fill the
   blueprint massing of those parts.
   - Surface detail (mouldings, string courses, hood moulds, crockets) may project at most
     0.35 m beyond a massing face.
   - It must not project into a neighbouring part's massing or into walkable interior space,
     except where an attachment in `parts.json` says "embed".
   - Check this numerically (see Required checks).
3. **Do not edit** `parts.json`, `BRIEF.md`, `src/geom.py`, `src/gothic.py`,
   `tools/render/render.*`, or any other part's files.
   - Put helpers you need in your own script.
   - If the blueprint is wrong or contradictory, make the smallest deviation that works and
     record it under "Blueprint deviations" in your report notes.
4. **No git commands** that change anything: no commit, add, push, checkout or stash. The
   coordinator commits.
5. **Openings are registered, not glazed.**
   - Walls cut window and door openings: pointed arches using `gothic.opening_cutter`, with
     splays and stepped orders where it suits.
   - Register every opening with `gothic.write_openings(PID, [...])`, using family names from
     `parts.json`. Doors use families `D_main`, `D_side` and `D_transept`.
   - Step 15 builds every window's tracery and glass from these registries, and step 16 the
     doors. Do NOT build tracery or glass yourself.
   - Belfry openings are family `W_belfry` (louvres, built in step 15).
6. **Sculpture sockets.** Mark spots for organic sculpture: gargoyles on buttress heads and
   gutters, saints in portal jambs and niches, corbel heads under string courses, chimera
   finials, mourning angels on pinnacle plinths.
   - Write them to `builds/sockets/<PID>.json` as a list of dicts:
     `{name, kind: gargoyle|saint|angel|corbel|chimera, pos: [x,y,z], facing: [x,y,0],
     scale: <approx height in m>}`.
   - Leave a flat seat or niche there. Step 17 places procedural stand-ins in the sockets.
     They can be swapped for real sculpted assets later.
7. **Budgets.** Stay within the part's `tri_budget` in `parts.json` (Nanite triangles).
   Spend triangles on silhouette and shadow depth, not flat walls.
8. **Collision-safe interiors.**
   - The building is fully walkable.
   - Keep floors at z = 0 flat and unobstructed except for deliberate dressing.
   - Arcades, portals and the ambulatory must leave at least 2.2 m clear headroom and at
     least 1.2 m clear width.

## Quality bar

Every part must read as dense, deep and old:

- **Depth.** No flat unbroken wall areas larger than about 3 × 3 m. Use:
  - plinth courses at the foot of walls (`PROFILE_PLINTH`);
  - string courses at sill levels (`PROFILE_STRING_COURSE`);
  - cornices with corbel tables at eaves (`PROFILE_CORNICE`);
  - blind arcading (shallow pointed-arch recesses);
  - deep window reveals with splays and hood moulds;
  - stepped buttress offsets with sloped weatherings (wedge tops), not flat ledges.
- **Verticality.** Gaunt proportions, so stretch things upward when in doubt. Use pinnacles
  (`gothic.pinnacle`, `gothic.spirelet`), gablets, crockets and finials on every buttress,
  gable and parapet corner. Openwork parapets: pierced quatrefoils or trefoil arcading.
- **Gothic-horror accents.** Extra spikes on finials, iron cresting and spikes where iron is
  allowed, and long shadows from heavy projections.
- **Decay.** The building is intact but decayed.
  - Run `gothic.chip()` on stone solids, about 1 chip per 2–4 m² of surface, with sizes
    0.08–0.3 m and distinct seeds.
  - Never chip walkable treads or floors (`keep_above`).
  - Break off the occasional finial tip or pinnacle top, about 1 in 8. Leave the stub.
- **Shared kit, consistent style.** Use `gothic.py`: `arch`/`arch_points`, `opening_cutter`,
  `arch_orders`, `hood_mould`, `sweep` (with `nvec` = outward normal), `straight_course`,
  `pinnacle`, `spirelet`, `gablet`, `crocket`, `finial`, `foil`, `pier_section`, `stacked`
  and `chip`. Manifold booleans are fast, so union freely, but keep each exported node a
  valid manifold.
- **Materials.** Use slot names only, from `gothic.MAT`:
  - `M_Stone_Sandstone_Soot` for wall mass;
  - `M_Stone_Trim_Carved` for mouldings, tracery and carved work (export it as a separate
    node so Unreal can use a trim sheet);
  - `M_Roof_Lead`, `M_Iron_Wrought`, `M_Stone_Floor`, `M_Wood_Door`, `M_Glass_Stained`.

## Deliverables per step

- `src/pNN_<name>.py`: deterministic, runnable as `python3 src/pNN_<name>.py` from
  `cathedral/`. It builds, runs its checks, and exports via `gothic.export_part(step, PID,
  slug, named, checks, notes)`. For two parts in one step, export one GLB per part.
- `builds/stepNN_<PID>_<slug>.glb`. Node names are `SM_<PascalName>`, plus `..._Trim`,
  `..._Iron` and so on per material.
- `builds/stepNN_<PID>_<slug>_report.md`, written by `export_part`, ALL PASS.
- `builds/openings/<PID>.json` and `builds/sockets/<PID>.json` where applicable.
- `tools/render/views_stepNN.json` and `builds/renders/stepNN_*.png`.
  - Render with `node tools/render/render.js tools/render/views_stepNN.json
    builds/renders/stepNN <glbs...>` from `cathedral/`.
  - Include neighbouring parts' GLBs (`builds/step*.glb`, if already built) in at least one
    view so the joints are visible.
  - View options are in `tools/render/render.html`: eye, at, fov, ortho, clay, clip,
    sunTarget, sunDir, shadow (half extent in m, which must cover the part), hide, lights,
    fog, bg, far.

## Required checks (in your script, reported via export_part)

- Each exported node is a valid manifold: `status NoError`, not empty.
- The bbox lies within the union of your massing bboxes (`gothic.massing_bbox`), give or take
  the allowed 0.35 m projection. Report the actual max overshoot.
- Key heights from the blueprint, measured by ray probes (`gothic.probe_down`,
  `gothic.probe`): springings, sills, eaves, parapets, apexes and tops.
- Attachments from `parts.json` that involve your part.
  - Measure against the neighbour's blueprint massing (boxes) if it isn't built yet, or its
    GLB if it is.
  - "touch": the faces coincide within 0.02 m and there is no gap. "embed": overlap > 0.
    "gap>=X": that much clearance.
- Walkable clearance where relevant: probe through arcades, portals and passages at 1.0 m
  and 2.0 m height, and check they are clear.
- Triangle count against budget.
- Openings: registered count matches the blueprint count (`parts.json` P22 families), and
  every opening's cutter really pierces the wall. Probe a horizontal ray through its centre,
  which must hit nothing in your own geometry.

## Visual verification (mandatory, iterate)

Render at least these views:

- exterior 3/4 perspective;
- orthographic elevation;
- interior or section view (use `clip`);
- a close-up on a joint (where your part meets a neighbour).

Read every PNG with the Read tool and compare it against the blueprint. Fix proportion,
alignment, floating pieces, z-fighting, clipping, holes and dull flat areas, then re-render.
Do at least one fix-and-re-render pass, even if only to strengthen detail. In your final
answer, list which renders you inspected and what you fixed.

## Final answer format

Keep it short, around 15 lines. Cover:

- files written;
- check summary (pass/fail);
- tris per node;
- blueprint deviations;
- known issues;
- render filenames to look at.
