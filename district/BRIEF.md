# District kit: brief and builder guide

This is a lightweight modular kit for a middle-class quarter of the same Victorian Gothic city as the cathedral.

- **Style source:** `../STYLE.md`, whose numbers are measured from the cathedral.
- **Blueprint:** `kit.json`. It lists 49 pieces, each with size, pivot, slots, triangle budget and opening dimensions.
- **Reference views:** `builds/blueprint_elevations.png`.
- **Target hardware:** RTX 3060 12 GB. The cathedral stays the one heavy centrepiece. These pieces are small: silhouette in geometry, detail in normal maps and decals.

## Groups

| Group | Pieces | Script |
|---|---|---|
| A | walls (plain / window / door), corner columns, string / plinth / cornice trim | `src/a_walls.py` |
| B | window and door inserts, glazing (plus broken-glass variants) | `src/b_inserts.py` |
| C | roof slopes, ridge, front cross-gable, dormer, gable end, chimney | `src/c_roofs.py` |
| D | stoop, railings, downpipe, pavement, street lamp, decay props, **textures** (normal maps and decals) | `src/d_street.py`, `src/d_textures.py` |

## Rules for builders (binding)

1. **Read first:** `../STYLE.md`, `kit.json` and `src/dkit.py`. Use `dkit` helpers:
   - `arch_cs`: low-poly pointed arch, n = 6–8.
   - `on_face`, `run_x`, `scaled_profile`.
   - `export_piece`, `check_bbox`, `assemble`, `place_matrix`.
   - Gothic 2D shapes come from `dkit.G` (`cathedral/src/gothic.py`). Do not edit `dkit.py`, `kit.json`, `STYLE.md` or anything under `cathedral/`. If you need a helper, put it in your own script.
2. **Pivot and snapping** follow `STYLE.md` section 8 exactly:
   - The bottom-left corner of the street face is (0,0,0).
   - +X runs along the façade, +Y goes into the building, and the street face is at y = 0. The wall body occupies y ∈ [0, 0.5].
   - Storey pieces have local z = 0 at their storey line. Roof pieces have local z = 0 at the eaves line on the street face.
   - Inserts and decay props that fill an opening use **the same pivot as the wall piece they fill**, so in UE they share its transform.
3. **Sizes** match `kit.json` `size_m` and `opening` values exactly (tolerance 2 mm). Widths are whole metres. Openings are centred at `x_center`.
4. **Budgets.** Each piece must be ≤ its `tri_budget`; `export_piece` checks this. Keep arcs to 6–8 segments and cylinders to 6–8 sides. Do not use `chip()`; decay is props and decals. No fine carving: anything smaller than about 3 cm belongs in the normal map.
5. **Slots.** Use only the cathedral slot names listed for each piece in `kit.json`. Glass is always its own piece (`*_Glass*`).
6. **Manifold.** Every exported solid must be a valid manifold. Each piece must be one connected unit (or a few pieces that touch); nothing may float.
7. **Checks.** Each piece's report must say `all_pass`. Add your own checks to the list passed to `export_piece`, at least:
   - bbox vs `size_m`;
   - opening position and size (ray or bbox probe);
   - inserts fit inside the wall opening with a gap ≤ 5 mm, and do not intersect the wall by more than 1e-4 m³ (use `dkit.load_piece` on group A's GLB when it exists; otherwise check against the `kit.json` numbers);
   - **snap test:** two copies placed side by side at x = 0 and x = width meet face to face. The union volume equals the sum, within 1e-4 m³, and there is no gap at the seam.
8. **Visual verification** is mandatory.
   - For each group, render a lineup and a small assembly with the pieces in context.
   - Write `assemble(...)` → `builds/review/<group>_*.glb`, a views JSON `tools/views_<group>.json`, and run:
     ```bash
     node district/tools/render.js district/tools/views_<group>.json district/builds/renders/<group> <glbs...>
     ```
     Run it from the repo root; all paths are relative to the repo root.
   - The view options are in `cathedral/tools/render/render.html`: `eye`, `at`, `fov`, `ortho`, `clay`, `shadow`, `sunTarget`, `sunDir`, `hemi`, `env`, `bg`, `far`.
   - Coordinates are Z-up metres; `at` and `eye` are in the same frame as the assembly.
   - Open **every** PNG with the Read tool. Fix anything wrong, re-render, then look again.
9. **No git, no memory writes.** Stay in your group's files: your scripts, `builds/<group>/`, `builds/review/<group>_*`, `builds/renders/<group>_*` and `tools/views_<group>.json`. Group D also owns `textures/`.
10. **Final answer** (brief):
    - files written;
    - per-piece triangle counts and pass/fail;
    - deviations from `kit.json` and why;
    - known issues;
    - which renders you inspected.

## Build log

| Step | Result |
|---|---|
| Blueprint | `kit.json` (now 50 pieces), `../STYLE.md` and `builds/blueprint_elevations.png`. The elevation review narrowed windows from 1.4 to 1.2 m. |
| A walls and trim | 20 pieces, 12–268 tris, snap and opening checks pass. String course and cornice pivots sit on the storey line or eaves, so dkit's z≥0 check exempts them. |
| B inserts | 10 pieces, 48–432 tris. They fit A's openings with 1 mm clearance and zero intersection. |
| C roofs | 9 pieces, 40–392 tris. Slopes are 60°, front and rear meet at the ridge, and the gable end closes the profile. After review, the bargeboard was redone as a scalloped rake and `Roof_Slope_3m_GableBay` was added. |
| D street, decay, textures | 13 pieces, 28–2352 tris. There are 4 tileable normal maps and 4 decals. The stoop is 1.6 m wide and the railing pieces run off the street face. |
| Terrace | `src/terrace.py` assembles 3 houses with 194 placements and 36.8k tris. Checks are in `builds/review/terrace_checks.json`, ALL PASS: the wall shell is one body with union volume equal to the sum, inserts are clear of walls, gables and chimneys touch the roof, props are grounded, and stoop rails sit on their stoops. Renders are `builds/renders/terrace_*.png`. |

Some `size_m` values in kit.json are placeholders. The pieces' JSON reports hold the measured bboxes, and those are authoritative.
