# Step 5: P11 aisle_outer_walls — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold wall | PASS | status NoError, genus 118 |
| manifold trim | PASS | status NoError, genus -77 |
| bbox wall within massing +0.35 | PASS | x -28.00..24.00 y -11.50..11.50 z -0.50..13.50; overshoot x0.00 y0.00 z0.00 |
| no wall geometry in the transept gap x -0.5..10.5 | PASS | 0 vertices |
| bbox trim within massing +0.35 | PASS | x -28.08..24.00 y -11.82..11.82 z 0.00..13.44; overshoot x0.08 y0.32 z0.00 |
| no trim geometry in the transept gap x -0.5..10.5 | PASS | 0 vertices |
| P15 touch: wall ends flush at x=-0.5 and x=10.5 | PASS | max x of west run -0.500, min x of east run 10.500 |
| P15 touch (built GLB): transept wall faces at x=-0.5 / 10.5 meet the wall ends | PASS | P15 west wall min x -0.500, east wall max x 10.500 |
| P11 wall does not overlap P15 mass (built GLB) | PASS | overlap -0.0000 m3 |
| trim stays inside the wall runs | PASS | trim ends at x=-0.5 / 10.5 |
| window pierce N x=-24.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce N x=-17.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce N x=-10.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce N x=-3.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce N x=13.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce N x=20.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=-24.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=-17.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=-10.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=-3.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=13.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window pierce S x=20.5: rays z 4/6.5/9 clear | PASS | no hit through the opening |
| window sill/apex/width x=-24.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| window sill/apex/width x=-17.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| window sill/apex/width x=-10.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| window sill/apex/width x=-3.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| window sill/apex/width x=13.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| window sill/apex/width x=20.5 | PASS | sill 2.500, apex 10.500, width 3.400 |
| eaves wall top z=12.5 | PASS | z=12.500 |
| parapet top z=13.5 | PASS | z=13.500 |
| P21 touch: parapet inner face y=11.0 | PASS | y=11.000 |
| foundation course to z=-0.5 | PASS | min z -0.500 |
| P13 touch: faces y=+-11.5 flat across all 4 strips (rays at 55 points x 2 sides each) | PASS | 0 deviating rays, worst 0.000 |
| no wall geometry proud of y=11.5 inside the strips | PASS | 0 vertices |
| no trim geometry proud of y=11.5 inside the strips | PASS | 0 vertices |
| openings registered: 12 W_aisle | PASS | 12 openings |
| triangle budget 80k | PASS | {'wall': 35748, 'trim': 27988} total 63736 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_AisleOuterWalls | M_Stone_Sandstone_Soot | 35748 |
| SM_AisleOuterWalls_Trim | M_Stone_Trim_Carved | 27988 |

## Notes

Blueprint deviations: none of substance. Window centres are the true bay centres (-3.5 and 13.5 for the crossing-side bays), the dado arcade is centred on each wall segment. Responds at the run ends are inset (x=-27.7, -0.95, 10.95) so they stay inside the wall run and clear of the tower / transept massing. No sockets written for P11.
