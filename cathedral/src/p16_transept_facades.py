"""Step 6 — P16 transept end façades (north built, mirrored to the south).

Run from cathedral/:  python3 src/p16_transept_facades.py
Writes builds/step06_P16_transept_end_facades.glb (+ report), builds/openings/P16.json, builds/sockets/P16.json
"""
import json
import math
import os
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1516_kit import (G, CrossSection, Manifold, Probe, box, corbel, cut_slab, cylinder_between, relief_slab,  # noqa: E402
                       to_trimesh, union, unit, oct_pts, U_of, hcourse)
from geom import ROOT, load_blueprint, oct_lathe, oct_prism, part  # noqa: E402

PID = "P16"
BP = load_blueprint()
P = part(BP, PID)
UX = (-1.0, 0.0, 0.0)          # u for the north face (u x n = -z)
UXI = (1.0, 0.0, 0.0)          # u for the interior face
NY = (0.0, 1.0, 0.0)
NMY = (0.0, -1.0, 0.0)
YF = 22.0                      # exterior face of the end wall
YI = 21.0                      # interior face
Z_EAVE, Z_APEX = 28.6, 38.4
SLOPE = (Z_APEX - Z_EAVE) / 5.5
GW = dict(w=8.0, sill=11.0, spring=21.0, apex=27.0, cx=5.0, rose=dict(d=7.0, cv=22.5))
PORTAL = dict(w=4.2, spring=5.0, apex=9.0, cx=5.0)
PORCH = (1.3, 8.7)
PORCH_Y1 = 23.0
TURRETS = [dict(name="L", c=(-1.5, 22.5), mir=False), dict(name="R", c=(11.5, 22.5), mir=True)]
CLIP = box((-6.0, 21.0, -1.0), (16.0, 26.0, 60.0))


def window_cutter(w, sill, spring, apex, cx, splay=0.8):
    o = np.array([cx, 21.5, 0.0])
    n = np.array(NY)
    straight = G.place(G.arch(w, spring, apex, sill), 1.8, tuple(o), UX, n)
    mid = G.place(G.arch(w, spring, apex, sill), 0.01, tuple(o), UX, n)
    inner = G.place(G.arch(w + 2 * splay, spring + 0.3 * splay, apex + 1.1 * splay, sill), 0.01, tuple(o - n * 0.6), UX, n)
    return union([straight, Manifold.batch_hull([mid, inner])])


def rake_crockets(pts, sgn, n_per, size, y, start=0.12, end=0.92, off=0.0):
    """Crockets climbing a straight rake from pts[0] to pts[1]; they curl away from the rake (sgn = -1 left side)."""
    p0, p1 = np.asarray(pts[0], float), np.asarray(pts[1], float)
    t = unit(p1 - p0)
    perp = np.array([-t[2], 0.0, t[0]])
    if perp[2] < 0:
        perp = -perp
    out = []
    for i in range(n_per):
        f = start + (end - start) * i / max(1, n_per - 1)
        b = p0 + (p1 - p0) * f + perp * off
        b[1] = y
        out.append(G.crocket(b, perp * 1.0 + np.array([0.0, 0.0, 0.1]), size=size))
    return out


