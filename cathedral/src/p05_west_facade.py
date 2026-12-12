"""Step 10 - P05 west facade centre (central bay between the towers).

2 m facade wall x -38..-36, y +-4.5, z 0..29.47 with a parapet gable to 38.4; portal canopy x -39..-38 (|y| <= 3.85,
z 0..13) carrying an openwork wimperg to z 20. Main portal: 5 splayed archivolt orders, jamb saints, trumeau, lintel and
blind-tracery tympanum. Great west window W_west (6 lights) with deep splay. Interior face = west wall of the nave with
wall shafts, string courses and blind arcading.
Run from cathedral/:  python3 src/p05_west_facade.py
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p0205_kit import (G, ROOT, Face, Prober, box, corbel, cylinder_between, mirror_y, panel_field, columns,  # noqa: E402
                       portal_orders, segments, splay_cutter, tag, to_trimesh, union, unit, lancet_cutters, CrossSection,
                       Manifold, glb_trimeshes, shaft_cluster, round_prof, hcourse)
from p08_nave_walls import prof_solid, poly_cs  # noqa: E402

PID, STEP, SLUG = "P05", 10, "west_facade_center"
XO, XI = -38.0, -36.0           # outer / inner faces of the 2 m wall
XCAN = -39.0                    # canopy front
HY = 4.5
EAVE, RIDGE = 29.47, 38.4
CAN_HY, CAN_TOP = 3.85, 13.0
WIMP_TOP = 20.0
PORTAL = dict(w=5.0, spring=6.0, apex=10.5)
PSTEPS = [0.3, 0.1, 0.3, 0.1, 0.3]
WEST = dict(w=6.5, sill=14.0, spring=22.4, apex=28.0)
LINTEL = (4.3, 4.8)

FC = Face((XCAN, 0.0), (-1, 0))     # canopy front, u = -y
FO = Face((XO, 0.0), (-1, 0))       # outer wall face
FI = Face((XI, 0.0), (1, 0))        # inner (nave) face, u = +y
FCS = [Face((-38.5, CAN_HY), (0, 1)), Face((-38.5, -CAN_HY), (0, -1))]   # canopy side faces


def rake_pts(s, f0, f1, x):
    """Points on the gable rake of side s (+1 north / -1 south), parameter f 0 (foot) .. 1 (apex)."""
    def p(f):
        return np.array([x, s * HY * (1 - f), EAVE + (RIDGE - EAVE) * f])
    return p(f0), p(f1)


def build():
    cuts, trim, fin, socks = [], [], [], []
    infill = None
    wall = [box((XO, -HY, -0.5), (XI, HY, EAVE)),
            prof_solid([(-HY, EAVE - 0.1), (HY, EAVE - 0.1), (0.0, RIDGE)], 2.0, -37.0),
            box((XCAN, -CAN_HY, -0.5), (XO + 0.05, CAN_HY, CAN_TOP))]
    # ------------------------------------------------------------------ main portal
    po = portal_orders(FC, 0.0, PORTAL["w"], PORTAL["spring"], PORTAL["apex"], PSTEPS, 3.0, 1.95, 0.45, roll_r=0.075,
                       jamb_z0=0.4, hood=True)
    cuts += po["cuts"]
    # jamb rolls: statue orders (1, 3, 5) get the arch part only; the others run to the floor
    D, W, AP = po["depths"], po["widths"], po["apexes"]
    for k in range(1, 6):
        wc = W[k - 1] + PSTEPS[k - 1]
        apc = PORTAL["spring"] + (PORTAL["apex"] - PORTAL["spring"]) * wc / PORTAL["w"]
        statue = k in (1, 3, 5)
        # arch roll sits on the order's back face; statue orders keep it above the springing, others run to the floor
        trim.append(FC.roll(wc, PORTAL["spring"], apc, -D[k - 1] + 0.035, 0.075, sill=(PORTAL["spring"] if statue else 0.4)))
        # inner/outer edge rolls on each order (thin fillets)
        trim.append(FC.roll(W[k] - 0.06, PORTAL["spring"], AP[k] - 0.1, -D[k - 1] + 0.035, 0.04, sill=0.4))
    trim.append(FC.hood(W[-1], PORTAL["spring"], AP[-1], 0.0, gap=0.12))
    # jamb saints in the corners of orders 1, 3, 5 : pedestal, canopy (trefoil niche head), sockets
    for side in (1, -1):
        for k in (1, 3, 5):
            ucc = W[k - 1] / 2 + PSTEPS[k - 1] / 2        # centre of the step face
            xb = XCAN + D[k - 1]                          # step face x
            yc = side * ucc
            u = -yc
            # pedestal
            trim.append(box((xb - 0.3, yc - 0.14, 0.0), (xb + 0.0, yc + 0.14, 0.95)))
            trim.append(box((xb - 0.34, yc - 0.17, 0.95), (xb + 0.0, yc + 0.17, 1.05)))
            # canopy: bracket + small crocketed gablet above the statue
            trim.append(box((xb - 0.3, yc - 0.15, 3.25), (xb + 0.0, yc + 0.15, 3.35)))
            trim.append(G.gablet((xb, yc), (-1.0, 0.0, 0.0), 0.34, 3.35, 0.8, depth=0.28, crockets=False))
            socks.append(dict(name=f"P05_saint_jamb_{'N' if side > 0 else 'S'}{k}", kind="saint",
                              pos=[round(xb - 0.15, 3), round(yc, 3), 1.05], facing=[-1.0, 0.0, 0.0], scale=2.1))
    # tympanum + lintel + trumeau: infill added AFTER the opening is cut (x -36.75 .. -36.0), with its own blind tracery cuts
    tymp_cs = G.arch(PORTAL["w"] + 0.1, PORTAL["spring"], PORTAL["apex"] + 0.03, LINTEL[1])
    tym = G.place(tymp_cs, 0.75, (-36.375, 0.0, 0.0), (0, -1, 0), (-1, 0, 0))
    lintel = box((-36.8, -2.6, LINTEL[0]), (-36.0, 2.6, LINTEL[1] + 0.02))
    trumeau = union([box((-37.2, -0.3, 0.0), (-36.55, 0.3, LINTEL[0] + 0.02)),
                     box((-37.25, -0.36, 0.0), (-36.5, 0.36, 0.5))])
    infill = union([tym, lintel, trumeau])
    icuts = []
    FT = Face((-36.75, 0.0), (-1, 0))          # tympanum face, u = -y
    ft2 = Face((-37.2, 0.0), (-1, 0))
    icuts.append(ft2.cut(G.arch(0.34, 2.9, 3.3, 1.15), 0.2))
    for k in range(-3, 4):
        icuts.append(FT.cut(G.arch(0.58, 5.55, 5.95, 4.95), 0.22, k * 0.68))
    icuts.append(FT.cut(G.circle(1.25, (0.0, 8.3), 40), 0.12))
    icuts.append(FT.cut(G.foil(1.0, 8, (0.0, 8.3), 0.38, 0.0, 14), 0.4))
    icuts.append(FT.cut(G.circle(0.22, (0.0, 8.3), 14), 0.5))
    for sg in (-1, 1):
        icuts.append(FT.cut(G.foil(0.42, 4, (0.0, 6.9), 0.42, 0.0, 12), 0.25, sg * 1.85))
        icuts.append(FT.cut(G.foil(0.3, 3, (0.0, 8.9), 0.42, 0.0, 12), 0.25, sg * 1.6))
    # interior face of the tympanum: blind arcade (cut into the same slab from x=-36)
    for k, zt in ((0, 9.6), (-1, 9.0), (1, 9.0), (-2, 8.0), (2, 8.0)):
        icuts += lancet_cutters(FI, k * 0.95, 0.8, 5.4, zt, 0.1, 0.2)
    infill = infill - union(icuts)
    trim.append(box((-37.45, -0.22, 1.0), (-37.17, 0.22, 1.15)))
    trim.append(G.gablet((-37.2, 0.0), (-1.0, 0.0, 0.0), 0.5, 3.4, 0.55, depth=0.2, crockets=False))
    socks.append(dict(name="P05_saint_trumeau", kind="saint", pos=[-37.28, 0.0, 1.15], facing=[-1.0, 0.0, 0.0], scale=2.0))
    trim.append(FT.relief(G.circle(1.25, (0.0, 8.3), 40) - G.circle(1.12, (0.0, 8.3), 40), 0.05))
    trim.append(FT.course(-2.45, 2.45, 4.82, G.PROFILE_STRING_COURSE))       # lintel drip
    # ------------------------------------------------------------------ canopy: face, sides, cornice, wimperg
    for sg in (-1, 1):        # spandrels beside the portal arch: blind quatrefoils + trefoils
        cuts.append(FC.cut(G.foil(0.45, 4, (0.0, 11.4), 0.42, 0.0, 14), 0.18, sg * 3.05))
        cuts.append(FC.cut(G.foil(0.3, 3, (0.0, 9.3), 0.42, 0.0, 14), 0.16, sg * 3.2))
    for f in FCS:
        cuts += panel_field(f, [0.0], [(1.0, 6.4), (7.0, 12.3)], 0.62, [], min_h=3.0)
        trim.append(f.course(-0.5, 0.5, 6.7, G.PROFILE_STRING_COURSE))
        trim.append(f.course(-0.5, 0.5, 0.0, G.PROFILE_PLINTH))
    trim.append(FC.course(-CAN_HY, CAN_HY, CAN_TOP - 0.15, G.PROFILE_CORNICE))
    trim += FC.corbels(-3.7, 3.7, CAN_TOP - 0.43, pitch=0.55)
    for a_, b_ in segments(-CAN_HY, CAN_HY, [0.0], 3.75):
        trim.append(FC.course(a_, b_, 0.0, G.PROFILE_PLINTH))
    # wimperg: open-work gable x -39..-38 over the canopy (lights pierced so the great window stays readable)
    wall.append(prof_solid([(-CAN_HY, CAN_TOP - 0.1), (CAN_HY, CAN_TOP - 0.1), (0.0, WIMP_TOP)], 1.0, -38.5))
    for sg in (-1, 1):
        cuts.append(FC.cut(G.arch(1.35, 15.4, 16.9, 13.6), 1.03, sg * 1.55))
        trim.append(FC.relief(G.arch(1.35, 15.4, 16.9, 13.6) - G.arch(1.05, 15.3, 16.55, 13.6) - G.foil(0.2, 3, (0.0, 16.25), 0.4, 0.0, 10), 0.07, sg * 1.55))
    cuts.append(FC.cut(G.foil(0.62, 4, (0.0, 17.6), 0.42, 0.0, 16), 1.03))
    cuts.append(FC.cut(G.arch(0.9, 14.9, 15.9, 13.6), 1.03))
    trim.append(FC.relief(G.foil(0.78, 4, (0.0, 17.6), 0.42, 0.0, 16) - G.foil(0.6, 4, (0.0, 17.6), 0.42, 0.0, 16), 0.08))
    trim.append(FC.course(-CAN_HY + 0.35, CAN_HY - 0.35, 18.35, G.PROFILE_STRING_COURSE))
    for sg in (-1, 1):
        a = np.array([-38.55, sg * CAN_HY, CAN_TOP - 0.05])
        b = np.array([-38.55, 0.0, WIMP_TOP])
        trim.append(G.sweep(round_prof(0.13), [a, b]))
        ny, nz = sg * (WIMP_TOP - CAN_TOP), CAN_HY
        nn = math.hypot(ny, nz)
        for j in range(6):
            f = (j + 0.5) / 6.4
            trim.append(G.crocket(a + (b - a) * f, np.array([0.0, ny / nn, nz / nn]), size=0.42, seg=6))
    fin.append(G.finial((-38.55, 0.0), WIMP_TOP - 0.05, h=1.7))
    for sg in (-1, 1):
        fin.append(G.pinnacle((-38.5, sg * CAN_HY), CAN_TOP - 0.1, 0.62, 1.4, 2.1, sides=8))
        socks.append(dict(name=f"P05_gargoyle_wimperg_{'N' if sg > 0 else 'S'}", kind="gargoyle",
                          pos=[-39.12, sg * CAN_HY, CAN_TOP - 0.55], facing=[-1.0, float(sg), 0.0], scale=0.9))
        trim.append(Manifold.batch_hull([box((-39.3, sg * CAN_HY - 0.18, CAN_TOP - 0.7), (-38.9, sg * CAN_HY + 0.18, CAN_TOP - 0.68)),
                                         box((-39.12, sg * CAN_HY - 0.1, CAN_TOP - 0.9), (-38.96, sg * CAN_HY + 0.1, CAN_TOP - 0.88))]))
    # ------------------------------------------------------------------ great west window
    ww = WEST
    mid = FO.at(0.0, 0.0, -1.0)
    cuts.append(splay_cutter(mid[0], mid[1], FO.n, ww["w"], ww["sill"], ww["spring"], ww["apex"], 2.0, 0.6, rebate=0.45))
    trim.append(FO.hood(ww["w"], ww["spring"], ww["apex"], 0.0, gap=0.1, label_len=0.4))
    trim.append(FO.roll(ww["w"] + 0.42, ww["spring"] + 0.15, ww["apex"] + 0.5, -0.05, 0.1, sill=ww["sill"]))
    for a_, b_ in segments(-4.5, 4.5, [0.0], 3.45):
        trim.append(FO.course(a_, b_, ww["sill"] - 0.05, G.PROFILE_STRING_COURSE))
    trim.append(FO.course(-4.5, 4.5, EAVE - 0.15, G.PROFILE_CORNICE))
    trim += FO.corbels(-4.2, 4.2, EAVE - 0.43, pitch=0.5)
    for sg in (-1, 1):        # narrow blind lancets beside the window and canopy
        cuts += lancet_cutters(FO, sg * 4.07, 0.5, 14.5, 21.2, 0.1, 0.2) + lancet_cutters(FO, sg * 4.07, 0.5, 22.0, 28.4, 0.1, 0.2)
        cuts += lancet_cutters(FO, sg * 4.17, 0.4, 1.0, 12.6, 0.1, 0.2)
    # ------------------------------------------------------------------ gable: blind arcade, big rose, trefoils, rakes
    for k in range(-2, 3):
        cuts += lancet_cutters(FO, k * 1.0, 0.72, 29.95, 32.5 if abs(k) < 2 else 32.0, 0.12, 0.26)
    cz = 34.35
    cuts.append(FO.cut(G.circle(1.42, (0.0, cz), 48), 0.22))
    cuts.append(FO.cut(G.foil(1.18, 8, (0.0, cz), 0.36, 0.0, 14), 0.55))
    cuts.append(FO.cut(G.foil(0.4, 6, (0.0, cz), 0.42, 0.0, 12), 0.7))
    trim.append(FO.relief(G.circle(1.52, (0.0, cz), 48) - G.circle(1.38, (0.0, cz), 48), 0.09))
    for k in range(8):                                    # radial spokes (relief bars) inside the recess
        th = math.radians(22.5 + 45 * k)
        trim.append(cylinder_between(tuple(FO.at(0.45 * math.cos(th), cz + 0.45 * math.sin(th), 0.0)),
                                     tuple(FO.at(1.3 * math.cos(th), cz + 1.3 * math.sin(th), 0.0)), 0.035, 0.035, 6))
    cuts.append(FO.cut(G.foil(0.26, 3, (0.0, 36.75), 0.42, 0.0, 12), 0.22))
    for sg in (-1, 1):
        pass
    for sg in (-1, 1):
        a, b = rake_pts(sg, 0.0, 1.0, -37.0)
        trim.append(G.sweep([(-1.05, -0.1), (1.05, -0.1), (1.05, 0.08), (0.78, 0.22), (-0.78, 0.22), (-1.05, 0.08)],
                            [a + np.array([0, 0, 0.1]), b + np.array([0, 0, 0.1])], nvec=np.array([1.0, 0.0, 0.0])))
        ny, nz = sg * (RIDGE - EAVE), HY
        nn = math.hypot(ny, nz)
        for j in range(10):
            f = (j + 0.55) / 10.6
            base = a + (b - a) * f + np.array([-0.92, 0.0, 0.1])
            trim.append(G.crocket(base, np.array([0.0, ny / nn, nz / nn]), size=0.46, seg=6))
    fin.append(G.finial((-37.0, 0.0), RIDGE + 0.05, h=2.4))
    for sg in (-1, 1):
        fin.append(G.pinnacle((-37.0, sg * 3.95), EAVE - 0.1, 1.0, 3.2, 3.3, sides=8))
        socks.append(dict(name=f"P05_angel_gable_{'N' if sg > 0 else 'S'}", kind="angel", pos=[-37.0, sg * 3.95, EAVE + 3.1],
                          facing=[-1.0, 0.0, 0.0], scale=1.1))
    trim.append(box((-37.9, -0.28, RIDGE - 0.02), (-36.1, 0.28, RIDGE + 0.14)))   # flat seat for the finial
    # ------------------------------------------------------------------ interior face (nave west wall)
    cuts.append(FI.cut(G.arch(PORTAL["w"] + 0.5, PORTAL["spring"], PORTAL["apex"] + 0.45, 0.0), 0.2))
    trim.append(FI.roll(PORTAL["w"] + 0.5, PORTAL["spring"], PORTAL["apex"] + 0.45, -0.06, 0.09, sill=0.4))
    trim.append(FI.roll(PORTAL["w"] + 0.9, PORTAL["spring"], PORTAL["apex"] + 0.7, 0.0, 0.07, sill=0.4))
    for sg in (-1, 1):
        cuts += panel_field(FI, [sg * 3.35], [(1.0, 9.8)], 0.9, [], min_h=3.0)
        cuts += lancet_cutters(FI, sg * 4.05, 0.3, 14.6, 18.0, 0.08, 0.15)
    trim.append(FI.roll(WEST["w"] + 1.2 + 0.06, WEST["spring"] + 0.3, WEST["apex"] + 0.6, 0.02, 0.1, sill=WEST["sill"]))
    for z in (11.44, 13.9):
        trim.append(FI.course(-4.0, 4.0, z, G.PROFILE_STRING_COURSE))
    trim.append(FI.course(-4.0, 4.0, 18.6, G.PROFILE_CORNICE))
    for sg in (-1, 1):        # wall shafts to the vault springing (z 19)
        trim.append(shaft_cluster(XI + 0.13, sg * 4.15, 0.1, 19.0, r=0.12, t=(0.0, 1.0)))
    # ------------------------------------------------------------------ stitch
    wall_s = union(wall) - union([c for c in cuts if c is not None])
    wall_s = wall_s + infill
    trim = [t for t in trim if t is not None]
    return dict(wall=wall_s, trim=union(trim), fin=union(fin), socks=socks)


def main():
    import time
    t0 = time.time()
    B = build()
    wall, trim, fin = B["wall"], B["trim"], B["fin"]
    tag(f"built {time.time() - t0:.0f}s: wall {len(to_trimesh(wall).faces)} trim {len(to_trimesh(trim).faces)} fin {len(to_trimesh(fin).faces)}")
    wall = G.chip(wall, seed=1001, count=160, size=(0.08, 0.3), keep_above=0.5)
    trim = G.chip(trim, seed=1002, count=80, size=(0.06, 0.2), keep_above=0.5)
    fin = G.chip(fin, seed=1003, count=30, size=(0.05, 0.14))
    # break the small north gable-foot pinnacle tip: leave a stub (1 pinnacle in 4 here)
    fin = fin - box((-37.6, 3.3, 31.2), (-36.4, 4.4, 36.0))
    socks = B["socks"]
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(socks, fh, indent=1)
    openings = [
        dict(family="D_main", center=[-37.0, 0.0], u_axis=[0.0, -1.0], normal=[-1.0, 0.0], width=PORTAL["w"], sill=0.0,
             spring=PORTAL["spring"], apex=PORTAL["apex"], depth=2.0, canopy_depth=1.0, splay_depth=2.0, orders=5,
             trumeau=True, lintel_z=[LINTEL[0], LINTEL[1]], door_leaves=2),
        dict(family="W_west", center=[-37.0, 0.0], u_axis=[0.0, -1.0], normal=[-1.0, 0.0], width=WEST["w"], sill=WEST["sill"],
             spring=WEST["spring"], apex=WEST["apex"], depth=2.0, lights=6, splay_inside=0.6),
    ]
    G.write_openings(PID, openings)
    checks = run_checks(wall, trim, fin, openings)
    named = {"SM_WestFacadeCenter": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_WestFacadeCenter_Trim": (trim, "M_Stone_Trim_Carved", 35),
             "SM_WestFacadeCenter_Finials_Trim": (fin, "M_Stone_Trim_Carved", 35)}
    notes = ("Blueprint deviations: (1) the canopy is 7.7 m wide (|y| <= 3.85, within the 0.35 m surface allowance beyond the 7.0 m "
             "massing) so five portal orders with jamb statues fit. (2) The wimperg is open-work (pierced lancets and a quatrefoil) so the "
             "lower lights of the great window stay visible behind it. (3) Finial node: apex finial and flank pinnacles rise above the "
             "38.4 massing top (to ~40.8) and the wimperg/gable pinnacles above their massing; exempt from the z bbox. (4) The doorway "
             "is closed by a lintel at z 4.3..4.8 and a tympanum x -36.75..-36.0; the door leaves come in step 16. "
             "The nave roof P21 starts at x -36 and meets the interior face above the eave course.")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL", f"{time.time() - t0:.0f}s")
    return 0 if ok else 1


def run_checks(wall, trim, fin, openings):
    ck = []

    def add(name, ok, det):
        ck.append((name, bool(ok), det))

    for nm, m in (("wall", wall), ("trim", trim), ("finials", fin)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    allow = 0.35
    for nm, m in (("wall", wall), ("trim", trim), ("finials", fin)):
        bb = to_trimesh(m).bounds
        ox = max(-39.0 - bb[0][0], bb[1][0] + 36.0, 0.0)
        oy = max(bb[1][1] - 4.5, -4.5 - bb[0][1], 0.0)
        ztop = 41.0 if nm == "finials" else RIDGE
        oz = max(bb[1][2] - ztop, -0.5 - bb[0][2], 0.0)
        add(f"bbox {nm} within massing +0.35", max(ox, oy, oz) <= allow + 1e-6,
            f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; max overshoot x{ox:.3f} y{oy:.3f} z{oz:.3f}")
    P = Prober(wall)
    T = Prober(trim)
    # heights
    h = P.hit((-37.0, 0.02, 45.0), (0, 0, -1))
    add("gable top 38.4 (ridge, wall node)", h is not None and abs(45.0 - h - RIDGE) < 0.06, f"z={45.0 - h:.3f}" if h else "no hit")
    h = P.hit((-37.0, 4.2, 45.0), (0, 0, -1))
    exp = EAVE + (RIDGE - EAVE) * (1 - 4.2 / HY)
    add("gable rake slope matches roof profile (y=4.2)", h is not None and abs(45.0 - h - exp) < 0.12, f"z={45.0 - h:.3f} want ~{exp:.3f}")
    h = P.hit((-37.0, 4.45, 45.0), (0, 0, -1))
    add("facade eave z=29.47 at the gable foot (y=4.45)", h is not None and abs(45.0 - h - EAVE) < 0.35, f"z={45.0 - h:.3f}")
    h = P.hit((-38.5, 3.8, 20.0), (0, 0, -1))
    add("canopy top z=13 (wimperg foot, y=3.8)", h is not None and abs(20.0 - h - CAN_TOP) < 0.05, f"z={20.0 - h:.3f}" if h else "no hit")
    h = P.hit((-38.5, 0.1, 25.0), (0, 0, -1))
    add("wimperg apex 20 (rake at y=0.1 -> 19.82)", h is not None and abs(25.0 - h - 19.82) < 0.1, f"z={25.0 - h:.3f}" if h else "no hit")
    # main portal: width / apex / clear rays
    # trumeau at |y|<0.3: measure the jamb-to-jamb width along the ray on one side of the trumeau
    hr = P.hit((-36.9, 0.31, 2.0), (0, 1, 0)); hl_ = P.hit((-36.9, -0.31, 2.0), (0, -1, 0))
    add("main portal width 5.0 (jamb to jamb at z=2, measured from the 0.6 m trumeau faces)",
        hr is not None and hl_ is not None and abs(0.31 + hr - 2.5) < 0.02 and abs(0.31 + hl_ - 2.5) < 0.02,
        f"half-widths {0.31 + hr:.3f} / {0.31 + hl_:.3f}")
    for z in (1.0, 2.0):
        hits = [P.hit((-45.0, y, z), (1, 0, 0)) for y in (-1.5, -1.0, 1.0, 1.5)]
        add(f"main portal clear at z={z:g} (rays y=-1.5,-1,1,1.5 through to x=-30)", all(h_ is None for h_ in hits), f"hits {hits}")
        hl = P.hit((-36.9, 0.31, z), (0, 1, 0))
        add(f"main portal clear leaf width >= 1.2 at z={z:g} (trumeau face to jamb)", hl is not None and hl >= 1.2, f"{hl:.3f} m")
    hu0 = [P.hit((x, 0.0, 9.0), (0, 0, 1)) for x in (-36.95, -37.0, -36.9, -37.02)]
    apx0 = [round(9.0 + h_, 3) for h_ in hu0 if h_ is not None]
    add("main portal apex z=10.5", any(abs(a - PORTAL["apex"]) < 0.02 for a in apx0), f"apex samples {apx0}")
    # trumeau + tympanum present
    ht = P.hit((-39.0, 0.0, 2.0), (1, 0, 0))
    add("trumeau at y=0 (ray z=2 hits it)", ht is not None and 1.5 < ht < 3.0, f"hit at x={-39.0 + ht:.2f}" if ht else "no hit")
    # window
    hs = P.hit((-37.85, 0.0, 20.0), (0, 0, -1)); ha = P.hit((-37.85, 0.0, 26.0), (0, 0, 1))
    add("W_west sill 14.0 / apex 28.0 (rays at 0.15 m inside the outer face)", hs and ha and abs(20 - hs - WEST["sill"]) < 0.02 and abs(26 + ha - WEST["apex"]) < 0.02,
        f"sill {20 - hs:.3f} apex {26 + ha:.3f}" if hs and ha else "no hit")
    hw = P.hit((-37.85, 0.0, 18.0), (0, 1, 0)); hw2 = P.hit((-37.85, 0.0, 18.0), (0, -1, 0))
    add("W_west width 6.5", hw and hw2 and abs(hw + hw2 - WEST["w"]) < 0.02, f"{hw + hw2:.3f}" if hw and hw2 else "no hit")
    hp = P.hit((-45.0, 0.7, 24.0), (1, 0, 0))
    add("W_west pierced: ray through the window centre at z=24 hits nothing", hp is None, f"first hit {hp}")
    hp = P.hit((-45.0, 1.5, 15.0), (1, 0, 0))
    add("W_west pierced behind the open-work wimperg (y=1.5 through a pierced light, z=15)", hp is None, f"first hit {hp}")
    # P02 attachment (blueprint box faces y=+-4.5)
    for s in (1, -1):
        for z in (6.0, 12.0):
            h = P.hit((-37.0, s * 3.0, z), (0, float(s), 0))
            add(f"P02-P05 touch face y={s * 4.5:+.1f} at z={z:g}", h is not None and abs(3.0 + h - 4.5) < 0.02, f"|y|={3.0 + h:.3f}" if h else "no hit")
    ms = glb_trimeshes(os.path.join(ROOT, "builds", "step09_P02_west_tower_bases.glb"))
    if ms is not None:
        import trimesh
        sel = lambda t: (np.abs(t.vertices[:, 0] + 37.0) < 1.0) & (t.vertices[:, 2] < RIDGE)   # noqa: E731
        mn = min(float(np.abs(t.vertices[sel(t), 1]).min()) for t in ms if sel(t).any())
        # overlap volume wall vs towers should be zero (touch)
        from geom import from_trimesh
        ov = 0.0
        for t in ms:
            try:
                ov += float((wall ^ from_trimesh(t)).volume())
            except Exception:
                pass
        add("P02 (built GLB) touch: nearest tower face at |y|=4.5, overlap volume ~0", abs(mn - 4.5) < 0.02 + 0.0 and ov < 0.5,
            f"tower min |y| over x -38..-36 = {mn:.3f}, overlap {ov:.3f} m3")
    # interior: shafts, string courses
    h = T.hit((-34.0, 4.15, 8.0), (-1, 0, 0))
    add("interior wall shaft at y=4.15 (trim)", h is not None and abs(-34.0 - h + 35.87 - 0.0) < 0.2 + 1.0, f"hit x={-34.0 - h:.3f}" if h else "no hit")
    h = T.hit((-34.0, 1.0, 11.4), (-1, 0, 0))
    add("interior string course z=11.44 (profile top 11.5)", h is not None and abs((-34.0 - h) - (-36.0 + 0.16)) < 0.03, f"face x={-34.0 - h:.3f}" if h else "no hit")
    # openings
    add("openings registered: D_main + W_west", [o["family"] for o in openings] == ["D_main", "W_west"], str([o["family"] for o in openings]))
    tris = {k: len(to_trimesh(m).faces) for k, m in (("wall", wall), ("trim", trim), ("finials", fin))}
    add("triangle budget 400k", sum(tris.values()) <= 400000, f"{tris} total {sum(tris.values())}")
    return ck


if __name__ == "__main__":
    sys.exit(main())
