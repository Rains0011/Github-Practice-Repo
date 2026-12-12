# BRIEF — Neo-Gothic Revival church with immersion pool (Unreal Engine 5)

Status: **blueprint v0.1, no mesh built yet.** The numeric source of truth is `parts.json`.
`tools/blueprint_views.py` checks it and draws the orthographic massing views in `refs/`.

```
python3 tools/blueprint_views.py   # checks -> refs/checks.md, views -> refs/*.svg (exit 1 if any check fails)
node tools/svg_to_png.js           # refs/*.svg -> refs/*.png
```

## 1. Intent

A walk-in, fully enterable neo-gothic church for Unreal Engine 5. It combines **Cologne Cathedral's**
architecture with a **gothic-horror** mood: soot-black stone, gaunt verticality, a forest of spikes,
wrought iron, and amber/oxblood glass. Inside, at the crossing, is a **sunken octagonal baptismal
immersion pool** that an adult can step into, stand in at chest depth, sit in or lie in. It's lit
from above through an oculus and the flèche lantern.

The design borrows the style, not any specific game's assets, characters or level layouts.

### What's taken from each reference

| Cologne Cathedral (real building) | Used here |
|---|---|
| Twin west towers with openwork octagonal spires and cross-flower finials; towers ≈ building length | 2 towers to 84 m on an 80 m long building |
| Basilica with aisles, steep 60° lead roof, ridge cresting | Single aisles (Cologne has double; scaled for a game space), 60° roof |
| Chevet: apse, ambulatory, radiating chapels | Half-decagon apse, ambulatory R 11 m, 5 radiating chapels |
| Flying buttresses with crocketed pinnacles | Single-tier flyers at every bay, pinnacles on every buttress |
| Soot-blackened sandstone | Base material `M_Stone_Sandstone_Soot` (#2b2825) |

| Gothic-horror mood | Used here |
|---|---|
| Gaunt, too-tall proportions | Nave vault 27.3 m on a 9 m interior width (3:1), apse arcades 2.1 m wide × 10.7 m tall |
| Spikes everywhere | Pinnacles on every buttress, parapet, turret and belfry corner; iron ridge cresting |
| Iron and lamplight | Wrought-iron gates, lamp posts on the pool rim, strap-hinged doors |
| Dark water as a ritual focus | Near-black water with an optional oxblood tint parameter |

## 2. Units, axes, origin

- **1 unit = 1 m.** glTF export is in metres; UE's importer converts to centimetres.
- **Z-up, +X = east** (altar end), **+Y = north**. The west façade faces −X.
- **Origin = bottom-center of the footprint bounding box, at floor/ground level (z = 0).** The checker verifies this.
- **Global bbox:** x −40…40, y −24…24, z −1.3…84.0 (80 × 48 × 85.3 m). Only the pool basin goes below z = 0.
- Walls carry a 0.5 m foundation course below z = 0 to seal against the slab edge.

## 3. Key levels (m)

| Level | z |
|---|---|
| Floor | 0.0 |
| Pool basin floor / water / rim top | −1.0 / +0.25 / +0.45 |
| Arcade springing / apex | 6.0 / 10.7 |
| Aisle vault crown / aisle eaves / aisle roof high edge | 11.9 / 12.5 / 14.0 |
| Triforium band | 11.5–14.0 |
| Clerestory sill / window apex | 14.5 / 25.5 |
| Main vault springing / crown (crossing crown) | 19.0 / 27.3 (28.2) |
| Main eaves (behind parapet) / ridge | 28.6 / 37.26 |
| Tower parapet / belfry top / spire tip / finial | 45.0 / 56.0 / 81.0 / 84.0 (spire raised from 74 / 77 during the build for slenderer, Cologne-like proportions) |
| Flèche finial | 56.0 |

Roof rule: ridge = eave + half-span × tan 60°. All gables pass this check. Gable walls stand
1.1 m proud of the roof as parapet gables.

## 4. Plan grid

- Nave pier lines y = ±5 (10 m centres, 9 m clear). Aisle outer walls at y = ±11 (wall 1 m).
- Nave: tower bay x −36…−28, then 4 bays of 7 m (piers at x −21, −14, −7). Crossing x 0…10. Choir 2 bays (pier x 17), apse centre (24, 0).
- Transept arms reach y = ±22 (turrets ±24). Transept wall centrelines lie on the crossing pier lines, so transept width = nave width.
- West towers: 10 × 10 m at x −38…−28, y ±4.5…±14.5, with stepped corner buttresses.

## 5. Components (build order; one component per step)

Triangle budgets assume Nanite for opaque masonry. Water and glass are separate non-Nanite meshes.

| Step | ID | Component | Bbox size w×d×h (m) | Tri budget |
|---|---|---|---|---|
| 1 | P25 | **Baptismal pool** (rim, basin, steps, ledge, water, lamp posts) | 5.0 × 5.0 × 1.75 | 40k + water 2k |
| 2 | P01 | Floor slab (octagonal pool cut, chapel floors) | 70 × 42 × 0.5 | 20k |
| 3 | P06, P07 | Piers: nave/choir/apse clustered piers, crossing piers | — | 160k + 80k |
| 4 | P08 | Nave and choir walls (arcade, triforium, clerestory, parapet, flyer strips) | 52 × 12.6 × 29.8 | 240k |
| 5 | P11 | Aisle outer walls | 52 × 23 × 13.5 | 80k |
| 6 | P15, P16 | Transept side walls; transept end façades (rose window, turrets) | 16 × 48 × 44 | 120k + 600k |
| 7 | P20 | Apse, ambulatory, 5 radiating chapels, apse buttresses | 16.75 × 31.2 × 29.2 | 320k |
| 8 | P09 | All rib vaults (crossing vault with 2 m oculus) | 60 × 42 × 20.6 | 260k |
| 9 | P02 | West tower bases | 12 × 33 × 50 | 700k |
| 10 | P05 | West façade centre (main portal, wimperg, west window, gable) | 3 × 9 × 38.4 | 400k |
| 11 | P03 | Octagonal belfries and corner pinnacles | 8.8 × 27.8 × 16 | 240k |
| 12 | P04 | Openwork spires and finials | 8 × 27 × 21 | 500k |
| 13 | P13, P14 | Aisle buttresses, flying buttresses (incl. radial apse flyers) | — | 160k + 120k |
| 14 | P21, P18 | Roofs and cresting; crossing flèche and light shaft | — | 60k + 80k |
| 15 | P22 | Window tracery generator and glass (8 families, 67 openings) | — | 400k + glass 10k |
| 16 | P23 | Doors, high altar and platform, iron gates | — | 60k |
| 17 | — | UE packaging: merge/split, collision, material instances, test map | — | — |

Total is about 4.65 M Nanite triangles, which is normal for a Nanite hero building.

### Hero component: the pool (P25)

- Octagon at the crossing centre (5, 0). Rim: outer across-flats 5.0, inner 4.0, top +0.45.
- Water surface +0.25, basin floor −1.0, so the water is **1.25 m deep**.
- Entry on the nave (west) side over the rim, then 3 steps: tops 0.0, −0.35, −0.70, each 0.4 deep and 1.6 wide.
- Seat ledge on the east flat, top −0.35, 0.4 deep (raised from −0.55 in step 1: at −0.55 a seated adult had water at eye level). Water stands 0.60 m above the seat, about shoulder height.
- Clear basin floor: 2.4 m (x) × 4.0 m (y).

Verified in `refs/checks.md`:

- A standing adult (1.80 m capsule) has water at 1.25 m, which is chest height.
- A 0.5 × 1.8 m lying footprint fits inside the octagon, clear of the steps and ledge.
- Crossing piers are at least 1.28 m from the rim on every side.

Light comes through a 2 m oculus in the crossing vault, up a shaft to the glazed flèche lantern (z 36–41).
In UE, add a Rect/Spot light in the lantern and a volumetric-fog light shaft.

## 6. Materials (UE slots)

`M_Stone_Sandstone_Soot`, `M_Stone_Trim_Carved` (trim sheet), `M_Stone_Floor`, `M_Stone_PoolMarble`,
`M_Roof_Lead`, `M_Iron_Wrought`, `M_Glass_Stained` (translucent, emissive param), `M_Wood_Door`,
`M_Water` (Single Layer Water or translucent; tint param). Colours and texel density are in `parts.json → materials`.
Tiling surfaces use 512 px/m and trim sheets use 1024 px/m. Grime goes in a vertex-colour mask.

## 7. Unreal Engine export spec

- **Format:** glTF 2.0 binary (`.glb`), one static mesh per component, named `SM_<Name>`, with the pivot at the component's
  logical point and a shared world offset so that everything snaps to (0, 0, 0). A combined `SM_Church_Combined.glb` is
  also exported for quick placement. (FBX needs Blender, which isn't installed here. UE5 imports glTF natively.)
- **Nanite:** on for all opaque masonry, roofs and iron. **Off** for `SM_*_Water` and `SM_*_Glass` (translucent).
- **Collision:** simple convex hulls for walls, piers, steps and rim (`UCX_` prefix). Floors and stairs use boxes.
  Water has no blocking collision; use a Physics Volume (water) or a Water Body for swimming.
- **Lighting:** built for Lumen. Lightmap UVs only if a baked-lighting variant is wanted.
- **Scale test:** a UE Mannequin (1.8 m) is placed in the pool and at the west portal in the test map.

## 8. Toolchain and verification loop (per step)

1. Generate the component procedurally in Python (`numpy` + `trimesh` + `manifold3d` for booleans such as
   window cut-outs and the slab's pool hole). Architecture is hard-surface and parametric, so code is the right tool.
2. Run the checks: the component's bbox against `parts.json`, attachment contacts with neighbours that already exist,
   no unintended clipping, and the triangle count against budget.
3. Render screenshots with three.js in headless Chromium: front ortho, 3/4 perspective, and a close-up on joints.
   Inspect them against the blueprint and fix before moving on.
4. Save `builds/stepNN_<id>.glb` plus the script version. Commit.

**Meshy** (the 3D generator) fits the *organic* props: hooded statues for niches, gargoyles, tympanum relief
figures and angel finials. It doesn't fit the building shell. A text-to-3D cathedral would be a closed shell
with no usable interior, uncontrolled dimensions and no walk-in pool. This session's network policy also
currently **blocks `api.meshy.ai`**. To use Meshy for props later, allow that host (and `www.meshy.ai` for login)
in the cloud environment's Network access settings.

## 9. Reference views

`refs/` holds orthographic massing views generated from `parts.json`:

- `blueprint_plan_top`
- `blueprint_elev_west`
- `blueprint_elev_south`
- `blueprint_section_long`
- `blueprint_axo_sw`
- `blueprint_pool_plan`
- `blueprint_pool_section`

These are proportion checks of the numbers. Any real-world reference images (Cologne elevations, mood
images) should go in `refs/input/`, and they'll be compared against these views before mesh work starts.

## 10. Open decisions (defaults in brackets)

1. **Scale** [80 m long, 84 m towers, close to Cologne's own tower-to-length ratio]. It could be scaled to about 60%
   for a smaller "parish" church.
2. **Pool location** [centre of the crossing, under the oculus]. Alternative: an axial chapel or a separate baptistery.
3. **Interior completeness** [fully enterable nave, aisles, transept, choir, ambulatory; towers hollow but closed above the ground floor].
4. **Organic props via Meshy** [deferred; needs `api.meshy.ai` allowed].

## Build log

| Step | Part | Backup | Checks | Renders |
|---|---|---|---|---|
| 1 | P25 baptismal pool | `builds/step01_P25_pool.glb` (+ `step01_context.glb`, render-only) | `builds/step01_P25_report.md`, all pass | `builds/renders/step01_*.png` |

Rebuild and re-render a step:

```bash
pip install -r requirements.txt && (cd tools/render && npm install)
python3 src/p25_pool.py
node tools/render/render.js tools/render/views_step01.json builds/renders/step01 builds/step01_P25_pool.glb builds/step01_context.glb
```