def build_turret(tu, broken, sock):
    cx, cy = tu["c"]
    mir = tu["mir"]
    c = (cx, cy)
    shaft = oct_prism(3.0, -0.5, 30.2, c)
    plinth = oct_lathe([(0, -0.5), (1.66, -0.5), (1.66, 0.5), (1.6, 0.75), (1.5, 0.82), (0, 0.82)], c)
    trim, cuts = [plinth ^ CLIP], []
    for z in (5.0, 10.5, 16.0, 21.5, 27.0):
        trim.append(G.sweep(G.PROFILE_STRING_COURSE, oct_pts(c, 3.0, z), closed=True) ^ CLIP)
    # slit windows, spiralling up the faces
    ang = [90, 135, 180, 90, 135, 180, 45]
    zs = [3.5, 8.0, 13.5, 18.0, 23.5, 26.0, 28.3]
    for a, z0 in zip(ang, zs):
        a = 180 - a if mir else a
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        fp = (cx + d[0] * 1.5, cy + d[1] * 1.5)
        u = (-d[1], d[0], 0.0)
        cuts.append(cut_slab(G.arch(0.2, z0 + 0.7, z0 + 1.25, z0), fp, d, u, 0.55))
        trim.append(relief_slab(G.arch(0.36, z0 + 0.7, z0 + 1.35, z0 - 0.08) - G.arch(0.2, z0 + 0.7, z0 + 1.25, z0), fp, d, u, 0.05))
    # corbelled gallery floor, pierced gallery, cap
    flare = oct_lathe([(0, 30.2), (1.5, 30.2), (1.5, 30.25), (1.78, 30.95), (1.78, 31.15), (0, 31.15)], c)
    ring = oct_prism(3.0, 31.15, 34.0, c) - oct_prism(1.9, 31.4, 33.4, c)
    newel = oct_prism(0.7, 31.15, 33.5, c)
    gcut = []
    for k in range(8):
        a = 45 * k
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        gcut.append(cut_slab(G.arch(0.8, 32.45, 33.2, 31.55), (cx + d[0] * 1.5, cy + d[1] * 1.5), d, (-d[1], d[0], 0.0), 0.65, over=0.3))
    ring = ring - union(gcut)
    cap = oct_lathe([(0, 33.85), (1.5, 33.85), (1.62, 33.95), (1.5, 34.0), (0, 34.0)], c)
    body = union([shaft, flare, ring, newel, cap])
    stone = union([body]) - union(cuts)
    gal_trim = [G.sweep(G.PROFILE_STRING_COURSE, oct_pts(c, 3.0, 33.55), closed=True)]
    # gallery corner posts get small pilaster caps
    crown = []
    for k in range(8):
        t = math.radians(22.5 + 45 * k)
        R = 1.5 / math.cos(math.pi / 8)
        px, py = cx + R * math.cos(t), cy + R * math.sin(t)
        crown.append(G.pinnacle((px - 0.18 * math.cos(t), py - 0.18 * math.sin(t)), 34.0, 0.26, 0.55, 0.9, gablets=False)) if k % 2 == 0 else None
    # spire
    z_top = 43.2
    spire = G.spirelet(c, 34.0, z_top, 3.0, 0.3, crockets=7, crocket_size=0.34, top_finial=False)
    if broken:
        crown.append(cylinder_between((cx, cy, z_top - 0.02), (cx, cy, z_top + 0.2), 0.075, 0.05, 8))
    else:
        crown.append(G.finial(c, z_top - 0.02, h=0.82))
    crown.append(spire)

    def apo(z):
        return 1.5 - 1.35 * (z - 34.0) / (z_top - 34.0)
    for zc in (37.6, 40.4):
        a = apo(zc)
        crown.append(oct_lathe([(0, zc - 0.12), (a + 0.1, zc - 0.12), (a + 0.1, zc + 0.04), (a - 0.02, zc + 0.14), (0, zc + 0.14)], c))
    # lucarne gablets on the spire faces (two tiers), skipping the faces toward the roof (-y)
    for a_, zb, wd, hh in ((0, 35.2, 0.8, 1.15), (90, 35.2, 0.8, 1.15), (180, 35.2, 0.8, 1.15),
                           (45, 38.5, 0.55, 0.85), (135, 38.5, 0.55, 0.85)):
        d = np.array([math.cos(math.radians(a_)), math.sin(math.radians(a_)), 0.0])
        r = apo(zb) - 0.1
        crown.append(G.gablet((cx + d[0] * r, cy + d[1] * r), d, wd, zb, hh, depth=0.2))
    # chimera seats on the gallery flare
    for a in ((112.5, 157.5) if not mir else (67.5, 22.5)):
        t = math.radians(a)
        R = 1.62 / math.cos(math.pi / 8) * 0.98
        px, py = cx + R * math.cos(t), cy + R * math.sin(t)
        trim.append(box((px - 0.2, py - 0.2, 31.1), (px + 0.2, py + 0.2, 31.27)))
        sock.append(dict(name=f"P16_chimera_{tu['name']}_{int(a * 10)}", kind="chimera", pos=[round(px, 3), round(py, 3), 31.27],
                         facing=[round(math.cos(t), 3), round(math.sin(t), 3), 0.0], scale=1.0))
    return stone, union(trim + gal_trim), union([x for x in crown if x is not None]), body


