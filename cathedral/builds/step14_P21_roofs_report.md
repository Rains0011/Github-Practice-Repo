# Step 14: P21 roofs — build checks

Overall: **FAIL**

| Check | Result | Detail |
|---|---|---|
| manifold SM_Roofs | PASS | status NoError, genus -2, volume 369.80 |
| manifold SM_Roofs_Cresting | PASS | status NoError, genus 2485, volume 0.99 |
| manifold SM_Roofs_Lucarnes_Trim | PASS | status NoError, genus -5, volume 4.66 |
| P21-P08 touch: roof underside z 28.6 on the wall top (12 probes x=-24.5..20.5, y=+-4.92) | PASS | x-24.5N: roof 28.600 wall 28.600; x-24.5S: roof 28.600 wall 28.600; x-17.5N: roof 28.600 wall 28.600; x-17.5S: roof 28.600 wall 28.600 ... |
| P21-P15 touch: transept roof underside on the side-wall tops (x 0.08 / 9.92) | PASS | (0.08,-15.0): 28.600000381469727 vs 28.600000381469727; (9.92,-15.0): 28.600000381469727 vs 28.600000381469727; (0.08,-8.0): 28.600000381469727 vs 28.600000381469727; (9.92,-8.0): 28.600000381469727 vs 28.600000381469727 |
| eave edge y=+-5.0 against the parapet inner face (P08 face vs roof lip) | PASS | x-17.5 s1: parapet |y|=5.000 roof lip 5.000; x-17.5 s-1: parapet |y|=5.000 roof lip 5.000; x13.5 s1: parapet |y|=5.000 roof lip 5.000; x13.5 s-1: parapet |y|=5.000 roof lip 5.000 |
| eaves inside the parapets: nave |y|<=5.0, transept |x-5|<=5.0, apse r_apothem<=4.755 (z<29.8) | **FAIL** | nave max|y| 5.0000, transept max|x-5| 5.0000, apse max apothem dist 4.8253 |
| tower-bay eave z 29.47 against the tower inner faces y=+-4.5 | **FAIL** | tower face y=4.610000133514404, roof lip |y|max 4.4977, eave z 29.470 |
| ridge z 37.26 (plane probes at y=2/4 between seams, extrapolated) | **FAIL** | ridge from probes [37.26, 37.26, 37.953] (plane 37.2603; roll top 37.340) |
| pitch 60 deg | **FAIL** | pitch [60.0, 60.0, 0.0] |
| transept ridge 37.26 / pitch (x probes at 0.3/2.3 off the axis) | PASS | z 36.741/33.277 |
| apse hip apex at (24,0) z 37.26 (roll cap) | PASS | top at apse centre 37.370 |
| P21-P09 gap>=0.3: roof underside over vault extrados (rays up from vault vertices) | PASS | min gap 0.694 m over 3883 sampled + 9550 crown vertices; vault top z 28.48 |
| lean-to heights: 12.5 at y=+-11.0 (outer), 14.0 at y=+-5.5 (inner) | PASS | x-13.7N: 12.505/13.995; x-13.7S: 12.505/13.995; x-24.2N: 12.505/13.995; x-24.2S: 12.505/13.995; x17.3N: 12.505/13.995; x17.3S: 12.505/13.995 |
| P21-P11 touch: lean-to low edge at the aisle parapet inner face y=11.0; high edge at the P08 face y=5.5 | PASS | P11 face y=11.0, plate |y| 5.500..11.000 |
| lean-to ends: x -28.0 (tower) ... -0.5 (transept wall) and 10.5 ... 24.0 | **FAIL** | nave lean-to x -16.249..-0.500; choir x min 10.500 |
| no interpenetration of the roofs with P08 / P11 (boolean intersection volume) | PASS | P08: 0.00000 m3; P11: 0.00000 m3 |
| ambulatory lean-to vs P20: no P20 surface inside the plate thickness (vertical rays) | **FAIL** | 333 rays, 19 inside the plate |
| roof meets the west gable P05: roof end x vs gable face x (no gap) | PASS | gable face x=-36.0, roof min x=-36.000 |
| probe along the roof surface into the west gable hits it at the expected distance | PASS | distances [6.0, 3.0, 5.0] (expected 6.0/3.0/5.0) |
| roof meets the transept end gables P16: roof end |y| vs gable face | PASS | gable face y=-21.0, roof max|y|=21.000 |
| probe along the transept roof surface into the south gable hits it at 4.0 m | PASS | distances [4.0, 4.0, 4.0] |
| roof shell meets the flèche without overlap (hole = drum + buttress footprint) | **FAIL** | overlap volume 0.020235 m3 |
| light shaft clear: ray (5,0,33) down hits no P21 geometry, misses the vault oculus, hits the pool | PASS | P21 hits [None, None, None]; vault None; pool top z 0.25 |
| shaft clear horizontally: rays from the axis at z 30/32/33.2 hit no roof geometry within r<=1.2 | PASS | min hit 3.0702 |
| iron cresting: spikes 0.8 m above the ridge roll (top 38.1..38.3) | PASS | spike top 38.140, roll top 37.340, max z 38.920 (finials) |
| cresting spike pitch ~0.34 m along the main ridge | PASS | 155 tip vertices on the main ridge |
| 3 lucarnes per side on the nave roof (6 total, at x=-24.5/-14/-3.5) | PASS | 6 lucarne bodies, x [-24.5, -14.0, -3.5] |
| lead roofs bbox within the P21 massing (+0.35; ring approximated by its box) | PASS | max overshoot 0.100 m (lifted sheets/seams/dormer roofs/lantern hole) |
| lucarnes: declared deviation, project above the slope (max overshoot of the massing) | PASS | lucarne bodies exceed the roof prism by up to 0.00 m (sill z..34.36); not in the blueprint massing |
| cresting within the massing + 0.9 (0.8 m spikes on the 0.1 m roll) | **FAIL** | max overshoot 1.650 m (declared in the blueprint: 0.8 m spikes) |
| triangle budget 60k (up to 150k allowed for cresting, deviation) | **FAIL** | {'SM_Roofs': 7650, 'SM_Roofs_Cresting': 137392, 'SM_Roofs_Lucarnes_Trim': 11632} total 156674 > 60k: deviation recorded |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_Roofs | M_Roof_Lead | 7650 |
| SM_Roofs_Cresting | M_Iron_Wrought | 137392 |
| SM_Roofs_Lucarnes_Trim | M_Stone_Trim_Carved | 11632 |

## Notes

Blueprint deviations: (1) 3 lucarnes per side are added on the nave roof as the task asked; they stand up to ~2.6 m above the slope, outside the roof massing. (2) The roof shell is hollow, 0.3 m vertical (0.15 perpendicular) thick, open at the eaves; a flat 0.17 m lip sits on the wall tops. (3) The shell has a hole exactly the footprint of the flèche drum + its buttresses (P18). (4) The ambulatory/aisle lean-to plate is 0.15 thick with a flat bottom lip on the 12.5 wall top. (5) Triangle budget: see the budget row; the cresting uses most of it. (6) Ridge cresting stops 2.7 m from the crossing centre where the flèche stands. Chapel roofs belong to P20 (already built).
