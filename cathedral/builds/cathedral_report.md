# Cathedral assembly report

Overall: **FAIL**

Parts: 19 · triangles: 2,958,174

| Part | File | Triangles | Budget |
|---|---|---|---|
| P01 | step02_P01_floor_slab.glb | 54,810 | 20,000 |
| P02 | step09_P02_west_tower_bases.glb | 434,736 | 700,000 |
| P03 | step11_P03_tower_belfries.glb | 221,828 | 240,000 |
| P04 | step12_P04_tower_spires.glb | 459,208 | 500,000 |
| P05 | step10_P05_west_facade_center.glb | 82,308 | 400,000 |
| P06 | step03_P06_piers_nave_choir_apse.glb | 109,452 | 160,000 |
| P07 | step03_P07_piers_crossing.glb | 45,300 | 80,000 |
| P08 | step04_P08_nave_choir_upper_walls.glb | 158,742 | 240,000 |
| P09 | step08_P09_vaults_all.glb | 138,798 | 260,000 |
| P11 | step05_P11_aisle_outer_walls.glb | 63,736 | 80,000 |
| P13 | step13_P13_aisle_buttresses.glb | 138,710 | 160,000 |
| P14 | step13_P14_flying_buttresses.glb | 88,782 | 120,000 |
| P15 | step06_P15_transept_side_walls.glb | 116,568 | 120,000 |
| P16 | step06_P16_transept_end_facades.glb | 179,636 | 600,000 |
| P18 | step14_P18_crossing_fleche.glb | 50,948 | 80,000 |
| P20 | step07_P20_apse_ambulatory_chapels.glb | 201,750 | 320,000 |
| P21 | step14_P21_roofs.glb | 59,480 | 60,000 |
| P22 | step15_P22_windows_tracery_and_glass.glb | 344,514 | 410,000 |
| P25 | step01_P25_pool.glb | 8,868 | 42,000 |

| Check | Result | Detail |
|---|---|---|
| global bbox | PASS | [-40.18, -24.29, -1.3] .. [40.32, 24.29, 84.0] vs {'min': [-40.0, -24.0, -1.3], 'max': [40.0, 24.0, 84.0]} |
| overlap P01/P08 | PASS | 41.6920 m3 (declared embed) |
| overlap P01/P15 | PASS | 11.4122 m3 (declared embed) |
| overlap P01/P20 | **FAIL** | 5.0895 m3 |
| overlap P02/P05 | **FAIL** | 0.1252 m3 |
| overlap P02/P08 | **FAIL** | 0.2616 m3 |
| overlap P02/P09 | **FAIL** | 0.5354 m3 |
| overlap P02/P11 | **FAIL** | 0.4002 m3 |
| overlap P02/P22 | **FAIL** | 0.0228 m3 |
| overlap P03/P04 | PASS | 11.2660 m3 (declared embed) |
| overlap P05/P09 | **FAIL** | 0.2240 m3 |
| overlap P05/P21 | PASS | 0.0195 m3 |
| overlap P06/P08 | PASS | 112.1336 m3 (declared embed) |
| overlap P06/P20 | **FAIL** | 42.1497 m3 |
| overlap P07/P08 | PASS | 55.6652 m3 (declared embed) |
| overlap P07/P09 | **FAIL** | 0.1613 m3 |
| overlap P07/P15 | PASS | 0.0974 m3 (declared embed) |
| overlap P08/P09 | **FAIL** | 1.8874 m3 |
| overlap P08/P15 | PASS | 0.3876 m3 (declared embed) |
| overlap P08/P20 | **FAIL** | 0.3850 m3 |
| overlap P08/P22 | **FAIL** | 0.1039 m3 |
| overlap P09/P11 | **FAIL** | 0.9982 m3 |
| overlap P09/P15 | **FAIL** | 1.8505 m3 |
| overlap P09/P16 | **FAIL** | 0.0261 m3 |
| overlap P09/P20 | **FAIL** | 0.1949 m3 |
| overlap P11/P15 | PASS | 0.2268 m3 (declared embed) |
| overlap P11/P20 | **FAIL** | 6.5586 m3 |
| overlap P11/P22 | **FAIL** | 0.0776 m3 |
| overlap P13/P14 | PASS | 4.6391 m3 (declared embed) |
| overlap P14/P20 | **FAIL** | 2.5518 m3 |
| overlap P16/P21 | **FAIL** | 0.0338 m3 |
| overlap P20/P22 | **FAIL** | 0.0790 m3 |
| floating pieces | **FAIL** | 6246 components, 20 not connected to ground; P02:SM_WestTowerBases_Pinnacles_Trim [[-39.22, -13.61, 48.19], [-39.16, -13.55, 48.23]]; P02:SM_WestTowerBases_Pinnacles_Trim [[-38.84, -5.45, 48.18], [-38.76, -5.39, 48.23]]; P02:SM_WestTowerBases_Pinnacles_Trim [[-39.8, 4.81, 44.1], [-39.7, 4.87, 44.17]]; P05:SM_WestFacadeCenter_Finials_Trim [[-37.21, 3.74, 36.0], [-36.79, 4.16, 36.57]]; P05:SM_WestFacadeCenter_Trim [[-38.03, -0.5, 33.21], [-37.97, -0.14, 33.95]]; P05:SM_WestFacadeCenter_Trim [[-38.03, -0.53, 34.75], [-37.97, -0.14, 35.56]]; P05:SM_WestFacadeCenter_Trim [[-38.03, 0.4, 33.82], [-37.97, 1.21, 34.21]]; P05:SM_WestFacadeCenter_Trim [[-38.03, 0.4, 34.49], [-37.97, 1.21, 34.88]]; P05:SM_WestFacadeCenter_Trim [[-38.03, -1.21, 33.82], [-37.97, -0.4, 34.21]]; P05:SM_WestFacadeCenter_Trim [[-38.03, -1.21, 34.49], [-37.97, -0.4, 34.88]]; P05:SM_WestFacadeCenter_Trim [[-38.03, 0.14, 33.14], [-37.97, 0.53, 33.95]]; P05:SM_WestFacadeCenter_Trim [[-38.03, 0.14, 34.75], [-37.97, 0.53, 35.56]]; P09:SM_Vaults_Ribs [[-10.63, 7.87, 11.5], [-10.37, 8.13, 11.54]]; P09:SM_Vaults_Ribs [[4.83, -17.17, 26.76], [5.17, -16.83, 26.8]]; P09:SM_Vaults_Ribs [[4.83, 16.83, 26.76], [5.17, 17.17, 26.8]]; P09:SM_Vaults_Ribs [[13.08, -0.17, 26.76], [13.42, 0.17, 26.8]]; P09:SM_Vaults_Ribs [[-3.42, -0.17, 26.76], [-3.08, 0.17, 26.8]]; P09:SM_Vaults_Ribs [[-17.67, -0.17, 26.76], [-17.33, 0.17, 26.8]]; P13:SM_AisleButtresses_Pinnacles_Trim [[-14.17, -12.69, 19.78], [-14.11, -12.62, 19.83]]; P13:SM_AisleButtresses_Pinnacles_Trim [[-13.82, 12.88, 20.51], [-13.74, 12.94, 20.62]] |