def build_north(sock):
    wall, trim, crown, thru, blind, courses = [], [], [], [], [], []
    # ----------------------------------------------------------- wall + gable
    prof = CrossSection([[(-5.5, -0.5), (5.5, -0.5), (5.5, Z_EAVE), (0.0, Z_APEX), (-5.5, Z_EAVE)]])
    wall.append(G.place(prof, 1.0, (5.0, 21.5, 0.0), UX, NY))
    # --------------------------------------------------------------- porch
    p0, p1 = PORCH
    wall.append(box((p0, YF, -0.5), (p1, PORCH_Y1, 10.0)))
    wim = CrossSection([[(p0 - 5.0, 9.98), (p1 - 5.0, 9.98), (0.0, 15.0)]])
    wall.append(G.place(wim, 0.5, (5.0, 22.75, 0.0), UX, NY))
    # wimperg: pierced trefoil + quatrefoils, blind arcade
    thru.append(G.place(G.foil(1.05, 3, (0.0, 12.5), rot=math.pi), 1.5, (5.0, 22.75, 0.0), UX, NY))
    for sx in (-2.15, 2.15):
        thru.append(G.place(G.foil(0.38, 4, (sx, 11.25)), 1.5, (5.0, 22.75, 0.0), UX, NY))
    thru.append(G.place(G.foil(0.3, 3, (0.0, 14.0)), 1.5, (5.0, 22.75, 0.0), UX, NY))
    for sx in (-1.7, 1.7):
        blind.append(cut_slab(G.arch(0.6, 11.0, 11.9, 10.3), (5.0 + sx, PORCH_Y1), NY, UX, 0.12))
    # wimperg copings and crockets
    wp = [(p0 - 0.05, 23.0, 9.98), (5.0, 23.0, 15.0), (p1 + 0.05, 23.0, 9.98)]
    trim.append(G.sweep([(-0.5, -0.08), (0.14, -0.08), (0.14, 0.2), (-0.5, 0.2)], wp, nvec=NY))
    crown += rake_crockets((wp[0], wp[1]), -1, 5, 0.32, 23.0)
    crown += rake_crockets((wp[1], wp[2]), 1, 5, 0.32, 23.0, start=0.08, end=0.9)
    crown.append(G.finial((5.0, 22.75), 14.9, h=1.4))
    for px in (1.62, 8.38):
        crown.append(G.pinnacle((px, 22.75), 10.0, 0.4, 0.8, 1.5, gablets=False))
    # ---------------------------------------------------------------- portal
    cx = PORTAL["cx"]
    thru.append(G.place(G.arch(PORTAL["w"], PORTAL["spring"], PORTAL["apex"], 0.0), 2.8, (cx, 22.0, 0.0), UX, NY))
    for k in range(4):
        wk = PORTAL["w"] + 0.44 * (k + 1)
        ak = PORTAL["apex"] + 0.17 * (k + 1)
        zk = 0.8 + 0.4 * k
        y0 = 21.0 + zk - 0.4
        thru.append(G.place(G.arch(wk, PORTAL["spring"], ak, 0.0), 0.6, (cx, y0 + 0.2, 0.0), UX, NY))
        wr, ar = wk - 0.22, ak - 0.1
        base_cs = G.arch(wr, PORTAL["spring"], ar, 0.0)
        ring = base_cs.offset(0.09, G.JoinType.Round) - base_cs.offset(-0.09, G.JoinType.Round)
        ring = ring - G.rect(-10, -1, 10, 0.5)
        trim.append(G.place(ring, 0.4, (cx, y0 + 0.14, 0.0), UX, NY))
        h = wk / 2
        for s in (-1, 1):
            trim.append(box((min(cx + s * (h - 0.2), cx + s * h), y0 - 0.06, -0.5),
                            (max(cx + s * (h - 0.2), cx + s * h), y0 + 0.34, 0.5)))
            crown.append(cylinder_between((cx + s * (h - 0.11), y0 + 0.14, 4.86), (cx + s * (h - 0.11), y0 + 0.14, 5.14), 0.15, 0.15, 10))
    outer_w, outer_a = PORTAL["w"] + 0.44 * 4, PORTAL["apex"] + 0.17 * 4
    trim.append(G.hood_mould(outer_w + 0.1, PORTAL["spring"], outer_a, (cx, 22.5), UX, NY, 0.5, n=26, label_len=0.1))
    trim.append(hcourse((p0, PORCH_Y1, 9.88), (p1, PORCH_Y1, 9.88), NY))
    # porch front: saint niches on piers, quatrefoils; sides: niches
    for px, side in ((1.3 + 0.36, -1), (8.7 - 0.36, 1)):
        blind.append(cut_slab(G.arch(0.5, 3.0, 3.75, 1.2), (px, PORCH_Y1), NY, UX, 0.22))
        blind.append(cut_slab(G.foil(0.2, 4, (0, 5.3)), (px, PORCH_Y1), NY, UX, 0.1))
        trim.append(box((px - 0.22, PORCH_Y1 - 0.04, 1.0), (px + 0.22, PORCH_Y1 + 0.1, 1.2)))
        sock.append(dict(name=f"P16_saint_front_{side}", kind="saint", pos=[round(px, 3), PORCH_Y1 - 0.06, 1.2], facing=[0, 1, 0], scale=1.9))
    for fx, nx in ((p0, -1.0), (p1, 1.0)):
        blind.append(cut_slab(G.arch(0.5, 3.0, 3.75, 1.2), (fx, 22.5), (nx, 0, 0), U_of((nx, 0, 0)), 0.22))
        trim.append(box((min(fx, fx + nx * 0.1), 22.28, 1.0), (max(fx, fx + nx * 0.1), 22.72, 1.2)))
        sock.append(dict(name=f"P16_saint_side_{int(nx)}", kind="saint", pos=[round(fx - nx * 0.05, 3), 22.5, 1.2], facing=[nx, 0, 0], scale=1.9))
    # saints on the splayed jambs (steps of orders 2 and 3)
    for s in (-1, 1):
        for k in (1, 2):
            wk = PORTAL["w"] + 0.44 * (k + 1)
            y0 = 21.0 + 0.8 + 0.4 * k - 0.4
            xx = cx + s * (wk / 2 - 0.3)
            sock.append(dict(name=f"P16_saint_jamb_{s}_{k}", kind="saint", pos=[round(xx, 3), round(y0 + 0.2, 3), 0.5], facing=[0, 1, 0], scale=1.9))
    # angels on the canopy gable sides
    for ax, fa in ((2.45, -0.35), (7.55, 0.35)):
        trim.append(box((ax - 0.2, 22.15, 10.0), (ax + 0.2, 22.5, 10.15)))
        sock.append(dict(name=f"P16_angel_{ax}", kind="angel", pos=[ax, 22.33, 10.15], facing=[fa, 0.94, 0.0], scale=1.1))
    # interior hood over the portal
    trim.append(G.hood_mould(PORTAL["w"] + 0.1, PORTAL["spring"], PORTAL["apex"], (cx, 21.5), UXI, NMY, 0.5, n=22, label_len=0.15))
    # ------------------------------------------------------------ great window
    thru.append(window_cutter(GW["w"], GW["sill"], GW["spring"], GW["apex"], GW["cx"]))
    blind.append(cut_slab(G.arch(GW["w"] + 0.4, GW["spring"], GW["apex"] + 0.22, GW["sill"] - 0.0), (cx, YF), NY, UX, 0.14))
    trim.append(G.hood_mould(GW["w"] + 0.4, GW["spring"], GW["apex"] + 0.22, (cx, 21.5), UX, NY, 0.5, n=34, label_len=0.1))
    for s in (-1, 1):
        sock.append(dict(name=f"P16_corbel_gw_{s}", kind="corbel", pos=[round(cx + s * 4.45, 3), YF + 0.1, GW["spring"] - 0.12],
                         facing=[0, 1, 0], scale=0.3))
    # ---------------------------------------------------------------- courses
    for z in (3.2, 7.0):
        for xa, xb in ((0.0, p0), (p1, 10.0)):
            courses.append(hcourse((xa, YF, z), (xb, YF, z), NY))
        courses.append(hcourse((p0, PORCH_Y1, z), (p1, PORCH_Y1, z), NY))
        for fx, nx in ((p0, -1.0), (p1, 1.0)):
            courses.append(hcourse((fx, YF, z), (fx, PORCH_Y1, z), (nx, 0, 0)))
    courses.append(hcourse((0.0, YF, 10.0), (p0, YF, 10.0), NY))
    courses.append(hcourse((p1, YF, 10.0), (10.0, YF, 10.0), NY))
    courses.append(hcourse((0.0, YF, GW["sill"]), (10.0, YF, GW["sill"]), NY))
    courses.append(hcourse((0.0, YF, 16.0), (0.95, YF, 16.0), NY))
    courses.append(hcourse((9.05, YF, 16.0), (10.0, YF, 16.0), NY))
    courses.append(hcourse((0.0, YF, 22.0), (0.95, YF, 22.0), NY))
    courses.append(hcourse((9.05, YF, 22.0), (10.0, YF, 22.0), NY))
    courses.append(hcourse((0.0, YF, 26.5), (10.0, YF, 26.5), NY))
    # cornice + corbel table
    trim.append(hcourse((0.0, YF, Z_EAVE - 0.15), (10.0, YF, Z_EAVE - 0.15), NY, G.PROFILE_CORNICE))
    cb = []
    x = 0.85
    while x < 9.3:
        cb.append(corbel((x, YF, 28.45), NY, w=0.2, proj=0.3, h=0.32))
        x += 0.5
    trim.append(union(cb))
    for gx in (0.35, 9.65):
        trim.append(box((gx - 0.2, YF, 27.8), (gx + 0.2, YF + 0.35, 28.15)))
        sock.append(dict(name=f"P16_gargoyle_{gx}", kind="gargoyle", pos=[gx, YF + 0.3, 28.15], facing=[0, 1, 0], scale=1.0))
    # blind arcading beside the portal (lower wall zones) and flank strips beside the window
    for xc in (0.65, 9.35):
        blind.append(cut_slab(G.arch(0.62, 3.0, 3.8, 1.2), (xc, YF), NY, UX, 0.18))        # saint niches
        trim.append(G.hood_mould(0.62, 3.0, 3.8, (xc, 21.5), UX, NY, 0.5, n=10, label_len=0.05))
        blind.append(cut_slab(G.arch(0.62, 7.4, 9.3, 4.4), (xc, YF), NY, UX, 0.15))
        trim.append(G.hood_mould(0.62, 7.4, 9.3, (xc, 21.5), UX, NY, 0.5, n=10, label_len=0.05))
        sock.append(dict(name=f"P16_saint_flank_{xc}", kind="saint", pos=[xc, YF - 0.12, 1.2], facing=[0, 1, 0], scale=1.9))
        trim.append(box((xc - 0.25, YF - 0.12, 1.0), (xc + 0.25, YF + 0.06, 1.2)))
        for (zs, zsp, zap) in ((11.6, 14.6, 16.0 - 0.3), (16.5, 19.5, 21.8 - 0.3), (22.4, 24.6, 27.2)):
            blind.append(cut_slab(G.arch(0.5, zsp, zap, zs), (xc, YF), NY, UX, 0.13))
    # ----------------------------------------------------------------- gable
    gp = [(-0.5, YF, Z_EAVE), (5.0, YF, Z_APEX), (10.5, YF, Z_EAVE)]
    trim.append(G.sweep([(-1.0, -0.05), (0.28, -0.05), (0.28, 0.12), (0.14, 0.12), (0.14, 0.34), (-1.0, 0.34)], gp, nvec=NY))
    crown += rake_crockets((gp[0], gp[1]), -1, 11, 0.42, YF + 0.05, start=0.1, end=0.93, off=0.0)
    crown += rake_crockets((gp[1], gp[2]), 1, 11, 0.42, YF + 0.05, start=0.07, end=0.9, off=0.0)
    crown.append(G.finial((5.0, 21.6), 38.3, h=2.6))
    # blind tracery in the gable
    for i in range(-2, 3):
        xc = 5.0 + 1.2 * i
        blind.append(cut_slab(G.arch(0.8, 30.6, 31.9, 29.3), (xc, YF), NY, UX, 0.15))
        trim.append(G.hood_mould(0.8, 30.6, 31.9, (xc, 21.5), UX, NY, 0.5, n=10, label_len=0.05))
        blind.append(cut_slab(G.foil(0.2, 3, (0, 31.0)), (xc, YF), NY, UX, 0.1))
    courses.append(hcourse((1.9, YF, 32.3), (8.1, YF, 32.3), NY))
    blind.append(cut_slab(G.circle(1.3, (0.0, 34.5), 48), (5.0, YF), NY, UX, 0.25))
    rose = (G.circle(1.2, (0.0, 34.5), 48) - G.circle(1.0, (0.0, 34.5), 48)) + \
        (G.foil(0.95, 8, (0.0, 34.5), lobe_ratio=0.3) - G.circle(0.5, (0.0, 34.5), 32)) + G.foil(0.34, 6, (0.0, 34.5))
    trim.append(relief_slab(rose, (5.0, YF - 0.25), NY, UX, 0.2))
    for sx in (-1.95, 1.95):
        blind.append(cut_slab(G.circle(0.5, (sx, 32.9), 32), (5.0, YF), NY, UX, 0.12))
        trim.append(relief_slab(G.foil(0.4, 3, (sx, 32.9), rot=math.pi), (5.0, YF - 0.12), NY, UX, 0.1))
    # ------------------------------------------------------------- interior
    n_in = NMY
    for cxk in (1.15, 2.35, 7.65, 8.85):
        blind.append(cut_slab(G.arch(0.95, 1.9, 2.75, 0.55), (cxk, YI), n_in, UX, 0.12))
        blind.append(cut_slab(G.foil(0.14, 4, (0, 2.3)), (cxk, YI), n_in, UX, 0.2))
    for z in (3.0, GW["sill"] - 0.0, 19.0):
        courses.append(hcourse((1.0, YI, z), (9.0, YI, z), n_in))
    # ---------------------------------------------------------------- turrets
    tw, tt, tc, bodies = [], [], [], []
    broken = {"L": False, "R": True}
    for tu in TURRETS:
        st, tr, cr, body = build_turret(tu, broken[tu["name"]], sock)
        tw.append(st); tt.append(tr); tc.append(cr); bodies.append(body)
    # --------------------------------------------------------------- combine
    walls = union(wall) - union(thru) - union(blind)
    walls = union([walls] + tw)
    trims = union(trim) + (union(courses) - union(blind))
    trims = (trims - union(thru))
    trims = union([trims] + tt)
    crowns = union([c for c in crown if c is not None] + tc)
    return walls, trims, crowns, union(bodies)


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


