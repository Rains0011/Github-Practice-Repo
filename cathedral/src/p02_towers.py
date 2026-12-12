"""Step 9 - P02 west tower bases (north tower built, mirrored to the south).

Hollow 10 x 10 m tower, 2.0 m walls, 0..45 m: tower porch (open to the nave aisle east and to the nave bay south),
side portal in the west face, stages with cornices at z 20 / 35, tower platform at 45 with an openwork parapet
to 46.5, stepped corner buttresses with weatherings at 12 / 24 / 33 ending in crocketed pinnacles 40..50,
tall blind tracery panelling on every free wall face, stage-2 windows (W_tower, registered), sockets.
Run from cathedral/:  python3 src/p02_towers.py
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p0205_kit import (G, ROOT, Face, Prober, box, corbel, cylinder_between, hcourse, mirror_sockets, mirror_y,  # noqa: E402
                       panel_field, columns, pierced_strip, portal_orders, prism_hull, segments, splay_cutter,
                       tag, to_trimesh, union, unit, lancet_cutters, CrossSection, Manifold, glb_trimeshes, shaft_cluster)

PID, STEP, SLUG = "P02", 9, "west_tower_bases"
X0, X1, Y0, Y1 = -38.0, -28.0, 4.5, 14.5
XC, YC = -33.0, 9.5
TOP = 45.0
PAR_TOP = 46.5
FOUND = -0.5
ZST = [0.0, 12.0, 24.0, 33.0, 40.0]     # buttress weathering levels / end
SB = [0.0, 0.2, 0.4, 0.6]               # setback of the free outer face per stage
WEATH = 0.55
BUTT = [  # name, rect, outward dir, pinnacle centre
    ("WI", (-40.0, 4.5, -38.0, 6.5), (-1, 0), (-39.0, 5.5)),
    ("WO", (-40.0, 12.5, -38.0, 14.5), (-1, 0), (-39.0, 13.5)),
    ("SW", (-38.0, 14.5, -36.0, 16.5), (0, 1), (-37.0, 15.5)),
    ("SE", (-30.0, 14.5, -28.0, 16.5), (0, 1), (-29.0, 15.5)),
]
# stage-2 windows (W_tower)
WIN = dict(w=3.0, sill=22.0, spring=29.8, apex=33.0)
SIDE = dict(w=3.2, spring=5.0, apex=8.0)

FW = Face((X0, YC), (-1, 0))       # west face, u = -y
FN = Face((XC, Y1), (0, 1))        # north face, u = -x
FE = Face((X1, YC), (1, 0))        # east face, u = +y
FS = Face((XC, Y0), (0, -1))       # south face (nave side), u = +x


def buttress_rect(rect, out, sb):
    x0, y0, x1, y1 = rect
    if out == (-1, 0):
        x0 += sb
    elif out == (0, 1):
        y1 -= sb
    return (x0, y0, x1, y1)


def buttress_solid(name, rect, out, pc):
    parts = []
    for i in range(4):
        r = buttress_rect(rect, out, SB[i])
        z_lo = FOUND if i == 0 else ZST[i] + WEATH
        z_hi = ZST[i + 1] if i < 3 else 38.4
        parts.append(box((r[0], r[1], z_lo), (r[2], r[3], z_hi)))
        if i > 0:
            rp = buttress_rect(rect, out, SB[i - 1])
            parts.append(prism_hull(rp, ZST[i], r, ZST[i] + WEATH))
    rtop = buttress_rect(rect, out, SB[3])
    cap = (pc[0] - 0.9, pc[1] - 0.9, pc[0] + 0.9, pc[1] + 0.9)
    parts.append(prism_hull(rtop, 38.4, cap, 39.25))
    parts.append(box((cap[0], cap[1], 39.25), (cap[2], cap[3], 40.0)))
    return union(parts)


def buttress_detail(name, rect, out, pc, cuts, trim, socks):
    """Blind panelling, saint niche + gablet, drip courses and corner shafts for one buttress."""
    ox, oy = out
    n_out = (ox, oy)
    # faces: outward + two laterals
    if out == (-1, 0):
        lat = [(0, 1), (0, -1)]
    else:
        lat = [(-1, 0), (1, 0)]
    rows = [(1.0, 11.3), (13.2, 23.4), (25.0, 32.4), (34.2, 38.0)]
    for i in range(4):
        zl = ZST[i] + WEATH if i else 0.62
        r = buttress_rect(rect, out, SB[i])
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        # outward face of this stage
        if out == (-1, 0):
            fo = Face((r[0], (r[1] + r[3]) / 2), n_out)
        else:
            fo = Face(((r[0] + r[2]) / 2, r[3]), n_out)
        # niche + gablet on stage 2 (z 14..), lancet elsewhere
        z0, z1 = rows[i]
        if i == 1:
            cuts.append(fo.cut(G.arch(0.9, 17.3, 18.9, 13.9), 0.42))
            cuts.append(fo.cut(G.foil(0.34, 4, (0.0, 22.3), 0.45, 0.0, 14), 0.2))
            trim.append(G.gablet(fo.at(0.0)[:2], fo.n, 1.5, 18.95, 2.6, depth=0.26))
            trim.append(fo.relief(G.arch(1.12, 17.3, 18.95, 13.75) - G.arch(0.9, 17.3, 18.9, 13.9), 0.1))
            trim.append(box_u(fo, -0.5, 13.55, 0.5, 13.95, 0.38))       # pedestal ledge
            sp = fo.at(0.0, 13.95, 0.12)
            socks.append(dict(name=f"P02_saint_N_{name}", kind="saint", pos=[round(float(sp[0]), 3), round(float(sp[1]), 3), 13.95],
                              facing=[float(ox), float(oy), 0.0], scale=2.1))
        else:
            cuts += lancet_cutters(fo, 0.0, 1.0, z0, z1, 0.11, 0.24, 0.95)
        # lateral faces
        for ln in lat:
            if out == (-1, 0):
                fx = (cx, r[3] if ln == (0, 1) else r[1])
            else:
                fx = (r[0] if ln == (-1, 0) else r[2], cy)
            fl = Face(fx, ln)
            # centre the panel on the actual face extent
            centre = np.array([cx, cy, 0.0])
            du = float(np.dot(centre - np.array([fl.pt[0], fl.pt[1], 0.0]), fl.u))
            cuts += lancet_cutters(fl, du, 0.9, z0 if i != 1 else 14.2, z1 if i != 1 else 22.8, 0.11, 0.24, 0.95)
    # drip courses on the weatherings (outward face), a cap course under the pinnacle
    for i in range(1, 4):
        r = buttress_rect(rect, out, SB[i])
        if out == (-1, 0):
            fo = Face((r[0], (r[1] + r[3]) / 2), n_out)
        else:
            fo = Face(((r[0] + r[2]) / 2, r[3]), n_out)
        trim.append(fo.course(-0.95, 0.95, ZST[i] + WEATH + 0.06, G.PROFILE_DRIP))
    # corner colonnettes on the free outer corners
    for i in range(4):
        r = buttress_rect(rect, out, SB[i])
        zl = FOUND + 1.0 if i == 0 else ZST[i] + WEATH
        zh = ZST[i + 1] - 0.1 if i < 3 else 38.3
        if out == (-1, 0):
            cs_ = [(r[0], r[1]), (r[0], r[3])]
        else:
            cs_ = [(r[0], r[3]), (r[2], r[3])]
        for (px, py) in cs_:
            sx = 1 if px < (rect[0] + rect[2]) / 2 else -1
            sy = 1 if py < (rect[1] + rect[3]) / 2 else -1
            trim.append(cylinder_between((px + sx * 0.0, py + sy * 0.0, max(zl, 0.65)), (px, py, zh), 0.1, 0.1, 8))


def box_u(face, u0, z0, u1, z1, proj):
    cs = CrossSection([[(u0, z0), (u1, z0), (u1, z1), (u0, z1)]])
    return face.relief(cs, proj)


def window_set(face, uc, cuts, trim, socks, openings, tag_name):
    w, sill, spring, apex = WIN["w"], WIN["sill"], WIN["spring"], WIN["apex"]
    mid = face.at(uc, 0.0, -1.0)
    cuts.append(splay_cutter(mid[0], mid[1], face.n, w, sill, spring, apex, 2.0, 0.5, rebate=0.35))
    trim.append(face.hood(w, spring, apex, uc, gap=0.1))
    for sg in (-1, 1):
        pass
    trim.append(face.roll(w + 0.34, spring + 0.1, apex + 0.3, 0.0 - 0.12, 0.09, sill=sill, uc=uc))   # jamb order roll
    # gablet above the hood
    trim.append(G.gablet(face.at(uc)[:2], face.n, 3.3, apex + 0.35, 1.75, depth=0.28))
    # sill course + band of quatrefoils under the sill
    trim.append(face.course(uc - 2.2, uc + 2.2, sill - 0.02, G.PROFILE_STRING_COURSE))
    qs = []
    for k in range(-3, 4):
        qs.append(face.cut(G.foil(0.26, 4, (0.0, 21.1), 0.42, 0.0, 14), 0.16, uc + k * 0.62))
    cuts += qs
    openings.append(dict(family="W_tower", center=[round(float(face.pt[0] + face.u[0] * uc - face.n[0] * 1.0), 3),
                                                   round(float(face.pt[1] + face.u[1] * uc - face.n[1] * 1.0), 3)],
                         u_axis=[round(float(face.u[0]), 3), round(float(face.u[1]), 3)],
                         normal=[round(float(face.n[0]), 3), round(float(face.n[1]), 3)], width=w, sill=sill,
                         spring=spring, apex=apex, depth=2.0, lights=2, splay_inside=0.5, tower=tag_name))


def build_north():
    cuts, trim, socks, openings = [], [], [], []
    wall = [box((X0, Y0, FOUND), (X1, Y1, TOP))]
    pinn = []
    # ---------------------------------------------------------------- hollow interior
    cav = [box((-36.0, 6.5, 0.0), (-30.0, 12.5, 19.5)), box((-36.0, 6.5, 20.5), (-30.0, 12.5, 44.0))]
    cuts += cav
    # ---------------------------------------------------------------- openings through the tower walls
    sp = SIDE
    po = portal_orders(FW, 0.0, sp["w"], sp["spring"], sp["apex"], [0.2, 0.2, 0.2], 2.0, 1.2, 0.4, roll_r=0.07)
    cuts += po["cuts"]
    trim += po["trim"]
    trim.append(G.gablet(FW.at(0.0)[:2], FW.n, 4.9, 9.55, 3.9, depth=0.3))
    # D_side register
    # east opening into the aisle, south opening into the nave bay
    FE2 = Face((X1, 8.5), (1, 0))
    cuts.append(FE2.cut(G.arch(3.8, 5.6, 9.3, 0.0), 2.2))
    trim.append(FE2.roll(4.15, 5.6, 9.55, 0.0, 0.1, sill=0.4))
    trim.append(FE2.roll(4.55, 5.6, 9.85, 0.0, 0.07, sill=0.4))
    trim.append(FE2.hood(4.55, 5.6, 9.85, gap=0.1))
    FS2 = Face((XC, Y0), (0, -1))
    cuts.append(FS2.cut(G.arch(3.6, 5.5, 8.9, 0.0), 2.2))
    trim.append(FS2.roll(3.95, 5.5, 9.15, 0.0, 0.1, sill=0.4))
    trim.append(FS2.roll(4.35, 5.5, 9.45, 0.0, 0.07, sill=0.4))
    # ---------------------------------------------------------------- tower faces: courses, panels, windows
    # exclusion zones (u, z) per face
    portal_ex = (-2.75, 2.75, 0.0, 13.5)
    # --- west face (u = -y, centre 9.5)
    uw_lo, uw_hi = -3.0, 3.0
    cw, pw = columns(-2.9, 2.9, 1.0)
    rowsW1 = [(1.0, 9.6), (10.2, 19.3), (22.5, 31.6)]
    rowsHi = [(36.0, 43.9)]
    # N face (u = -x, centre -33) same extents
    # stage-2 windows on W and N faces
    openings_w = []
    window_set(FW, 0.0, cuts, trim, socks, openings, "N")
    window_set(FN, 0.0, cuts, trim, socks, openings, "N")
    win_ex = (-1.95, 1.95, 21.4, 35.0)
    for fc, name in ((FW, "W"), (FN, "N")):
        ex = [win_ex] + ([portal_ex] if name == "W" else [])
        cuts += panel_field(fc, cw, [(1.0, 9.6), (10.2, 19.3), (22.5, 33.5)], 0.86, ex)
        # stage-3 panels across the whole face above the buttress tops (z 36..44)
        cwh, _ = columns(-4.6, 4.6, 1.0)
        cuts += panel_field(fc, cwh, [(36.0, 43.8)], 0.86, [])
    # --- east face (u = +y, centre 9.5): above the aisle roof and the outside corner
    cwe, _ = columns(-4.0, 4.0, 1.0)
    ex_e = [(-5.0, 2.2, 0.0, 14.3)]
    cuts += panel_field(FE, cwe, [(14.8, 19.3), (22.5, 33.5), (36.0, 43.8)], 0.86, ex_e, min_h=3.0)
    # low east corner (y 11.8..14.2 outside the aisle wall): two lancets
    cuts += lancet_cutters(FE, 3.3, 0.9, 1.0, 11.3) + lancet_cutters(FE, 3.3, 0.9, 12.0, 13.9)   # outside corner, beyond the aisle wall
    # --- south face (u = +x, centre -33 maps x = -33 + u): interior of the nave bay and exterior above the roof
    cws, _ = columns(-2.8, 3.7, 1.0)
    open_s = (-2.0, 2.0, 0.0, 9.4)
    cuts += panel_field(FS, [c + 0.0 for c in cws], [(1.0, 9.6), (10.2, 19.3), (20.6, 28.6)], 0.86, [open_s])
    cuts += panel_field(FS, cws, [(30.2, 34.0), (36.0, 43.8)], 0.86, [], min_h=3.0)
    # ---------------------------------------------------------------- courses & cornices
    for fc, lo, hi, brk in ((FW, -3.0, 3.0, [(-2.5, 2.5)]), (FN, -3.0, 3.0, [])):
        # plinth
        for a, b in (segments(lo, hi, [0.0], 2.45) if fc is FW else [(lo, hi)]):
            trim.append(fc.course(a, b, 0.0, G.PROFILE_PLINTH))
        trim.append(fc.course(lo, hi, 9.9, G.PROFILE_STRING_COURSE) if fc is FN else None)
        if fc is FW:
            for a, b in segments(lo, hi, [0.0], 2.55):
                trim.append(fc.course(a, b, 9.9, G.PROFILE_STRING_COURSE))
        for zc in (19.85, 34.85):
            trim.append(fc.course(lo, hi, zc, G.PROFILE_CORNICE))
            trim += fc.corbels(lo, hi, zc - 0.28)
        trim.append(fc.course(lo, hi, 34.05, G.PROFILE_STRING_COURSE))
    # east face
    trim.append(FE.course(-5.0, 5.0, 19.85, G.PROFILE_CORNICE))
    trim += FE.corbels(-4.8, 4.8, 19.57)
    trim.append(FE.course(-5.0, 5.0, 34.85, G.PROFILE_CORNICE))
    trim += FE.corbels(-4.8, 4.8, 34.57)
    trim.append(FE.course(-5.0, 5.0, 22.0, G.PROFILE_STRING_COURSE))
    trim.append(FE.course(-5.0, 5.0, 34.05, G.PROFILE_STRING_COURSE))
    trim.append(FE.course(2.2, 5.0, 0.0, G.PROFILE_PLINTH))
    # south face above the nave roof (eave 29.47) : cornice at 35, string at 34.05 ; interior string courses below
    trim.append(FS.course(-2.95, 4.0, 34.85, G.PROFILE_CORNICE))
    trim += FS.corbels(-2.9, 3.9, 34.57)
    for zc in (11.44, 14.0, 14.44):
        trim.append(FS.course(-2.95, -2.05, zc, G.PROFILE_STRING_COURSE))
        trim.append(FS.course(2.05, 3.9, zc, G.PROFILE_STRING_COURSE))
    # top cornice + corbel table (closed loop at z 44.85, mitred at the corners)
    loop = [(X0, Y0, 44.85), (X1, Y0, 44.85), (X1, Y1, 44.85), (X0, Y1, 44.85)]
    trim.append(G.sweep(G.PROFILE_CORNICE, [np.array(p, float) for p in loop], closed=True))
    for fc, half in ((FW, 4.8), (FN, 4.8), (FE, 4.8), (FS, 4.8)):
        trim += fc.corbels(-half, half, 44.55, pitch=0.6)
    # ---------------------------------------------------------------- porch interior: blind arcading, courses, groin ribs
    PN = Face((XC, 12.5), (0, -1))
    PS = Face((XC, 6.5), (0, 1))
    PW = Face((-36.0, YC), (1, 0))
    PE = Face((-30.0, YC), (-1, 0))
    cpi, _ = columns(-2.8, 2.8, 1.0)
    for fc, ex in ((PN, []), (PS, [(-2.2, 2.2, 0.0, 9.6)]), (PW, [(-2.3, 2.3, 0.0, 9.0)]), (PE, [(-1.3, 3.3, 0.0, 10.0)])):
        cuts += panel_field(fc, cpi, [(1.0, 8.6), (10.0, 18.3)], 0.86, ex, min_h=2.5)
        trim.append(fc.course(-3.0, 3.0, 9.35, G.PROFILE_STRING_COURSE))
        trim.append(fc.course(-3.0, 3.0, 19.45, G.PROFILE_CORNICE))
    from p0205_kit import round_prof
    zr = 19.45
    for a, b in (((-36.0, 6.5), (-30.0, 12.5)), ((-30.0, 6.5), (-36.0, 12.5))):
        trim.append(G.sweep(round_prof(0.12), [np.array([a[0], a[1], zr]), np.array([XC, YC, zr]), np.array([b[0], b[1], zr])]))
    trim.append(G.sweep(round_prof(0.09), [np.array([-36.0, YC, zr]), np.array([-30.0, YC, zr])]))
    trim.append(G.sweep(round_prof(0.09), [np.array([XC, 6.5, zr]), np.array([XC, 12.5, zr])]))
    trim.append(cylinder_between((XC, YC, zr + 0.02), (XC, YC, zr - 0.3), 0.3, 0.06, 12))     # central boss
    for (px, py) in ((-35.8, 6.7), (-35.8, 12.3), (-30.2, 6.7), (-30.2, 12.3)):
        trim.append(shaft_cluster(px, py, 0.1, 9.35, r=0.12, t=(1.0, 0.0)))
    # ---------------------------------------------------------------- buttresses
    for name, rect, out, pc in BUTT:
        wall.append(buttress_solid(name, rect, out, pc))
        buttress_detail(name, rect, out, pc, cuts, trim, socks)
        pinn.append(G.pinnacle(pc, 40.0, 1.6, 3.4, 5.5, sides=8))
        # saint niche stand-in dressing at the foot of the pinnacle gablets is in the pinnacle itself
    # ---------------------------------------------------------------- parapet ring (openwork) at z 45..46.5
    par = []
    par.append(pierced_strip((X0, Y0 + 0.25), (X1, Y0 + 0.25), 0.5, TOP, PAR_TOP, (0, -1), pitch=0.75, r=0.3, solid=[(-0.0, 0.0)]))
    par.append(pierced_strip((X0, Y1 - 0.25), (X1, Y1 - 0.25), 0.5, TOP, PAR_TOP, (0, 1), pitch=0.75, r=0.3))
    par.append(pierced_strip((X0 + 0.25, Y0 + 0.5), (X0 + 0.25, Y1 - 0.5), 0.5, TOP, PAR_TOP, (-1, 0), pitch=0.75, r=0.3))
    par.append(pierced_strip((X1 - 0.25, Y0 + 0.5), (X1 - 0.25, Y1 - 0.5), 0.5, TOP, PAR_TOP, (1, 0), pitch=0.75, r=0.3))
    wall += par
    # coping courses on top of the parapet, outside faces
    for fc, half in ((FW, 4.95), (FN, 4.95), (FE, 4.95), (FS, 4.95)):
        pass
    # corner piers: solid blocks + caps + small corner finials; gargoyle seats
    for (cx, cy, dx, dy) in ((X0, Y0, -1, -1), (X0, Y1, -1, 1), (X1, Y0, 1, -1), (X1, Y1, 1, 1)):
        px, py = cx - dx * 0.35, cy - dy * 0.35
        wall.append(box((px - 0.35, py - 0.35, TOP), (px + 0.35, py + 0.35, PAR_TOP)))
        trim.append(box((px - 0.4, py - 0.4, PAR_TOP - 0.1), (px + 0.4, py + 0.4, PAR_TOP)))
        pinn.append(G.spirelet((px, py), PAR_TOP, PAR_TOP + 1.7, 0.55, 0.03, sides=4, rot=45, crockets=2, crocket_size=0.12))
        # gargoyle seat: stepped corbel on the diagonal below the parapet
        d = unit([dx, dy, 0.0])
        base = np.array([cx, cy, 0.0])
        seat = Manifold.batch_hull([box((cx - 0.3 * abs(dx) - 0.0, cy - 0.3 * abs(dy), 43.7), (cx + 0.3, cy + 0.3, 43.72)).translate((dx * 0.0, dy * 0.0, 0)),
                                    box((cx + dx * 0.12 - 0.17, cy + dy * 0.12 - 0.17, 44.5), (cx + dx * 0.12 + 0.17, cy + dy * 0.12 + 0.17, 44.52))])
        trim.append(seat)
        socks.append(dict(name=f"P02_gargoyle_N_{'W' if dx < 0 else 'E'}{'S' if dy < 0 else 'N'}", kind="gargoyle",
                          pos=[round(cx + dx * 0.12, 3), round(cy + dy * 0.12, 3), 44.52], facing=[float(dx), float(dy), 0.0], scale=1.1))
    # mid-face gargoyle seats on the west and north faces (water spouts)
    for fc, uc, nm in ((FW, 0.0, "W"), (FN, 0.0, "N")):
        prof = [(0.02, 43.9), (0.34, 43.9), (0.34, 44.45), (0.02, 44.5)]
        for sg in (-1, 1):
            p = fc.at(sg * 2.4, 44.5, 0.34)
            seat = Manifold.batch_hull([box((p[0] - 0.2, p[1] - 0.2, 44.45), (p[0] + 0.2, p[1] + 0.2, 44.5)),
                                        box((fc.at(sg * 2.4, 43.7, 0.0)[0] - 0.12, fc.at(sg * 2.4, 43.7, 0.0)[1] - 0.12, 43.7),
                                            (fc.at(sg * 2.4, 43.7, 0.0)[0] + 0.12, fc.at(sg * 2.4, 43.7, 0.0)[1] + 0.12, 43.72))])
            trim.append(seat)
            socks.append(dict(name=f"P02_gargoyle_N_{nm}{'a' if sg < 0 else 'b'}", kind="gargoyle",
                              pos=[round(float(p[0]), 3), round(float(p[1]), 3), 44.5], facing=[float(fc.n[0]), float(fc.n[1]), 0.0], scale=1.0))
    # corbel-head sockets under the cornices
    for fc, nm in ((FW, "W"), (FN, "N")):
        for sg in (-1, 1):
            p = fc.at(sg * 1.5, 19.6, 0.22)
            socks.append(dict(name=f"P02_corbel_N_{nm}{sg}", kind="corbel", pos=[round(float(p[0]), 3), round(float(p[1]), 3), 19.6],
                              facing=[float(fc.n[0]), float(fc.n[1]), 0.0], scale=0.3))
    # ---------------------------------------------------------------- stitch
    cutter = union(cuts)
    body = union(wall) - cutter
    trim = [t for t in trim if t is not None]
    return dict(wall=body, trim=union(trim), pinn=union(pinn), socks=socks, openings=openings)




def register_south(openings_n):
    out = []
    for o in openings_n:
        t = dict(o)
        t["center"] = [o["center"][0], -o["center"][1]]
        t["normal"] = [o["normal"][0], -o["normal"][1]]
        n = t["normal"]
        t["u_axis"] = [-n[1], n[0]]
        t["tower"] = "S"
        out.append(t)
    return out


def main():
    import time
    t0 = time.time()
    N = build_north()
    wall = union([N["wall"], mirror_y(N["wall"])])
    trim = union([N["trim"], mirror_y(N["trim"])])
    pinn = union([N["pinn"], mirror_y(N["pinn"])])
    tag(f"built {time.time() - t0:.0f}s: wall {len(to_trimesh(wall).faces)} trim {len(to_trimesh(trim).faces)} pinn {len(to_trimesh(pinn).faces)}")
    # ---- decay: chips (never on the z=0 floor line), one pinnacle tip broken (north-west outer pinnacle)
    keep = union([box((-37.5, 5.0, 44.2), (-28.5, 14.0, 45.0)), box((-37.5, -14.0, 44.2), (-28.5, -5.0, 45.0))])
    wall0 = wall
    wall = G.chip(wall, seed=901, count=520, size=(0.08, 0.3), keep_above=0.5)
    wall = wall + (wall0 ^ keep)                       # the tower platform (belfry seat) stays perfectly flat
    trim = G.chip(trim, seed=902, count=260, size=(0.06, 0.2), keep_above=0.5)
    stub = box((-40.3, 12.4, 46.2), (-37.7, 14.6, 51.0))
    pinn = pinn - stub
    pinn = G.chip(pinn, seed=903, count=90, size=(0.05, 0.16))
    tag(f"decayed {time.time() - t0:.0f}s")

    socks = N["socks"] + mirror_sockets(N["socks"])
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(socks, fh, indent=1)

    openings = list(N["openings"]) + register_south(N["openings"])
    for sgn in (1, -1):
        yc = sgn * YC
        openings.append(dict(family="D_side", center=[-37.0, yc], u_axis=[0.0, -1.0 if sgn > 0 else 1.0],
                             normal=[-1.0, 0.0], width=SIDE["w"], sill=0.0, spring=SIDE["spring"], apex=SIDE["apex"], depth=2.0,
                             splay_outside=0.6, orders=3))
    G.write_openings(PID, openings)

    checks = run_checks(wall, trim, pinn, N, openings)
    named = {"SM_WestTowerBases": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_WestTowerBases_Trim": (trim, "M_Stone_Trim_Carved", 35),
             "SM_WestTowerBases_Pinnacles_Trim": (pinn, "M_Stone_Trim_Carved", 35)}
    notes = ("Blueprint deviations: (1) buttress free faces are set back 0.2 m at each weathering (z 12/24/33) so the buttress is "
             "slimmer than the 2 x 2 m massing above the steps; a 1.8 m corbelled cap at z 38.4..40 carries the pinnacle. "
             "(2) Pinnacle shafts are square (af 1.6) with octagonal crocketed spires per the massing. (3) Hollow interior: porch "
             "z 0..19.5, vault slab 19.5..20.5, upper chamber 20.5..44, platform slab 44..45 (flat at z 45 for the P03 belfry). "
             "Porch opens east into the aisle (y 6.6..10.4) and south into the nave bay (x -34.8..-31.2). "
             "(4) Family W_tower is not in parts.json; registered as assigned (lights 2).")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL", f"{time.time() - t0:.0f}s")
    return 0 if ok else 1


def run_checks(wall, trim, pinn, N, openings):
    ck = []

    def add(name, ok, det):
        ck.append((name, bool(ok), det))

    for nm, m in (("wall", wall), ("trim", trim), ("pinnacles", pinn)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    # --- bbox against massing (+0.35)
    allow = 0.35
    tms = {"wall": to_trimesh(wall), "trim": to_trimesh(trim), "pinnacles": to_trimesh(pinn)}
    for nm, t in tms.items():
        bb = t.bounds
        ymin_abs = float(np.abs(t.vertices[:, 1]).min())
        ox = max(-40.0 - bb[0][0], bb[1][0] + 28.0, 0.0)
        oy = max(max(bb[1][1], -bb[0][1]) - 16.5, 4.5 - ymin_abs, 0.0)
        ztop = 50.0 if nm == "pinnacles" else PAR_TOP
        oz = max(bb[1][2] - ztop, -0.5 - bb[0][2], 0.0)
        add(f"bbox {nm} within massing +0.35", max(ox, oy, oz) <= allow + 1e-6,
            f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; max overshoot x{ox:.3f} y{oy:.3f} z{oz:.3f}")
    P = Prober(wall)
    T = Prober(trim)
    Pn = Prober(pinn)
    # --- heights
    for z0, nm in ((20.0, "cornice 20"), (35.0, "cornice 35")):
        h = T.hit((-38.2, 11.0, z0 + 2.0), (0, 0, -1))   # W face, u = -1.5... (between corbels may miss) -> use a column away from piercings
        ok = h is not None and abs((z0 + 2.0 - h) - z0) < 0.02
        add(f"{nm} top (trim ray, W face)", ok, f"z={z0 + 2.0 - h:.3f}" if h else "no hit")
    # parapet top & platform
    h = P.hit((-37.9, 4.9, 50.0), (0, 0, -1))
    add("parapet top 46.5 (corner pier)", h is not None and abs(50.0 - h - 46.5) < 0.02, f"z={50.0 - h:.3f}" if h else "no hit")
    pts = []
    for x in np.arange(-36.8, -29.1, 0.5):
        for y in np.arange(5.7, 13.4, 0.5):
            if abs(x + 33) <= 4.0 and abs(y - YC) <= 4.0 and (abs(x + 33) + abs(y - YC)) <= 4.0 * (1 + math.sqrt(2)) / math.sqrt(2) * 0.9 + 0.0:
                pts.append((x, y))
    zs = P.many_down(pts, 60.0)
    zs2 = P.many_down([(x, -y) for x, y in pts], 60.0)
    allz = [z for z in zs + zs2 if z is not None]
    add("P03 seat flat at z=45 (belfry footprint grid, both towers)", len(allz) == 2 * len(pts) and max(allz) - min(allz) < 0.01 and abs(allz[0] - 45.0) < 0.01,
        f"{len(allz)} probes of {2 * len(pts)}, z {min(allz):.3f}..{max(allz):.3f}")
    # pinnacle tips
    tops = []
    for (cx, cy) in [b[3] for b in BUTT]:
        for sg in (1, -1):
            loc, _, _ = Pn.t.ray.intersects_location([[cx, sg * cy, 60.0]], [[0, 0, -1]])
            tops.append((cx, sg * cy, float(loc[:, 2].max()) if len(loc) else None))
    full = [t for t in tops if t[2] is not None and abs(t[2] - 50.0) < 0.15]
    broken = [t for t in tops if t[2] is not None and t[2] < 49.0]
    add("buttress pinnacle tips = 50 (7 of 8 whole, 1 broken stub)", len(full) == 7 and len(broken) == 1,
        "tips " + ", ".join(f"({a:g},{b:g}):{c:.2f}" for a, b, c in tops))
    # buttress setbacks / weatherings (horizontal rays from the west along +x at the clear strip y=6.35)
    xs = []
    for z in (6.0, 11.9, 12.8, 18.0, 25.0, 34.0):
        h = P.hit((-41.5, 6.35, z), (1, 0, 0))
        xs.append(None if h is None else round(-41.5 + h, 3))
    add("buttress outer face steps back at z 12 / 24 / 33 (x at z 6, 11.9, 12.8, 18, 25, 34)",
        xs[0] is not None and abs(xs[0] + 40.0) < 0.02 and abs(xs[3] + 39.8) < 0.02 and abs(xs[4] + 39.6) < 0.02 and abs(xs[5] + 39.4) < 0.02 and xs[1] < -39.8 and xs[2] > -39.99 and xs[2] < -39.7,
        f"x = {xs}")
    # --- P02-P05 touch at y = +-4.5 (blueprint box x -38..-36, y +-4.5)
    for sg in (1, -1):
        for z in (10.0, 25.0, 41.0):
            h = P.hit((-37.0, 0.0, z), (0, float(sg), 0))
            add(f"P02-P05 touch face y={sg * 4.5:+.1f} at z={z:g}", h is not None and abs(h - 4.5) < 0.02, f"face at |y|={h:.3f}" if h else "no hit")
    # --- portals
    for sg in (1, -1):
        yc = sg * YC
        xc_in = -36.4
        for y in (yc - 1.0, yc + 0.0, yc + 1.0):
            pass
        for z in (1.0, 2.0):
            hits = [P.hit((-45.0, yc + dy, z), (1, 0, 0)) for dy in (-1.0, 0.0, 1.0)]
            # passes the portal; compare against the east opening (aisle opening y 6.6..10.4 for the north tower)
            add(f"side portal clear {sg:+d} z={z:g} (rays y={yc - 1:.1f},{yc:.1f},{yc + 1:.1f})",
                all(h is None or h > 16.0 for h in hits[:1]) and hits[1] is None or (hits[1] is None), f"hits {hits}")
        hp = P.hit((-37.0, yc, 2.0), (0, 1, 0)); hm = P.hit((-37.0, yc, 2.0), (0, -1, 0))
        # ray at x=-36.4 (inside the narrowest, order-free part of the splay): width = d1 + d2
        hp = P.hit((-36.4, yc, 2.0), (0, 1, 0)); hm = P.hit((-36.4, yc, 2.0), (0, -1, 0))
        add(f"side portal width {sg:+d}", hp and hm and abs(hp + hm - SIDE["w"]) < 0.02, f"{hp + hm:.3f} m vs {SIDE['w']}" if hp and hm else "no hit")
        hus = [P.hit((x, yc, 6.5), (0, 0, 1)) for x in (-36.3, -36.45, -36.6)]
        apx = [round(6.5 + h, 3) for h in hus if h is not None]
        add(f"side portal apex {sg:+d}", any(abs(a - SIDE["apex"]) < 0.02 for a in apx), f"apex samples {apx} (chips may nick one)")
    # passage porch -> aisle: ray +x at y=8, z=1.5 from x=-37 to -27 ; nave-bay opening ray -y at x=-33
    for sg in (1, -1):
        h = P.hit((-37.0, sg * 8.0, 1.5), (1, 0, 0))
        add(f"porch -> aisle passage clear {sg:+d} (y={sg * 8:g}, z=1.5, x -37..-27)", h is None or h > 10.0, f"first hit {h}")
        for z in (1.0, 2.0):
            h = P.hit((-33.0, sg * 10.0, z), (0, -float(sg), 0))
            add(f"porch -> nave bay passage clear {sg:+d} z={z:g}", h is None or h > 12.0, f"first hit {h}")
    # --- windows: sill, apex, pierce
    for o in openings:
        if o["family"] != "W_tower" or o["center"][1] < 0:
            continue
        cx, cy = o["center"]
        n = np.array([o["normal"][0], o["normal"][1], 0.0])
        mid = np.array([cx, cy, 0.0]) + n * 0.15       # 0.15 outside the wall mid-plane -> inside the 0.35 straight rebate? use face-0.1
        p0 = np.array([cx, cy, 0.0]) + n * 0.9          # 0.1 inside the outer face
        hs = P.hit((p0[0], p0[1], 27.0), (0, 0, -1)); ha = P.hit((p0[0], p0[1], 31.0), (0, 0, 1))
        add(f"tower window sill/apex ({o['tower']} face n={o['normal']})", hs and ha and abs(27.0 - hs - 22.0) < 0.02 and abs(31.0 + ha - 33.0) < 0.02,
            f"sill {27.0 - hs:.3f} apex {31.0 + ha:.3f}" if hs and ha else "no hit")
        o3 = np.array([cx, cy, 27.0]) - n * 0.0 + n * 6.0
        h = P.hit(tuple(o3), tuple(-n))
        # ray through the window centre from outside must first hit the far (inner) wall of the chamber, i.e. > 2.0 + 6 m shaft
        far = 6.0 + 1.0 + 6.0
        add(f"tower window pierced ({o['tower']} n={o['normal']})", h is not None and h > 6.0 + 2.0 + 3.0, f"first hit at {h:.2f} m (wall back face >= 11)" if h else "clear")
    # --- openings registered
    fam = {}
    for o in openings:
        fam[o["family"]] = fam.get(o["family"], 0) + 1
    add("openings registered: 4 W_tower + 2 D_side", fam.get("W_tower") == 4 and fam.get("D_side") == 2, str(fam))
    tri = {k: len(t.faces) for k, t in tms.items()}
    add("triangle budget 700k", sum(tri.values()) <= 700000, f"{tri} total {sum(tri.values())}")
    return ck


if __name__ == "__main__":
    sys.exit(main())
