# City style sheet: Victorian Gothic (from the cathedral)

This sheet keeps every new building consistent with the cathedral in `cathedral/`. Every number in the **Cathedral** columns is measured from the cathedral's scripts and registries: `cathedral/src/gothic.py`, `cathedral/parts.json` and `cathedral/builds/openings/*.json`. The **Domestic** columns are the scaled-down rules for ordinary city buildings. They are used by the district kit in `district/`.

Units are metres, Z up, 1 unit = 1 m. Unreal imports glTF Y-up; see `cathedral/UE_IMPORT.md`.

## 1. Character

- **Gaunt verticality.** Windows are taller than they are wide (at least 2:1). Roofs are steep, and gables, finials and chimneys break the skyline.
- **Soot-blackened sandstone, wet stone, black wrought iron.** Glazing is amber, oxblood and cold teal.
- **Pointed arches everywhere.** No round arches, and no flat-headed openings on show façades. Flat lintels are allowed only at the back and on service doors.
- **Decay is added, not built in.** The cathedral is intact but decayed: soot, broken panes, cracked flags, rubble. Domestic pieces stay clean. Decay goes on as separate props and decals (section 9).
- **Inspiration, not a copy.** The look follows the Gothic Revival and Cologne Cathedral. No specific game's assets, characters or level layouts are reproduced.

## 2. Arches

All arches are **two-centred pointed arches**, built with `gothic.arch(w, spring, apex, sill)` in `cathedral/src/gothic.py`. Each side is an arc whose centre lies on the springing line. The radius is `R = (a² + rise²) / 2a`, where `a = w/2`.

| Rule | Cathedral (measured) | Domestic |
|---|---|---|
| Rise / span (`(apex − spring) / w`) | 0.94 (aisle 0.941, clerestory 0.935, side door 0.938) | **0.94** for windows and doors |
| Steeper accent arches | 1.0–1.07 (chapel, tower, belfry); 1.35 (flèche lights) | 1.0–1.35 for dormers, gable lights and porch arches |
| Opening proportion (total height / width) | 2.4–5 | 2.0–2.6 |
| Segments per arc | 18–20 | **6–8** (normal maps carry the smoothness) |

## 3. Openings

**Cathedral families** (from `cathedral/builds/openings/*.json`):

| Family | Width | Sill | Spring | Apex | Wall depth | Lights |
|---|---|---|---|---|---|---|
| W_aisle | 3.4 | 2.5 | 7.3 | 10.5 | 1.0 | 3 |
| W_clerestory | 4.6 | 14.5 | 21.2 | 25.5 | 1.0 | 4 |
| W_chapel | 1.8 | 3.0 | 8.2 | 10.0 | 0.8 | 2 |
| W_belfry | 1.6 | 47.0 | 52.82 | 54.5 | 0.8 | louvres |
| D_side | 3.2 | 0.0 | 5.0 | 8.0 | 2.0 | 3 orders |
| D_main | 5.0 | 0.0 | 6.0 | 10.5 | 2.0 | 5 orders, trumeau |

**Domestic rules:**

- **Window.** 1.2 m wide, at least 2:1 tall, two lights split by a 0.10 m mullion, with a pierced circle (or quatrefoil) in the head. The sill sits 0.6 m above the floor on upper storeys and 0.8 m on the ground floor (z 1.8 from the street). Spring and apex: ground 3.1 / 4.228; upper storey +2.0 / +3.128.
- **Door.** 1.2 m wide, threshold on the top step of the stoop, with a single-light pointed transom over the leaf.
- **Reveal.** The window frame is set back **0.12 m** from the wall face. The cathedral sets its tracery 0.25–0.34 m back in 0.35–1.0 m walls; the domestic setback scales that down.
- **Head.** Every opening on a show façade gets a hood mould (drip profile) and a projecting stone sill.

## 4. Walls, storeys and grid

| Rule | Cathedral | Domestic |
|---|---|---|
| Wall thickness | 1.0 (nave, aisles, transepts); 0.8 (chapels) | **0.5** (all façade, party and gable walls) |
| Parapets | 0.5 thick, 1.2–1.5 high | 0.3 thick, 0.9 high (optional) |
| Bay | 7.0 m (nave bay lines) | **3.0 m** (one window or door bay) |
| Storeys | arcade 0–10.7, clerestory 14.5–25.5 | ground **0–4.5** (includes a 1.0 m raised plinth), upper storeys **3.5** each |
| Floor levels | 0.0 | ground floor **1.0**, first **4.5**, second **8.0**; eaves **11.5** |
| Roof pitch | **60°** (ridge = eave + half-span · tan 60°) | **60°** |
| House depth | none | **8.0 m** outer to outer. Half-span 4.0, roof rise 6.93, slope length exactly **8.0** |

**Grid.**
- Pieces snap on a **1.0 m horizontal grid**. Widths are 1, 2 or 3 m.
- Vertically they snap to the storey lines: 0, 4.5, 8.0, 11.5.
- A string course sits on every storey line. It hides the texture seam where storeys meet.
- UVs are box-projected at **1 UV = 1 m** in each piece's local frame. Pieces placed on integer metres therefore continue the wall texture without seams.

## 5. Trim profiles

These are the 2D sections from `cathedral/src/gothic.py`, given as (out-of-wall, up) points in metres. Domestic trim uses the same shapes scaled by about **0.6**, with fewer points (normal maps carry the rest).