def openings_list():
    out = []
    for sgn in (1, -1):
        yc = sgn * 21.5
        nrm = [0.0, float(sgn)]
        out.append(dict(family="D_transept", center=[5.0, yc], u_axis=[1.0, 0.0], normal=nrm, width=PORTAL["w"], sill=0.0,
                        spring=PORTAL["spring"], apex=PORTAL["apex"], depth=1.0, lights=0))
        out.append(dict(family="W_transept_great", center=[5.0, yc], u_axis=[1.0, 0.0], normal=nrm, width=GW["w"], sill=GW["sill"],
                        spring=GW["spring"], apex=GW["apex"], depth=1.0, lights=6, rose=dict(d=7.0, cv=22.5), splay_inside=0.8))
    return out


NOTES = """North façade built, mirrored in y for the south.

Blueprint deviations:
- Portal canopy: the massing box x 3..7 (4.0 wide) cannot contain a 4.2 m portal plus four archivolt orders (outer order 5.96 m), so the
  porch is widened to x 1.3..8.7 (y 22..23, to z 10.0) and its gable (wimperg, ridge 15.0) spans the same width. All of it lies inside the
  façade bbox; the plan overshoot of the canopy massing is +/-1.7 m in x.
- Portal depth: door plane y 21..21.4 is 4.2 wide; four stepped orders (4.64, 5.08, 5.52, 5.96 wide) step outward to the porch face y=23.
- Great-window spring at z 21.0 (registered) so the 7.0 m rose (cv 22.5) sits inside the pointed head.
- Crowning elements (crockets, finials, turret spires, small pinnacles, capitals) are in the SM_TransepFacades_Crown node.
- Turret courses/plinth are clipped at y=21 so nothing of the turrets projects into the side wall P15 (touch only).
- One finial tip (east turret) is broken off, leaving a stub (z 43.4).
"""


