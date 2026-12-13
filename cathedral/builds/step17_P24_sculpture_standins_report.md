# Step 17: P24 sculpture_standins — build checks

Overall: **ALL PASS**

| Check | Result | Detail |
|---|---|---|
| 1 one node per socket, every socket used once | PASS | 262 nodes / 262 sockets; kinds gargoyle 96, chimera 26, saint 52, angel 6, corbel 82 |
| 0 every node a valid manifold | PASS | 262/262 NoError |
| 2 attachment (gap <= 0.03 m, embed <= 0.25 m, from median host-surface offset over probe samples; stepped mouldings give per-sample scatter, spigot covers it) | PASS | 262 probed, 0 out of tolerance, 0 without host hit; worst gaps aint_P02_saint_N_WI 0.000; aint_P02_saint_N_WO 0.000; aint_P02_saint_N_SW 0.000; aint_P02_saint_N_SE 0.000; argoyle_P02_gargoyle_N_WS 0.000; max embed argoyle_P02_gargoyle_N_Wa 0.160; orbel_P02_corbel_N_W1 0.160; argoyle_P02_gargoyle_S_Wb 0.160 |
| 3 no statue meets window glass or a door opening | PASS | glass contacts 0 []; door-opening intrusions 0 []; 6 statues nudged sideways out of door openings (max 0.21 m) |
| 4 size (longest dim 0.7-1.4 x socket scale; gargoyle = length along facing) | PASS | ratio range 0.90-1.38; out of range [] |
| 5 triangle budget <= 400000 | PASS | 392736 tris total, avg 1499 |

## Meshes

