# District kit: Unreal Engine import and use

The kit is 50 light pieces that snap on a 1 m grid. The cathedral stays the one heavy centrepiece. Target is an RTX 3060 12 GB on UE 5.x.

## Import

1. Import each `builds/<A|B|C|D>/SM_<id>.glb`.
   - Tick **Combine Static Meshes**, so each piece becomes one mesh with one section per material slot.
   - Set import uniform scale to 100 (metres to cm) and keep the glTF's Y-up to Z-up conversion.
   - Collision: **Use Complex as Simple** for walls and roofs. Glass needs none.
2. Materials. Slot names match the cathedral, so one master material set serves both:
   - building slots: `M_Stone_Sandstone_Soot`, `M_Stone_Trim_Carved`, `M_Stone_Floor`, `M_Roof_Lead`, `M_Iron_Wrought`, `M_Glass_Stained`, `M_Wood_Door`;
   - decay slots: `M_Bone`, `M_Wax_Candle`, `M_Cloth_Rotten`.
3. UVs are box-projected at 1 UV = 1 m in piece-local space. That means a 1 m tiling texture lines up across neighbouring pieces with no seams.
4. Textures are in `textures/`. Read `textures/README.md`: the normal maps are OpenGL, so tick Flip Green and turn sRGB off.
   - `T_Ashlar_N`: wall slot, 1 m tile.
   - `T_Trim_N`: trim sheet.
   - `T_Slate_N`: roof slot. Scale its UVs by 1/0.6.
   - `T_Wood_N`: wood slot.

## Placing

- **Pivots.** A piece's pivot is the bottom-left corner of its street face. +X runs along the façade, +Y goes into the building, and storeys sit at z 0 / 4.5 / 8.0 with eaves at 11.5.
  - Inserts (window, glass, door) and boarded windows share their wall's transform.
  - Roof pieces pivot on the eaves line at the street face. For the rear slope, rotate 180° and place it at (x + w, 8, 11.5).
  - Gable ends rotate −90°.
  - Chimney pivots sit on the ridge at (x, 4, 18.428).
  - `Railing_Stoop` shares `Stoop_3m`'s transform.
- **Snapping.** Set grid snap to 100 cm and rotation snap to 90°.
- **Reference.** `src/terrace.py` is a working placement script for a 3-house terrace and the reference for every transform. It uses 194 placements of 45 unique meshes, 36.8k triangles in all.
- **Corners.** Corner columns sit outside the façade run, at x −0.5..0 and W..W+0.5. Side walls fill the 0.5 m band between front and rear corner columns.

## Performance (RTX 3060)

- **Nanite.** Turn it on for walls, roofs, gables and chimneys. These pieces are tiny, so the main win is instancing, not triangle count.
  - Leave Nanite off for the glass pieces (translucent) and the thin iron railings. Iron is masked-free geometry, so Nanite also works for it on 5.1+ if you prefer.
- **Instancing.** Build each house type as a **Packed Level Actor**, or as a Blueprint with HISM components, then repeat houses along a street. Every repeated piece becomes an instance, which keeps draw calls in the low hundreds for a whole district.
- **Detail lives in textures.** Joints, carving and grain are in the normal maps. Soot, water stains, cracks and moss are deferred decals (`D_*`), so they can be laid over any wall without new geometry.
- **Lumen.** The walls are 0.5 m thick, which is safe for Lumen. Keep glass in the translucent pass with Lumen reflections off for it.
- **Budget.** At about 37k triangles a terrace, a 40-house street is about 0.5M triangles before Nanite. The cathedral alone is 3.66M.

## Decay

Decay is never modelled into the base pieces. Swap or add props instead:

- `Win_2Light_Glass_Broken_*` replaces the intact glass.
- `Decay_Boarded_*` goes over a window.
- `Decay_Shutter_Hanging_U`, `Decay_Gutter_Sagging_3m`, `Decay_Railing_Broken_3m` (replaces `Railing_3m`), `Decay_Rubble_Small` and `Decay_FallenSlates` are extra props.

Add decals on top. The sample's right-hand house shows the full set.

Known gap: `Roof_Slope_3m` has its gutter built in. Where you use `Decay_Gutter_Sagging_3m`, either accept both or use `Roof_Slope_3m_GableBay`, which has no gutter across most of the bay.