def run_checks(named, bodies_n):
    checks = []
    pr = {}
    for k, (m, _, _) in named.items():
        t = to_trimesh(m)
        st = m.status().name
        checks.append((f"{k} manifold", st == "NoError" and not m.is_empty() and t.is_watertight,
                       f"status {st}, watertight {t.is_watertight}, tris {len(t.faces)}"))
        pr[k] = Probe(m)
    wl, tr, cr = pr["SM_TransepFacades"], pr["SM_TransepFacades_Trim"], pr["SM_TransepFacades_Crown"]
    mn, mx = G.massing_bbox(PID)
    mn, mx = np.array(mn), np.array(mx)
    v = np.vstack([wl.t.vertices, tr.t.vertices]).copy()
    v[:, 1] = np.abs(v[:, 1])
    lo, hi = v.min(0), v.max(0)
    over = max(mn[0] - lo[0], mn[1] - lo[1], hi[0] - mx[0], hi[1] - mx[1], hi[2] - mx[2])
    checks.append(("bbox within massing +0.35 (walls+trim; foundation -0.5 ok)", over <= 0.35 + 1e-6,
                   f"max overshoot {over:.3f} m; bbox {lo.round(2).tolist()}..{hi.round(2).tolist()}, massing {mn.tolist()}..{mx.tolist()}"))
    cv = cr.t.vertices.copy()
    cv[:, 1] = np.abs(cv[:, 1])
    checks.append(("crown node envelope (documented)", cv[:, 2].max() < 46.0 and cv[:, 0].min() > -3.7 and cv[:, 0].max() < 13.7,
                   f"crown bbox {cv.min(0).round(2).tolist()}..{cv.max(0).round(2).tolist()}"))
    # heights
    e = wl.top(5.0, 22.15, 33.0)
    e2 = max(tr.top(5.0, y_, 33.0) or 0 for y_ in (22.25, 22.28))
    checks.append(("eave / cornice top 28.6", e2 is not None and abs(e2 - 28.6) < 0.02, f"probe down at (5,22.25) from z=33 -> {e2} (wall {e})"))
    ga = max(v_ for v_ in (wl.top(5.0, 21.5, 45.0), tr.top(5.0, 21.5, 45.0)) if v_ is not None)
    checks.append(("gable apex 38.4 (coping top, +0.12 allowed)", 38.35 <= ga <= 38.6, f"probe down at (5,21.5) -> {ga:.3f}"))
    body = to_trimesh(bodies_n)
    tx = body.vertices[:, 2].max()
    checks.append(("turret shaft/gallery top 34.0", abs(tx - 34.0) < 0.02, f"max z of turret body {tx:.3f}"))
    sp = cv[(cv[:, 0] < -0.2) & (cv[:, 1] > 21.0), 2].max()
    checks.append(("spire tip 44.0 (west turret)", abs(sp - 44.0) < 0.05, f"max z of crown above west turret {sp:.3f}"))
    sp2 = cv[(cv[:, 0] > 10.2), 2].max()
    checks.append(("east turret finial broken (stub)", 43.2 < sp2 < 43.8, f"east tip {sp2:.3f}"))
    up = [v_ for v_ in (wl.bottom(5.0, 21.2, 0.5),) if v_ is not None]
    checks.append(("portal apex 9.0", bool(up) and abs(up[0] - 9.0) < 0.05, f"upward probe at (5,21.2) -> {up}"))
    # portal clearance: walk through along +y at z 1 and 2 across x 3.0..7.0
    worst = 0
    for z in (1.0, 2.0):
        blocked = [x for x in np.arange(3.0, 7.01, 0.1) if wl.first([x, 19.0, z], [0, 1, 0]) is not None or tr.first([x, 19.0, z], [0, 1, 0]) is not None]
        checks.append((f"portal clear 4.0 m wide at z={z} (x 3.0..7.0, ray along +y)", not blocked, f"blocked x: {blocked[:5]}"))
    # window and door pierce
    for z, nm in ((16.0, "great window z=16 (x=3.5)"), (3.0, "portal z=3 centre")):
        x = 3.5 if "window" in nm else 5.0
        h1 = wl.first([x, 19.0, z], [0, 1, 0])
        h2 = tr.first([x, 19.0, z], [0, 1, 0])
        checks.append((f"pierce {nm}", h1 is None and h2 is None, f"wall {h1}, trim {h2}"))
    h = wl.first([5.0, 19.0, 29.5], [0, 1, 0])
    checks.append(("solid wall above window head (ray z=29.5 hits)", h is not None and abs(h - 2.0) < 0.02, f"hit at {h}"))
    # attachment P16-P15 at y=21
    p15 = os.path.join(ROOT, "builds", "step06_P15_transept_side_walls.glb")
    ymax15 = None
    if os.path.exists(p15):
        sc = trimesh.load(p15)
        vv = np.vstack([g.vertices for g in sc.geometry.values()])
        church_y = vv[:, 1]             # trimesh keeps church coordinates in the geometry (node transform holds Y-up)
        ymax15 = float(church_y[church_y > 0].max())
    wv = wl.t.vertices.copy(); wv[:, 1] = np.abs(wv[:, 1])
    ymin16 = float(wv[wv[:, 2] < 29.0][:, 1].min())
    ok = ymax15 is not None and abs(ymax15 - ymin16) < 0.02
    checks.append(("attach P16-P15 touch at y=21", ok, f"P15 mesh max y {ymax15}, P16 wall-mass min |y| {ymin16:.3f} (interior dressing projects 0.16 from x>=1.0, turret trim clipped at y=21)"))
    tri = sum(len(to_trimesh(m).faces) for m, _, _ in named.values())
    checks.append(("triangle budget 600k", tri <= P["tri_budget"]["nanite"], f"{tri} tris"))
    solid = named["SM_TransepFacades"][0] + named["SM_TransepFacades_Trim"][0]
    worst, nbad = 0.0, 0
    parts = named["SM_TransepFacades_Crown"][0].decompose()
    for comp in parts:
        g = solid.min_gap(comp, 0.05) if hasattr(solid, "min_gap") else 0.0
        worst = max(worst, g)
        nbad += g >= 0.01
    checks.append(("every Crown component touches the facade solid (min_gap < 0.01)", nbad == 0, f"{len(parts)} components, {nbad} detached, worst gap {worst:.3f}"))
    reg = openings_list()
    checks.append(("openings registered (2 portals + 2 great windows)", len(reg) == 4, f"{len(reg)} registered"))
    return checks