| Node | Material | Triangles |
|---|---|---|
| SM_P24_saint_P02_saint_N_WI | M_Stone_Trim_Carved | 1840 |
| SM_P24_saint_P02_saint_N_WO | M_Stone_Trim_Carved | 1784 |
| SM_P24_saint_P02_saint_N_SW | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P02_saint_N_SE | M_Stone_Trim_Carved | 1896 |
| SM_P24_gargoyle_P02_gargoyle_N_WS | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P02_gargoyle_N_WN | M_Stone_Trim_Carved | 1692 |
| SM_P24_gargoyle_P02_gargoyle_N_ES | M_Stone_Trim_Carved | 1716 |
| SM_P24_gargoyle_P02_gargoyle_N_EN | M_Stone_Trim_Carved | 1724 |
| SM_P24_gargoyle_P02_gargoyle_N_Wa | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P02_gargoyle_N_Wb | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P02_gargoyle_N_Na | M_Stone_Trim_Carved | 1712 |
| SM_P24_gargoyle_P02_gargoyle_N_Nb | M_Stone_Trim_Carved | 1724 |
| SM_P24_corbel_P02_corbel_N_Wm1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P02_corbel_N_W1 | M_Stone_Trim_Carved | 926 |
| SM_P24_corbel_P02_corbel_N_Nm1 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P02_corbel_N_N1 | M_Stone_Trim_Carved | 922 |
| SM_P24_saint_P02_saint_S_WI | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P02_saint_S_WO | M_Stone_Trim_Carved | 1854 |
| SM_P24_saint_P02_saint_S_SW | M_Stone_Trim_Carved | 1826 |
| SM_P24_saint_P02_saint_S_SE | M_Stone_Trim_Carved | 1826 |
| SM_P24_gargoyle_P02_gargoyle_S_WS | M_Stone_Trim_Carved | 1724 |
| SM_P24_gargoyle_P02_gargoyle_S_WN | M_Stone_Trim_Carved | 1716 |
| SM_P24_gargoyle_P02_gargoyle_S_ES | M_Stone_Trim_Carved | 1692 |
| SM_P24_gargoyle_P02_gargoyle_S_EN | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P02_gargoyle_S_Wa | M_Stone_Trim_Carved | 1690 |
| SM_P24_gargoyle_P02_gargoyle_S_Wb | M_Stone_Trim_Carved | 1712 |
| SM_P24_gargoyle_P02_gargoyle_S_Na | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P02_gargoyle_S_Nb | M_Stone_Trim_Carved | 958 |
| SM_P24_corbel_P02_corbel_S_Wm1 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P02_corbel_S_W1 | M_Stone_Trim_Carved | 878 |
| SM_P24_corbel_P02_corbel_S_Nm1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P02_corbel_S_N1 | M_Stone_Trim_Carved | 876 |
| SM_P24_gargoyle_P03_gargoyle_N_0 | M_Stone_Trim_Carved | 1710 |
| SM_P24_chimera_P03_chimera_N_0 | M_Stone_Trim_Carved | 1670 |
| SM_P24_gargoyle_P03_gargoyle_N_1 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P03_gargoyle_N_2 | M_Stone_Trim_Carved | 1710 |
| SM_P24_chimera_P03_chimera_N_2 | M_Stone_Trim_Carved | 1670 |
| SM_P24_gargoyle_P03_gargoyle_N_3 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P03_gargoyle_N_4 | M_Stone_Trim_Carved | 1734 |
| SM_P24_chimera_P03_chimera_N_4 | M_Stone_Trim_Carved | 1726 |
| SM_P24_gargoyle_P03_gargoyle_N_5 | M_Stone_Trim_Carved | 1692 |
| SM_P24_gargoyle_P03_gargoyle_N_6 | M_Stone_Trim_Carved | 1734 |
| SM_P24_chimera_P03_chimera_N_6 | M_Stone_Trim_Carved | 1726 |
| SM_P24_gargoyle_P03_gargoyle_N_7 | M_Stone_Trim_Carved | 1692 |
| SM_P24_gargoyle_P03_gargoyle_S_0 | M_Stone_Trim_Carved | 1692 |
| SM_P24_chimera_P03_chimera_S_0 | M_Stone_Trim_Carved | 1770 |
| SM_P24_gargoyle_P03_gargoyle_S_1 | M_Stone_Trim_Carved | 1734 |
| SM_P24_gargoyle_P03_gargoyle_S_2 | M_Stone_Trim_Carved | 1692 |
| SM_P24_chimera_P03_chimera_S_2 | M_Stone_Trim_Carved | 1770 |
| SM_P24_gargoyle_P03_gargoyle_S_3 | M_Stone_Trim_Carved | 1734 |
| SM_P24_gargoyle_P03_gargoyle_S_4 | M_Stone_Trim_Carved | 1704 |
| SM_P24_chimera_P03_chimera_S_4 | M_Stone_Trim_Carved | 1592 |
| SM_P24_gargoyle_P03_gargoyle_S_5 | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P03_gargoyle_S_6 | M_Stone_Trim_Carved | 1704 |
| SM_P24_chimera_P03_chimera_S_6 | M_Stone_Trim_Carved | 1592 |
| SM_P24_gargoyle_P03_gargoyle_S_7 | M_Stone_Trim_Carved | 1710 |
| SM_P24_saint_P05_saint_jamb_N1 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P05_saint_jamb_N3 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P05_saint_jamb_N5 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P05_saint_jamb_S1 | M_Stone_Trim_Carved | 1912 |
| SM_P24_saint_P05_saint_jamb_S3 | M_Stone_Trim_Carved | 1912 |
| SM_P24_saint_P05_saint_jamb_S5 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P05_saint_trumeau | M_Stone_Trim_Carved | 1842 |
| SM_P24_gargoyle_P05_gargoyle_wimperg_S | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P05_gargoyle_wimperg_N | M_Stone_Trim_Carved | 1734 |
| SM_P24_angel_P05_angel_gable_S | M_Stone_Trim_Carved | 2648 |
| SM_P24_angel_P05_angel_gable_N | M_Stone_Trim_Carved | 2676 |
| SM_P24_corbel_corbel_pier_m21_5 | M_Stone_Trim_Carved | 864 |
| SM_P24_corbel_corbel_pier_m7_5 | M_Stone_Trim_Carved | 750 |
| SM_P24_corbel_corbel_pier_m14_m5 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_corbel_pier_17_m5 | M_Stone_Trim_Carved | 922 |
| SM_P24_corbel_P08_corbel_N_m28_m1 | M_Stone_Trim_Carved | 946 |
| SM_P24_corbel_P08_corbel_N_m28_1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P08_corbel_N_m21_m1 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P08_corbel_N_m21_1 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P08_corbel_N_m14_m1 | M_Stone_Trim_Carved | 946 |
| SM_P24_corbel_P08_corbel_N_m14_1 | M_Stone_Trim_Carved | 814 |
| SM_P24_corbel_P08_corbel_N_m7_m1 | M_Stone_Trim_Carved | 848 |
| SM_P24_corbel_P08_corbel_N_m7_1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P08_corbel_N_10_m1 | M_Stone_Trim_Carved | 938 |
| SM_P24_corbel_P08_corbel_N_10_1 | M_Stone_Trim_Carved | 814 |
| SM_P24_corbel_P08_corbel_N_17_m1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P08_corbel_N_17_1 | M_Stone_Trim_Carved | 956 |
| SM_P24_gargoyle_P08_gargoyle_N_m21 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P08_gargoyle_N_m14 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P08_gargoyle_N_m7 | M_Stone_Trim_Carved | 1734 |
| SM_P24_gargoyle_P08_gargoyle_N_17 | M_Stone_Trim_Carved | 1710 |
| SM_P24_corbel_P08_corbel_S_m28_m1 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P08_corbel_S_m28_1 | M_Stone_Trim_Carved | 922 |
| SM_P24_corbel_P08_corbel_S_m21_m1 | M_Stone_Trim_Carved | 938 |
| SM_P24_corbel_P08_corbel_S_m21_1 | M_Stone_Trim_Carved | 864 |
| SM_P24_corbel_P08_corbel_S_m14_m1 | M_Stone_Trim_Carved | 860 |
| SM_P24_corbel_P08_corbel_S_m14_1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P08_corbel_S_m7_m1 | M_Stone_Trim_Carved | 946 |
| SM_P24_corbel_P08_corbel_S_m7_1 | M_Stone_Trim_Carved | 946 |
| SM_P24_corbel_P08_corbel_S_10_m1 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P08_corbel_S_10_1 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P08_corbel_S_17_m1 | M_Stone_Trim_Carved | 922 |
| SM_P24_corbel_P08_corbel_S_17_1 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P08_gargoyle_S_m21 | M_Stone_Trim_Carved | 1716 |
| SM_P24_gargoyle_P08_gargoyle_S_m14 | M_Stone_Trim_Carved | 1716 |
| SM_P24_gargoyle_P08_gargoyle_S_m7 | M_Stone_Trim_Carved | 950 |
| SM_P24_gargoyle_P08_gargoyle_S_17 | M_Stone_Trim_Carved | 1712 |
| SM_P24_corbel_boss_nave_1_c | M_Stone_Trim_Carved | 922 |
| SM_P24_corbel_boss_nave_3_c | M_Stone_Trim_Carved | 822 |
| SM_P24_corbel_boss_choir_0_c | M_Stone_Trim_Carved | 866 |
| SM_P24_corbel_boss_transN_1_c | M_Stone_Trim_Carved | 934 |
| SM_P24_corbel_boss_transS_1_c | M_Stone_Trim_Carved | 866 |
| SM_P24_corbel_boss_aisleN_nave2_c | M_Stone_Trim_Carved | 910 |
| SM_P24_gargoyle_P13_N_gargoyle_m21 | M_Stone_Trim_Carved | 1724 |
| SM_P24_saint_P13_N_saint_m21 | M_Stone_Trim_Carved | 1842 |
| SM_P24_gargoyle_P13_N_gargoyle_m14 | M_Stone_Trim_Carved | 1724 |
| SM_P24_saint_P13_N_saint_m14 | M_Stone_Trim_Carved | 1842 |
| SM_P24_gargoyle_P13_N_gargoyle_m7 | M_Stone_Trim_Carved | 1690 |
| SM_P24_saint_P13_N_saint_m7 | M_Stone_Trim_Carved | 1784 |
| SM_P24_gargoyle_P13_N_gargoyle_17 | M_Stone_Trim_Carved | 1716 |
| SM_P24_saint_P13_N_saint_17 | M_Stone_Trim_Carved | 1400 |
| SM_P24_gargoyle_P13_S_gargoyle_m21 | M_Stone_Trim_Carved | 1692 |
| SM_P24_saint_P13_S_saint_m21 | M_Stone_Trim_Carved | 1392 |
| SM_P24_gargoyle_P13_S_gargoyle_m14 | M_Stone_Trim_Carved | 1692 |
| SM_P24_saint_P13_S_saint_m14 | M_Stone_Trim_Carved | 1842 |
| SM_P24_gargoyle_P13_S_gargoyle_m7 | M_Stone_Trim_Carved | 1724 |
| SM_P24_saint_P13_S_saint_m7 | M_Stone_Trim_Carved | 1826 |
| SM_P24_gargoyle_P13_S_gargoyle_17 | M_Stone_Trim_Carved | 1716 |
| SM_P24_saint_P13_S_saint_17 | M_Stone_Trim_Carved | 1842 |
| SM_P24_corbel_P15_corbel_W_m1 | M_Stone_Trim_Carved | 938 |
| SM_P24_corbel_P15_corbel_W_1 | M_Stone_Trim_Carved | 876 |
| SM_P24_corbel_P15_corbel_in_W_13p0 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P15_corbel_in_W_20p72 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P15_gargoyle_W_7p0 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P15_gargoyle_W_13p0 | M_Stone_Trim_Carved | 1690 |
| SM_P24_gargoyle_P15_gargoyle_W_20p3 | M_Stone_Trim_Carved | 1722 |
| SM_P24_corbel_P15_corbel_E_m1 | M_Stone_Trim_Carved | 946 |
| SM_P24_corbel_P15_corbel_E_1 | M_Stone_Trim_Carved | 926 |
| SM_P24_corbel_P15_corbel_in_E_13p0 | M_Stone_Trim_Carved | 860 |
| SM_P24_corbel_P15_corbel_in_E_20p72 | M_Stone_Trim_Carved | 864 |
| SM_P24_gargoyle_P15_gargoyle_E_7p0 | M_Stone_Trim_Carved | 1724 |
| SM_P24_gargoyle_P15_gargoyle_E_13p0 | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P15_gargoyle_E_20p3 | M_Stone_Trim_Carved | 1716 |
| SM_P24_corbel_P15_S_corbel_W_m1 | M_Stone_Trim_Carved | 926 |
| SM_P24_corbel_P15_S_corbel_W_1 | M_Stone_Trim_Carved | 864 |
| SM_P24_corbel_P15_S_corbel_in_W_13p0 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P15_S_corbel_in_W_20p72 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P15_S_gargoyle_W_7p0 | M_Stone_Trim_Carved | 1692 |
| SM_P24_gargoyle_P15_S_gargoyle_W_13p0 | M_Stone_Trim_Carved | 1724 |
| SM_P24_gargoyle_P15_S_gargoyle_W_20p3 | M_Stone_Trim_Carved | 1734 |
| SM_P24_corbel_P15_S_corbel_E_m1 | M_Stone_Trim_Carved | 922 |
| SM_P24_corbel_P15_S_corbel_E_1 | M_Stone_Trim_Carved | 944 |
| SM_P24_corbel_P15_S_corbel_in_E_13p0 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P15_S_corbel_in_E_20p72 | M_Stone_Trim_Carved | 946 |
| SM_P24_gargoyle_P15_S_gargoyle_E_7p0 | M_Stone_Trim_Carved | 1716 |
| SM_P24_gargoyle_P15_S_gargoyle_E_13p0 | M_Stone_Trim_Carved | 1710 |
| SM_P24_gargoyle_P15_S_gargoyle_E_20p3 | M_Stone_Trim_Carved | 1716 |
| SM_P24_saint_P16_saint_front_m1 | M_Stone_Trim_Carved | 1826 |
| SM_P24_saint_P16_saint_front_1 | M_Stone_Trim_Carved | 1850 |
| SM_P24_saint_P16_saint_side_m1 | M_Stone_Trim_Carved | 1912 |
| SM_P24_saint_P16_saint_side_1 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P16_saint_jamb_m1_1 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P16_saint_jamb_m1_2 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P16_saint_jamb_1_1 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P16_saint_jamb_1_2 | M_Stone_Trim_Carved | 1840 |
| SM_P24_angel_P16_angel_2p45 | M_Stone_Trim_Carved | 2472 |
| SM_P24_angel_P16_angel_7p55 | M_Stone_Trim_Carved | 2634 |
| SM_P24_corbel_P16_corbel_gw_m1 | M_Stone_Trim_Carved | 956 |
| SM_P24_corbel_P16_corbel_gw_1 | M_Stone_Trim_Carved | 926 |
| SM_P24_gargoyle_P16_gargoyle_0p35 | M_Stone_Trim_Carved | 1712 |
| SM_P24_gargoyle_P16_gargoyle_9p65 | M_Stone_Trim_Carved | 1716 |
| SM_P24_saint_P16_saint_flank_0p65 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P16_saint_flank_9p35 | M_Stone_Trim_Carved | 1784 |
| SM_P24_chimera_P16_chimera_L_1125 | M_Stone_Trim_Carved | 1762 |
| SM_P24_chimera_P16_chimera_L_1575 | M_Stone_Trim_Carved | 1646 |
| SM_P24_chimera_P16_chimera_R_675 | M_Stone_Trim_Carved | 1772 |
| SM_P24_chimera_P16_chimera_R_225 | M_Stone_Trim_Carved | 1598 |
| SM_P24_saint_P16_S_saint_front_m1 | M_Stone_Trim_Carved | 1840 |
| SM_P24_saint_P16_S_saint_front_1 | M_Stone_Trim_Carved | 1842 |
| SM_P24_saint_P16_S_saint_side_m1 | M_Stone_Trim_Carved | 1400 |
| SM_P24_saint_P16_S_saint_side_1 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P16_S_saint_jamb_m1_1 | M_Stone_Trim_Carved | 1850 |
| SM_P24_saint_P16_S_saint_jamb_m1_2 | M_Stone_Trim_Carved | 1784 |
| SM_P24_saint_P16_S_saint_jamb_1_1 | M_Stone_Trim_Carved | 1912 |
| SM_P24_saint_P16_S_saint_jamb_1_2 | M_Stone_Trim_Carved | 1826 |
| SM_P24_angel_P16_S_angel_2p45 | M_Stone_Trim_Carved | 2646 |
| SM_P24_angel_P16_S_angel_7p55 | M_Stone_Trim_Carved | 2456 |
| SM_P24_corbel_P16_S_corbel_gw_m1 | M_Stone_Trim_Carved | 926 |
| SM_P24_corbel_P16_S_corbel_gw_1 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P16_S_gargoyle_0p35 | M_Stone_Trim_Carved | 1722 |
| SM_P24_gargoyle_P16_S_gargoyle_9p65 | M_Stone_Trim_Carved | 1704 |
| SM_P24_saint_P16_S_saint_flank_0p65 | M_Stone_Trim_Carved | 1896 |
| SM_P24_saint_P16_S_saint_flank_9p35 | M_Stone_Trim_Carved | 1826 |
| SM_P24_chimera_P16_S_chimera_L_1125 | M_Stone_Trim_Carved | 1612 |
| SM_P24_chimera_P16_S_chimera_L_1575 | M_Stone_Trim_Carved | 1772 |
| SM_P24_chimera_P16_S_chimera_R_675 | M_Stone_Trim_Carved | 1680 |
| SM_P24_chimera_P16_S_chimera_R_225 | M_Stone_Trim_Carved | 1322 |
| SM_P24_gargoyle_P20_gargoyle_strip_m54 | M_Stone_Trim_Carved | 1734 |
| SM_P24_chimera_P20_chimera_strip_m54 | M_Stone_Trim_Carved | 1276 |
| SM_P24_gargoyle_P20_gargoyle_strip_m18 | M_Stone_Trim_Carved | 1704 |
| SM_P24_chimera_P20_chimera_strip_m18 | M_Stone_Trim_Carved | 1574 |
| SM_P24_gargoyle_P20_gargoyle_strip_18 | M_Stone_Trim_Carved | 1734 |
| SM_P24_chimera_P20_chimera_strip_18 | M_Stone_Trim_Carved | 1760 |
| SM_P24_gargoyle_P20_gargoyle_strip_54 | M_Stone_Trim_Carved | 1704 |
| SM_P24_chimera_P20_chimera_strip_54 | M_Stone_Trim_Carved | 1642 |
| SM_P24_gargoyle_P20_gargoyle_buttress_m90 | M_Stone_Trim_Carved | 1734 |
| SM_P24_saint_P20_saint_buttress_m90 | M_Stone_Trim_Carved | 1784 |
| SM_P24_chimera_P20_chimera_buttress_m90 | M_Stone_Trim_Carved | 1640 |
| SM_P24_gargoyle_P20_gargoyle_buttress_m54 | M_Stone_Trim_Carved | 1710 |
| SM_P24_saint_P20_saint_buttress_m54 | M_Stone_Trim_Carved | 1840 |
| SM_P24_chimera_P20_chimera_buttress_m54 | M_Stone_Trim_Carved | 1418 |
| SM_P24_gargoyle_P20_gargoyle_buttress_m18 | M_Stone_Trim_Carved | 1692 |
| SM_P24_saint_P20_saint_buttress_m18 | M_Stone_Trim_Carved | 1896 |
| SM_P24_chimera_P20_chimera_buttress_m18 | M_Stone_Trim_Carved | 1674 |
| SM_P24_gargoyle_P20_gargoyle_buttress_18 | M_Stone_Trim_Carved | 1734 |
| SM_P24_saint_P20_saint_buttress_18 | M_Stone_Trim_Carved | 1800 |
| SM_P24_chimera_P20_chimera_buttress_18 | M_Stone_Trim_Carved | 1640 |
| SM_P24_gargoyle_P20_gargoyle_buttress_54 | M_Stone_Trim_Carved | 1704 |
| SM_P24_saint_P20_saint_buttress_54 | M_Stone_Trim_Carved | 1842 |
| SM_P24_chimera_P20_chimera_buttress_54 | M_Stone_Trim_Carved | 1704 |
| SM_P24_gargoyle_P20_gargoyle_buttress_90 | M_Stone_Trim_Carved | 1692 |
| SM_P24_saint_P20_saint_buttress_90 | M_Stone_Trim_Carved | 1896 |
| SM_P24_chimera_P20_chimera_buttress_90 | M_Stone_Trim_Carved | 1640 |
| SM_P24_gargoyle_P20_gargoyle_chapelm72_14p4_m2p8 | M_Stone_Trim_Carved | 1716 |
| SM_P24_corbel_P20_corbel_chapelm72_14p4_m2p8 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P20_gargoyle_chapelm72_14p4_P2p8 | M_Stone_Trim_Carved | 1734 |
| SM_P24_corbel_P20_corbel_chapelm72_14p4_P2p8 | M_Stone_Trim_Carved | 926 |
| SM_P24_gargoyle_P20_gargoyle_chapelm72_16_m1p2 | M_Stone_Trim_Carved | 1710 |
| SM_P24_corbel_P20_corbel_chapelm72_16_m1p2 | M_Stone_Trim_Carved | 938 |
| SM_P24_gargoyle_P20_gargoyle_chapelm72_16_P1p2 | M_Stone_Trim_Carved | 1724 |
| SM_P24_corbel_P20_corbel_chapelm72_16_P1p2 | M_Stone_Trim_Carved | 946 |
| SM_P24_gargoyle_P20_gargoyle_chapelm36_14p4_m2p8 | M_Stone_Trim_Carved | 1724 |
| SM_P24_corbel_P20_corbel_chapelm36_14p4_m2p8 | M_Stone_Trim_Carved | 944 |
| SM_P24_gargoyle_P20_gargoyle_chapelm36_14p4_P2p8 | M_Stone_Trim_Carved | 1710 |
| SM_P24_corbel_P20_corbel_chapelm36_14p4_P2p8 | M_Stone_Trim_Carved | 956 |
| SM_P24_gargoyle_P20_gargoyle_chapelm36_16_m1p2 | M_Stone_Trim_Carved | 1704 |
| SM_P24_corbel_P20_corbel_chapelm36_16_m1p2 | M_Stone_Trim_Carved | 956 |
| SM_P24_gargoyle_P20_gargoyle_chapelm36_16_P1p2 | M_Stone_Trim_Carved | 1726 |
| SM_P24_corbel_P20_corbel_chapelm36_16_P1p2 | M_Stone_Trim_Carved | 944 |
| SM_P24_gargoyle_P20_gargoyle_chapel0_14p4_m2p8 | M_Stone_Trim_Carved | 1692 |
| SM_P24_corbel_P20_corbel_chapel0_14p4_m2p8 | M_Stone_Trim_Carved | 926 |
| SM_P24_gargoyle_P20_gargoyle_chapel0_14p4_P2p8 | M_Stone_Trim_Carved | 1702 |
| SM_P24_corbel_P20_corbel_chapel0_14p4_P2p8 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P20_gargoyle_chapel0_16_m1p2 | M_Stone_Trim_Carved | 1724 |
| SM_P24_corbel_P20_corbel_chapel0_16_m1p2 | M_Stone_Trim_Carved | 956 |
| SM_P24_gargoyle_P20_gargoyle_chapel0_16_P1p2 | M_Stone_Trim_Carved | 1710 |
| SM_P24_corbel_P20_corbel_chapel0_16_P1p2 | M_Stone_Trim_Carved | 944 |
| SM_P24_gargoyle_P20_gargoyle_chapel36_14p4_m2p8 | M_Stone_Trim_Carved | 1710 |
| SM_P24_corbel_P20_corbel_chapel36_14p4_m2p8 | M_Stone_Trim_Carved | 946 |
| SM_P24_gargoyle_P20_gargoyle_chapel36_14p4_P2p8 | M_Stone_Trim_Carved | 1724 |
| SM_P24_corbel_P20_corbel_chapel36_14p4_P2p8 | M_Stone_Trim_Carved | 938 |
| SM_P24_gargoyle_P20_gargoyle_chapel36_16_m1p2 | M_Stone_Trim_Carved | 1734 |
| SM_P24_corbel_P20_corbel_chapel36_16_m1p2 | M_Stone_Trim_Carved | 926 |
| SM_P24_gargoyle_P20_gargoyle_chapel36_16_P1p2 | M_Stone_Trim_Carved | 1716 |
| SM_P24_corbel_P20_corbel_chapel36_16_P1p2 | M_Stone_Trim_Carved | 922 |
| SM_P24_gargoyle_P20_gargoyle_chapel72_14p4_m2p8 | M_Stone_Trim_Carved | 1734 |
| SM_P24_corbel_P20_corbel_chapel72_14p4_m2p8 | M_Stone_Trim_Carved | 878 |
| SM_P24_gargoyle_P20_gargoyle_chapel72_14p4_P2p8 | M_Stone_Trim_Carved | 1716 |
| SM_P24_corbel_P20_corbel_chapel72_14p4_P2p8 | M_Stone_Trim_Carved | 876 |
| SM_P24_gargoyle_P20_gargoyle_chapel72_16_m1p2 | M_Stone_Trim_Carved | 1692 |
| SM_P24_corbel_P20_corbel_chapel72_16_m1p2 | M_Stone_Trim_Carved | 876 |
| SM_P24_gargoyle_P20_gargoyle_chapel72_16_P1p2 | M_Stone_Trim_Carved | 1702 |
| SM_P24_corbel_P20_corbel_chapel72_16_P1p2 | M_Stone_Trim_Carved | 878 |
| SM_P24_saint_P23_reredos_saint_0 | M_Stone_Trim_Carved | 1410 |
| SM_P24_saint_P23_reredos_saint_1 | M_Stone_Trim_Carved | 1800 |
| SM_P24_saint_P23_reredos_saint_2 | M_Stone_Trim_Carved | 1896 |