| Profile | Cathedral points | Domestic use |
|---|---|---|
| `PROFILE_STRING_COURSE` | (-0.05,-0.12) (0.10,-0.12) (0.16,-0.05) (0.16,0) (0.10,0.06) (-0.05,0.06) | Storey band, 0.10 deep × 0.11 high |
| `PROFILE_DRIP` | (-0.05,-0.10) (0.06,-0.10) (0.14,-0.02) (0.14,0.04) (0,0.10) (-0.05,0.10) | Hood moulds over openings |
| `PROFILE_PLINTH` | (-0.05,0) (0.30,0) (0.30,0.35) (0.18,0.55) (0.18,0.62) (-0.05,0.62) | Plinth: a 0.18 projection with a chamfered top at 1.0 m |
| `PROFILE_CORNICE` | (-0.05,-0.30) (0.05,-0.30) (0.18,-0.15) (0.22,0) (0.32,0.05) (0.32,0.15) (-0.05,0.15) | Eaves cornice, 0.20 deep |

- **Projection.** Trim may project at most **0.25 m** from the wall face. The cathedral rule is 0.35 m.
- **Ornament.** Crockets, finials and pinnacles use the cathedral's proportions but only appear on gables, dormers and chimneys, at 1–3 per façade. On the cathedral they are everywhere.

## 6. Stone and other materials: material slots

The district uses **exactly the cathedral's slot names**. New looks such as brick or slate are made as material instances in the same slot, so one master material per slot drives the whole city.

| Slot | Cathedral use | Domestic use |
|---|---|---|
| `M_Stone_Sandstone_Soot` | All masonry | Façade, party and gable walls; chimneys. Use an instance for brick infill if wanted. |
| `M_Stone_Trim_Carved` | Tracery, crockets, capitals, cornices | Sills, hood moulds, string courses, mullions, quoins, cornices, finials |
| `M_Stone_Floor` | Floor slab | Stoop steps, thresholds, pavement kerbs |
| `M_Roof_Lead` | Roofs, flèche | Roof slopes, dormer cheeks (a slate instance is fine), lead flashings |
| `M_Iron_Wrought` | Gates, cresting, chains | Railings, ridge cresting, balconettes, door furniture, gutters, downpipes |
| `M_Glass_Stained` | All glazing | Window and transom glazing (amber, dim); separate translucent mesh |
| `M_Wood_Door` | Doors | Doors, window frames and sashes, bargeboards, shutters |
| `M_Bone`, `M_Wax_Candle`, `M_Cloth_Rotten` | Dressing | Decay props only |
| `M_Water`, `M_Stone_PoolMarble` | Pool | Not used |

**Preview colours** (for review renders only):

| Slot | Colour |
|---|---|
| Sandstone | #4a4540 |
| Trim | #55504a |
| Floor | #5a544d |
| Lead | #4d5359 (metallic 0.6) |
| Iron | #1a1816 |
| Wood | #2a1d15 |
| Glass | #8a4b1e (alpha 0.6) |

## 7. Detail budget and performance (target: RTX 3060 12 GB)

- **The cathedral is the one heavy hero** (3.66M tris, Nanite). District pieces are light, so a street of 30 houses costs less than one cathedral tower.

| Domestic piece | Tris budget |
|---|---|
| Plain wall section (per 3 m) | ≤ 300 |
| Wall with window or door opening | ≤ 1,500 |
| Window insert (frame + mullion + head, including glass) | ≤ 2,500 |
| Door insert | ≤ 2,500 |
| Corner / quoin column | ≤ 400 |
| Trim run (per 3 m) | ≤ 300 |
| Roof slope (3 m) | ≤ 200 |
| Gable wall | ≤ 1,500 |
| Dormer | ≤ 4,000 |
| Chimney stack | ≤ 1,500 |
| Railing (3 m) | ≤ 3,000 |
| Decay prop | ≤ 3,000 |

- **Geometry carries silhouette only.** Masonry joints, carving, wood grain, soot and stains come from **normal maps and decals**, not from mesh detail.
- **Chips.** No `chip()` weathering on domestic pieces; use decals instead.
- **Nanite** stays on for opaque pieces; it costs little at these counts. Glass is a separate non-Nanite translucent mesh.
- **Instancing.** Use Hierarchical Instanced Static Meshes (HISM) or Packed Level Actors for repeated modules, so a street becomes a few draw calls per piece type.

## 8. Snapping contract (all district modules)

- **Pivot.** Bottom-left corner of the piece's street face, at (0, 0, 0). The piece runs along **+X** (width), **+Z** (up) and **+Y** (into the building).
- **Wall body.** The street face is at **y = 0**; the wall body occupies y ∈ [0, 0.5].
- **Trim and inserts.**
  - Trim projects toward −Y, by at most 0.25 m.
  - Window and door inserts sit inside the opening, set back 0.12 m.
- **Dimensions.** Widths are whole metres, and heights match the storey lines (section 4), so neighbours meet face to face with no gaps or overlaps.
- **Roofs.** Roof slopes start at the eaves line (z = 11.5 for three storeys) on the wall's street face, and rise toward +Y at 60°.

## 9. Decay (separate, reusable)

| Item | What | Placed in UE as |
|---|---|---|
| Soot streaks, water stains, cracks, moss | Decal textures (`district/textures/D_*.png`, RGBA) | Deferred decals under sills, cornices and string courses |
| Boarded window, broken glass, hanging shutter | Props that fit the 1.2 m window opening | Placed into a window opening (swap with the glazing) |
| Rubble, fallen slates, broken railing section, sagging gutter | Props | Scattered at wall bases and on roofs |
