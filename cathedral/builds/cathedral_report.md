# Cathedral assembly report

Overall: **FAIL**

Parts: 8 · triangles: 737,478

| Part | File | Triangles | Budget |
|---|---|---|---|
| P01 | step02_P01_floor_slab.glb | 54,810 | 20,000 |
| P06 | step03_P06_piers_nave_choir_apse.glb | 109,464 | 160,000 |
| P07 | step03_P07_piers_crossing.glb | 45,304 | 80,000 |
| P08 | step04_P08_nave_choir_upper_walls.glb | 158,940 | 240,000 |
| P11 | step05_P11_aisle_outer_walls.glb | 63,736 | 80,000 |
| P15 | step06_P15_transept_side_walls.glb | 116,624 | 120,000 |
| P16 | step06_P16_transept_end_facades.glb | 179,732 | 600,000 |
| P25 | step01_P25_pool.glb | 8,868 | 42,000 |

| Check | Result | Detail |
|---|---|---|
| global bbox | PASS | [-36.0, -24.29, -1.3] .. [39.2, 24.29, 44.0] vs {'min': [-40.0, -24.0, -1.3], 'max': [40.0, 24.0, 77.0]} |
| overlap P01/P08 | **FAIL** | 41.6920 m3 |
| overlap P01/P15 | **FAIL** | 11.4122 m3 |
| overlap P06/P08 | **FAIL** | 112.1336 m3 |
| overlap P07/P08 | PASS | 55.6652 m3 (declared embed) |
| overlap P07/P15 | **FAIL** | 0.0974 m3 |
| overlap P08/P15 | **FAIL** | 0.3876 m3 |
| overlap P11/P15 | **FAIL** | 0.2268 m3 |
| floating pieces | **FAIL** | 1431 components, 43 not connected to ground; P08:SM_NaveChoirWalls_Pinnacles_Trim [[-13.65, 5.58, 32.38], [-13.64, 5.59, 32.44]]; P08:SM_NaveChoirWalls_Pinnacles_Trim [[-21.27, 5.91, 31.74], [-21.24, 5.95, 31.77]]; P08:SM_NaveChoirWalls_Pinnacles_Trim [[-21.28, 5.92, 31.73], [-21.27, 5.93, 31.73]]; P15:SM_TransepSideWalls [[9.62, -13.62, 2.35], [9.63, -13.61, 2.36]]; P15:SM_TransepSideWalls [[9.62, 13.61, 2.35], [9.63, 13.62, 2.36]]; P15:SM_TransepSideWalls [[-0.5, -12.32, 1.87], [-0.5, -12.32, 1.87]]; P15:SM_TransepSideWalls [[-0.5, 12.32, 1.87], [-0.5, 12.32, 1.87]]; P16:SM_TransepFacades_Crown [[9.07, -22.16, 31.2], [9.49, -21.94, 31.83]]; P16:SM_TransepFacades_Crown [[8.62, -22.16, 32.01], [9.04, -21.94, 32.64]]; P16:SM_TransepFacades_Crown [[8.16, -22.16, 32.83], [8.58, -21.94, 33.45]]; P16:SM_TransepFacades_Crown [[7.71, -22.16, 33.64], [8.12, -21.94, 34.27]]; P16:SM_TransepFacades_Crown [[7.25, -22.16, 34.45], [7.67, -21.94, 35.08]] |
