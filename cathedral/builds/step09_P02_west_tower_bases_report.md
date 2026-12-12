# Step 9: P02 west_tower_bases — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| manifold wall | PASS | status NoError, genus 171 |
| manifold trim | PASS | status NoError, genus -8 |
| manifold pinnacles | PASS | status NoError, genus 107 |
| bbox wall within massing +0.35 | PASS | x -40.00..-28.00 y -16.50..16.50 z -0.50..46.50; max overshoot x0.000 y0.000 z0.000 |
| bbox trim within massing +0.35 | PASS | x -40.18..-27.68 y -16.68..16.68 z 0.00..46.50; max overshoot x0.320 y0.320 z0.000 |
| bbox pinnacles within massing +0.35 | PASS | x -39.94..-28.06 y -16.44..16.44 z 40.00..50.03; max overshoot x0.000 y0.000 z0.032 |
| cornice 20 top (trim ray, W face) | PASS | z=20.000 |
| cornice 35 top (trim ray, W face) | PASS | z=35.000 |
| parapet top 46.5 (corner pier) | PASS | z=46.500 |
| P03 seat flat at z=45 (belfry footprint grid, both towers) | PASS | 464 probes of 464, z 45.000..45.000 |
| buttress pinnacle tips = 50 (7 of 8 whole, 1 broken stub) | PASS | tips (-39,5.5):50.03, (-39,-5.5):50.03, (-39,13.5):46.20, (-39,-13.5):50.03, (-37,15.5):50.03, (-37,-15.5):50.03, (-29,15.5):50.03, (-29,-15.5):50.03 |
| buttress outer face steps back at z 12 / 24 / 33 (x at z 6, 11.9, 12.8, 18, 25, 34) | PASS | x = [-40.0, -40.0, -39.8, -39.8, -39.6, -39.4] |
| P02-P05 touch face y=+4.5 at z=10 | PASS | face at |y|=4.500 |
| P02-P05 touch face y=+4.5 at z=25 | PASS | face at |y|=4.500 |
| P02-P05 touch face y=+4.5 at z=41 | PASS | face at |y|=4.500 |
| P02-P05 touch face y=-4.5 at z=10 | PASS | face at |y|=4.500 |
| P02-P05 touch face y=-4.5 at z=25 | PASS | face at |y|=4.500 |
| P02-P05 touch face y=-4.5 at z=41 | PASS | face at |y|=4.500 |
| side portal clear +1 z=1 (rays y=8.5,9.5,10.5) | PASS | hits [None, None, 15.0] |
| side portal clear +1 z=2 (rays y=8.5,9.5,10.5) | PASS | hits [None, None, 15.0] |
| side portal width +1 | PASS | 3.200 m vs 3.2 |
| side portal apex +1 | PASS | apex samples [8.0, 8.0, 8.0] (chips may nick one) |
| side portal clear -1 z=1 (rays y=-10.5,-9.5,-8.5) | PASS | hits [15.0, None, None] |
| side portal clear -1 z=2 (rays y=-10.5,-9.5,-8.5) | PASS | hits [15.0, None, None] |
| side portal width -1 | PASS | 3.200 m vs 3.2 |
| side portal apex -1 | PASS | apex samples [8.0, 8.0, 8.0] (chips may nick one) |
| porch -> aisle passage clear +1 (y=8, z=1.5, x -37..-27) | PASS | first hit None |
| porch -> nave bay passage clear +1 z=1 | PASS | first hit 22.5 |
| porch -> nave bay passage clear +1 z=2 | PASS | first hit 22.5 |
| porch -> aisle passage clear -1 (y=-8, z=1.5, x -37..-27) | PASS | first hit None |
| porch -> nave bay passage clear -1 z=1 | PASS | first hit 22.5 |
| porch -> nave bay passage clear -1 z=2 | PASS | first hit 22.5 |
| tower window sill/apex (N face n=[-1.0, 0.0]) | PASS | sill 22.000 apex 33.000 |
| tower window pierced (N n=[-1.0, 0.0]) | PASS | first hit at 13.00 m (wall back face >= 11) |
| tower window sill/apex (N face n=[0.0, 1.0]) | PASS | sill 22.000 apex 33.000 |
| tower window pierced (N n=[0.0, 1.0]) | PASS | first hit at 13.00 m (wall back face >= 11) |
| openings registered: 4 W_tower + 2 D_side | PASS | {'W_tower': 4, 'D_side': 2} |
| triangle budget 700k | PASS | {'wall': 250164, 'trim': 64202, 'pinnacles': 120444} total 434810 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_WestTowerBases | M_Stone_Sandstone_Soot | 250160 |
| SM_WestTowerBases_Trim | M_Stone_Trim_Carved | 64186 |
| SM_WestTowerBases_Pinnacles_Trim | M_Stone_Trim_Carved | 120390 |

Export dropped 9 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Blueprint deviations: (1) buttress free faces are set back 0.2 m at each weathering (z 12/24/33) so the buttress is slimmer than the 2 x 2 m massing above the steps; a 1.8 m corbelled cap at z 38.4..40 carries the pinnacle. (2) Pinnacle shafts are square (af 1.6) with octagonal crocketed spires per the massing. (3) Hollow interior: porch z 0..19.5, vault slab 19.5..20.5, upper chamber 20.5..44, platform slab 44..45 (flat at z 45 for the P03 belfry). Porch opens east into the aisle (y 6.6..10.4) and south into the nave bay (x -34.8..-31.2). (4) Family W_tower is not in parts.json; registered as assigned (lights 2).
