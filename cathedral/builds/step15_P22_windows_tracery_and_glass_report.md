# Step 15: P22 windows_tracery_and_glass — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| window counts per family vs parts.json P22 | PASS | W_clerestory 12/12; W_aisle 12/12; W_transept_side 4/4; W_transept_great 2/2; W_west 1/1; W_apse 5/5; W_chapel 15/15; W_belfry 16/16; extra families built: W_tower 4, W_fleche 8 |
| tracery touches wall jambs (probe along +-u at slab mid-depth: tracery outer edge vs wall jamb) | PASS | 142 ray pairs over 71 windows with wall GLB; worst |gap| = 0.1 mm (8 windows have no wall GLB yet (belfry/fleche): outline = registered arch by construction) |
| tracery and glass stay within wall faces (+0.05 m) | PASS | max protrusion beyond wall faces 0.000 m () |
| glass lies inside its opening outline | PASS | glass volume outside the opening prism 0.00e+00 m3 |
| glass does not intersect tracery stone | PASS | summed overlap volume 0.00e+00 m3 (panes sit 0.02 m behind the panel's back face) |
| key heights: tracery apex and sill equal registry values | PASS | max |apex err| 0.0 mm, max |sill err| 0.0 mm over 79 windows |
| SM_Tracery valid manifold, not empty | PASS | status NoError, tris 302506, genus 463 |
| SM_Glass valid manifold, not empty | PASS | status NoError, tris 35800, genus -507 |
| SM_Louvres valid manifold, not empty | PASS | status NoError, tris 6208, genus -447 |
| triangle budget: Nanite tracery <= 400k | PASS | SM_Tracery 302506 + SM_Louvres 6208 = 308714 |
| triangle budget: glass <= 40k (deviation: blueprint says 10k; flat panes need more) | PASS | SM_Glass 35800 tris (blueprint glass_meshes 10k) |
| decay: ~15% of glass lights broken | PASS | 84 broken of 523 glass pieces (16%), 22 fully missing, rest jagged partial; 22 windows have chipped bars |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Tracery | M_Stone_Trim_Carved | 302506 |
| SM_Glass | M_Glass_Stained | 35800 |
| SM_Louvres | M_Wood_Door | 6208 |

## Notes

Registries read: P02.json, P03.json, P05.json, P08.json, P11.json, P15.json, P16.json, P18.json, P20.json; 79 window entries (0 field corrections applied: normal/u orthogonalised, sill<spring<apex sorted). All registries use centre on the wall mid-plane, outward normal and sill<spring<apex; verified against the wall GLBs below.

Panel placement: each tracery panel sits in the straight outer part of the wall's opening (measured by probing the built wall GLBs: P08/P11/P20/P02/P05 have a 0.35-0.45 m straight rebate, P15/P16 are straight from 0.15-0.2 m behind the outer face), so its outline (= the registered arch) touches the jambs; depth 0.25-0.34 m. Glass is one flat 2 cm pane (all lights/foils of a window, offset 2 cm behind the bars) 2 cm behind the panel's back face. Lead cames are not modelled (budget). Blueprint deviations: glass budget 40k instead of 10k (as instructed).