Export dropped 256 loose fragment(s) under 20 cm^3 (chip slivers).

## Notes

Masters: 60 (kind x variant x mirror x damage), chip-weathered, instanced per socket. 35 statues damaged (head/wing/arm/face cut). Tris by kind: saint: n=52 avg=1820 max=1912 sum=94626; gargoyle: n=96 avg=1697 max=1734 sum=162890; corbel: n=82 avg=929 max=980 sum=76184; chimera: n=26 avg=1673 max=1802 sum=43504; angel: n=6 avg=2589 max=2676 sum=15532.

Fit: gargoyle/corbel back plane slid along -facing to the median host surface seen from outside, with a 0.14 m embedded spigot; saint/angel/chimera sit on the host top found by a downward probe, spigot 0.12 m below. Saints/angels are squeezed to 82-90 % width; statues overlapping a door's clear opening are nudged sideways. 11 sockets found no surface on their own host GLB and were fitted against the union of all built parts: ['boss_nave_1_c', 'boss_nave_3_c', 'boss_choir_0_c', 'boss_transN_1_c', 'boss_transS_1_c', 'boss_aisleN_nave2_c', 'P20_chimera_buttress_-90', 'P20_chimera_buttress_-54', 'P20_chimera_buttress_18', 'P20_chimera_buttress_54', 'P20_chimera_buttress_90']. Trumeau saint raised from z=1.15 onto the top of the trumeau post (z=4.02 probed in the P05 GLB; the lintel slot at y=0 is open); the door check ignores the trumeau post column (|u|<0.45 above z=3.9). Helper modules: src/p24_kit.py, src/p24_figs.py.

## Coordinator fix (post-build)
The two P05 gable angels (`SM_P24_angel_P05_angel_gable_N/S`) sat hidden behind the gable face. They were moved
onto the gable cornice ledge (top z 29.47, probed) at y = ±3.4, backs against the gable face at x = −38.0
(translation of −1.27 / ∓0.55 / −1.59 m and −1.28 / ±0.55 / −1.54 m). Render-checked. Their socket entries in
`builds/sockets/P05.json` still hold the original positions; use the mesh position when swapping these two in UE.
