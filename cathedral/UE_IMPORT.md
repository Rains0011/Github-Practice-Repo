# Importing the cathedral into Unreal Engine (5.3+)

## What you get

| File | Use |
|---|---|
| `builds/cathedral_full.glb` | Every part in one file. Good for a quick look. |
| `builds/stepNN_<PID>_<name>.glb` | One file per part (walls, vaults, spires, glass …). **Recommended** for production: import each part separately, so each one can be re-exported on its own and Nanite settings can differ per part. |
| `builds/sockets/*.json` | Sculpture sockets (gargoyle / saint / angel / corbel / chimera) and `P26_lights.json` candle-light positions. |
| `meshy/prompts.json` | Text-to-3D prompts for the five sculpture kinds, for when you replace the procedural stand-ins. |

- **Units and axes.** 1 unit = 1 m. Every part is exported in the shared church frame, with the origin at the bottom-centre of the footprint and the floor at z = 0. The GLBs are glTF Y-up, which Unreal converts on import.
- **Placement.** Import every part at location (0, 0, 0) and they snap together.
- **Orientation.** The west front faces −X. The apse points to +X.
- **Size.** About 80 × 48 m on plan; the spire finials reach 84 m.

## Import settings (Interchange glTF importer)

1. Drag the GLBs into the Content Browser, or use *Import* and pick the glTF/GLB files.
2. Turn on **Combine Static Meshes: off**. Each `SM_*` node then becomes its own static mesh, and you can still swap sculptures one by one.
3. Set **Import Uniform Scale: 100** if your project treats 1 uu = 1 cm (the UE default). The Interchange glTF importer already converts metres, so check one wall: the nave arcade pier is about 1.8 m across. Fix the scale if it isn't.
4. **Nanite.** Turn on for every opaque mesh: stone, roof lead, iron, wood, statues and dressing. Leave it **off** for:
   - `SM_Glass*` (translucent);
   - `SM_*Water*` (translucent);
   - `SM_P26_Shrouds` (two-sided masked cloth), if you give it a masked material.
5. **Collision.** Use *Complex as Simple* for the floor, pool and steps, so they stay walkable. Everything else can use auto convex or no collision. Hanging chains and cages need none.

## Material slots → your textures

Every mesh section carries one of these slot names. Make one master material per slot (Fab or Megascans surfaces work well). All meshes have box-projected UVs at real-world scale, so tiling textures line up with no extra work. The values below are the targets used for the preview renders.

| Slot | Surface | Suggested source / notes |
|---|---|---|
| `M_Stone_Sandstone_Soot` | All masonry walls, piers, vaults | Dark grey-brown sandstone (albedo ≈ #2b2825), roughness 0.75–0.95. Tile ≈ 1–2 m. World-aligned grime and soot streaks under ledges add the decayed look. |
| `M_Stone_Trim_Carved` | Tracery, crockets, capitals, pinnacles, statues | The same stone, slightly lighter (≈ #35312d), with finer detail. Edge wear and cavity dirt help (via Ambient Occlusion or a curvature mask). |
| `M_Stone_Floor` | Floor slab | Worn flagstones, about 0.9 m modules. Use a roughness mask for puddles. |
| `M_Stone_PoolMarble` | Pool rim, basin, steps, altar | Dark polished marble (≈ #1d1b1c), wet-darkened below the waterline. |
| `M_Roof_Lead` | Roofs, flèche | Standing-seam lead with verdigris (metallic about 0.6). |
| `M_Iron_Wrought` | Gates, cresting, door straps, chains, cages, candelabra | Black rusted iron, metallic 1. |
| `M_Wood_Door` | Doors, pews, coffins | Very dark aged oak (≈ #2a1d15). |
| `M_Glass_Stained` | All glazing | Translucent; amber, oxblood and teal palette. Add an emissive parameter for a night glow from inside. Not Nanite. |
| `M_Water` | Pool | Single Layer Water, or translucent with a near-black teal tint. Not Nanite. |
| `M_Bone` | Bones, skulls | Rough ivory. |
| `M_Wax_Candle` | Candles | Subsurface wax. |
| `M_Cloth_Rotten` | Shrouds | Two-sided, masked opacity for torn edges. |

## Lighting for the gothic-horror mood

- **Daylight.** Use a low Directional Light (sun about 8–15° above the horizon) from the west or south-west, so it shines through the west and clerestory glass. Add Exponential Height Fog with Volumetric Fog on; it brings out the light shafts through the windows.
- **Interior.** Put a point light (warm, ≈ 1800 K, small radius) or a flame Niagara system at the positions in `builds/sockets/P26_lights.json`. Use a Blueprint that reads the JSON, or place them by hand for the hero clusters.
- **Lumen.** The building is closed and the interior is very dark, so raise *Lumen Scene Detail* and use the glass emissive for night scenes.

## Replacing the sculpture stand-ins

Every statue is a separate mesh named `SM_P24_<kind>_<socket name>`, and its socket (position, facing, scale) is listed in `builds/sockets/<host part>.json`.

To replace them:
1. Generate or buy a sculpture for each kind. The prompts in `meshy/prompts.json` work with Meshy text-to-3D (a paid plan is needed).
2. Set the new mesh's pivot at the base and its forward axis to the facing direction.
3. Replace the mesh on the matching actors, for example with *Replace Selected Actors* after selecting by name prefix.

## Rebuilding

Every part is generated by a Python script in `src/`. To rebuild:

```bash
pip install -r requirements.txt
```

Then run the part scripts in step order (see the build log in `BRIEF.md`), then:

```bash
python3 tools/assemble.py
```

This rewrites `builds/cathedral_full.glb` and the clash and floating-piece report.