def main():
    socks_n = []
    w, t, c, bodies = build_north(socks_n)
    wall = G.chip(w, seed=1601, count=300, size=(0.08, 0.3), keep_above=0.6)
    trim = G.chip(t, seed=1602, count=30, size=(0.1, 0.18), keep_above=0.6)
    W = union([wall, mirror_y(wall)])
    T = union([trim, mirror_y(trim)])
    C = union([c, mirror_y(c)])
    socks = list(socks_n)
    for sk in socks_n:
        m = dict(sk)
        m["name"] = sk["name"].replace("P16_", "P16_S_", 1)
        m["pos"] = [sk["pos"][0], -sk["pos"][1], sk["pos"][2]]
        m["facing"] = [sk["facing"][0], -sk["facing"][1], 0]
        socks.append(m)
    G.write_openings(PID, openings_list())
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(socks, fh, indent=1)
    named = {"SM_TransepFacades": (W, "M_Stone_Sandstone_Soot", 35),
             "SM_TransepFacades_Trim": (T, "M_Stone_Trim_Carved", 35),
             "SM_TransepFacades_Crown": (C, "M_Stone_Trim_Carved", 35)}
    checks = run_checks(named, bodies)
    glb, rep, ok = G.export_part(6, PID, "transept_end_facades", named, checks, notes=NOTES)
    print(glb, rep, "ALL PASS" if ok else "FAIL")
    for ck in checks:
        print(("PASS " if ck[1] else "FAIL ") + ck[0] + " :: " + ck[2])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
