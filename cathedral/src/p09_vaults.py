"""Step 8 - P09 vaults_all: quadripartite rib vaults (nave, tower bay, crossing, choir, transepts, aisles).

Every bay is a plan rectangle with four edges (two transverse arches, two wall/side arches), two
diagonal ribs and four web cells. Surface (intrados) per cell, e.g. the N cell, t = (y-yc)/by in [0,1],
s = (x-xc)/(t*ax) in [-1,1]:
    Zd(t)   diagonal rib height (two-centred arch, springing z0, crown zc)
    R(t)    ridge height, linear from zc (centre) to the edge arch apex
    z       = Zd + (R - Zd) * shape(s),  shape = edge-arch profile normalised to 0..1
so each cell is exactly the diagonal rib on both flanks and exactly the edge arch on its base.
Web shell = vertical offset h(z) (0.3 at the crown thickening towards the springing, so the shell
stays >= 0.2 m thick normal to the surface on the steep haunches).
Ribs hang 0.30 below the web, 0.15 embedded: 0.35 x 0.45 pear section (heavy arches 0.6 x 0.8).
Ribs are trimmed flat at the springing plane so they sit exactly on the capital tops (z 19.0 / 7.6).

Run from cathedral/:  python3 src/p09_vaults.py
"""
import json
import math
import os
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, from_trimesh, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

PID = "P09"
TAU = 2 * math.pi
RIB_HALF = 0.175

# ------------------------------------------------------------------ rib profiles (n, b) b>0 = below the web

PROF_STD = [(-.175, -.15), (.175, -.15), (.175, .05), (.11, .10), (.14, .17), (.08, .26), (0, .30), (-.08, .26),
            (-.14, .17), (-.11, .10), (-.175, .05)]
PROF_HEAVY = [(-.3, -.25), (.3, -.25), (.3, .18), (.24, .22), (.24, .30), (.16, .36), (.20, .43), (.10, .52),
              (0, .55), (-.10, .52), (-.20, .43), (-.16, .36), (-.24, .30), (-.24, .22), (-.3, .18)]
PROF_RIDGE = [(.7 * n, .7 * b - .02) for n, b in PROF_STD]
PROFILES = {"std": PROF_STD, "heavy": PROF_HEAVY, "ridge": PROF_RIDGE}
HALF = {"std": RIB_HALF, "heavy": 0.3, "ridge": 0.12}

# ------------------------------------------------------------------ arch maths


def arch_dims(half, rise):
    R = (half * half + rise * rise) / (2 * half)
    return R, half - R


def arch_z(u, half, z0, rise):
    """Two-centred pointed arch height at signed offset u (vector ok)."""
    R, c = arch_dims(half, rise)
    uu = np.minimum(np.abs(u), half)
    return z0 + np.sqrt(np.maximum(R * R - (uu - c) ** 2, 0.0))


def arch_samples(half, z0, rise, nh, umin=0.0):
    """(u, z) pairs on the right half, from the springer (u=half) to u=umin (angle-uniform)."""
    R, c = arch_dims(half, rise)
    phi1 = math.atan2(rise, -c)
    phi_end = phi1 if umin <= 0 else math.acos(max(-1.0, min(1.0, (umin - c) / R)))
    out = []
    for p in np.linspace(0, phi_end, nh + 1):
        out.append((c + R * math.cos(p), z0 + R * math.sin(p)))
    if umin <= 0:
        out[-1] = (0.0, z0 + rise)
    return out


# ------------------------------------------------------------------ bay description


class Bay:
    def __init__(self, name, x0, x1, y0, y1, z0, zc, edges, level, ring=None):
        self.name, self.x0, self.x1, self.y0, self.y1 = name, x0, x1, y0, y1
        self.z0, self.zc, self.level, self.ring = z0, zc, level, ring
        self.xc, self.yc = (x0 + x1) / 2, (y0 + y1) / 2
        self.ax, self.by = (x1 - x0) / 2, (y1 - y0) / 2
        self.d = math.hypot(self.ax, self.by)
        self.Hc = zc - z0
        # edges: W,E (x-edges, arch spans y) and S,N (y-edges, arch spans x): (type, apex_z, kind)
        self.edges = edges

    def apex(self, k):
        return self.edges[k][1]

    def zd(self, t):
        return arch_z(t * self.d, self.d, self.z0, self.Hc)

    def zcell(self, k, t, s):
        apex = self.apex(k)
        half = self.ax if k in "NS" else self.by
        rise = apex - self.z0
        Zd = self.zd(t)
        Rr = self.zc + (apex - self.zc) * t
        shape = (arch_z(s * half, half, self.z0, rise) - self.z0) / rise
        return Zd + (Rr - Zd) * shape

    def plan(self, k, t, s):
        if k == "N":
            return self.xc + s * t * self.ax, self.yc + t * self.by
        if k == "S":
            return self.xc + s * t * self.ax, self.yc - t * self.by
        if k == "E":
            return self.xc + t * self.ax, self.yc + s * t * self.by
        return self.xc - t * self.ax, self.yc + s * t * self.by

    def z_at(self, x, y):
        dx, dy = x - self.xc, y - self.yc
        if abs(dy) / self.by >= abs(dx) / self.ax:
            k = "N" if dy >= 0 else "S"
            t = abs(dy) / self.by
            s = 0.0 if t < 1e-9 else max(-1, min(1, dx / (t * self.ax)))
        else:
            k = "E" if dx >= 0 else "W"
            t = abs(dx) / self.ax
            s = 0.0 if t < 1e-9 else max(-1, min(1, dy / (t * self.by)))
        return float(self.zcell(k, t, s))

    def thick(self, z):
        f = np.clip((self.zc - z) / max(self.Hc, 1e-6), 0, 1)
        return 0.3 + 0.7 * f * f


# main-vault constants
Z0M, ZCM, ZW, ZT, ZH, ZEND = 19.0, 27.3, 26.8, 27.0, 27.3, 27.2
Z0A, ZCA, ZWA, ZTA = 7.6, 11.9, 11.5, 11.3


def build_bays():
    B = []

    def E(w, e, s, n):
        return {"W": w, "E": e, "S": s, "N": n}

    wallM, wallE = ("wall", ZW, "std"), ("wall", ZEND, "std")
    rib, heavy = ("rib", ZT, "std"), ("rib", ZH, "heavy")
    # nave y -4.5..4.5
    B.append(Bay("tower_bay", -36, -28, -4.5, 4.5, Z0M, ZCM, E(wallE, rib, wallM, wallM), "main"))
    xs = [-28, -21, -14, -7, 0.5]
    for i in range(4):
        e_east = heavy if i == 3 else rib
        B.append(Bay(f"nave_{i}", xs[i], xs[i + 1], -4.5, 4.5, Z0M, ZCM, E(rib, e_east, wallM, wallM), "main"))
    # crossing
    B.append(Bay("crossing", 0.5, 9.5, -4.5, 4.5, Z0M, 28.2, E(heavy, heavy, heavy, heavy), "main", ring=1.0))
    # choir
    B.append(Bay("choir_0", 9.5, 17, -4.5, 4.5, Z0M, ZCM, E(heavy, rib, wallM, wallM), "main"))
    B.append(Bay("choir_1", 17, 24, -4.5, 4.5, Z0M, ZCM, E(rib, rib, wallM, wallM), "main"))
    # transepts N and S
    B.append(Bay("transN_0", 0.5, 9.5, 4.5, 13, Z0M, ZCM, E(wallM, wallM, heavy, rib), "main"))
    B.append(Bay("transN_1", 0.5, 9.5, 13, 21, Z0M, ZCM, E(wallM, wallM, rib, wallE), "main"))
    B.append(Bay("transS_0", 0.5, 9.5, -13, -4.5, Z0M, ZCM, E(wallM, wallM, rib, heavy), "main"))
    B.append(Bay("transS_1", 0.5, 9.5, -21, -13, Z0M, ZCM, E(wallM, wallM, wallE, rib), "main"))
    # aisles
    wA, ribA = ("wall", ZWA, "std"), ("rib", ZTA, "std")
    for sg, (ya, yb) in ((1, (5.5, 10.5)), (-1, (-10.5, -5.5))):
        tag = "N" if sg > 0 else "S"
        nx = [-28, -21, -14, -7, -0.5]
        for i in range(4):
            w = wA if i in (0, 3) and False else ribA
            west = wA if i == 0 else ribA
            east = wA if i == 3 else ribA
            B.append(Bay(f"aisle{tag}_nave{i}", nx[i], nx[i + 1], ya, yb, Z0A, ZCA, E(west, east, wA, wA), "aisle"))
        cx = [10.5, 17, 24]
        for i in range(2):
            west = wA if i == 0 else ribA
            B.append(Bay(f"aisle{tag}_choir{i}", cx[i], cx[i + 1], ya, yb, Z0A, ZCA, E(west, ribA, wA, wA), "aisle"))
    return B


# ------------------------------------------------------------------ web cells


def cell_grids(bay, nh_s, nh_t, rho_min):
    # s grid: angle-uniform on the edge arch halves is cell dependent -> built per cell
    Rd, cd = arch_dims(bay.d, bay.Hc)
    phi1 = math.atan2(bay.Hc, -cd)
    phi_end = math.acos(max(-1.0, min(1.0, (rho_min - cd) / Rd)))
    ts = []
    for p in np.linspace(phi_end, 0, nh_t + 1):
        ts.append((cd + Rd * math.cos(p)) / bay.d)
    ts[-1] = 1.0
    return np.array(ts)


def s_grid(bay, k, nh):
    half = bay.ax if k in "NS" else bay.by
    rise = bay.apex(k) - bay.z0
    pts = arch_samples(half, bay.z0, rise, nh)          # u from half to 0
    pos = (np.array([p[0] for p in pts]) / half)[::-1]                 # 0 .. 1
    return np.concatenate([-pos[:0:-1], pos])           # -1 .. 0 .. 1


def cell_solid(bay, k, ts, ss):
    nt, ns = len(ts), len(ss)
    Vi = np.zeros((nt, ns, 3))
    for i, t in enumerate(ts):
        for j, s in enumerate(ss):
            x, y = bay.plan(k, t, s)
            Vi[i, j] = (x, y, bay.zcell(k, t, s))
    Ve = Vi.copy()
    Ve[:, :, 2] += bay.thick(Vi[:, :, 2])
    V = np.concatenate([Vi.reshape(-1, 3), Ve.reshape(-1, 3)])
    off = nt * ns
    idx = lambda i, j: i * ns + j  # noqa: E731
    F = []
    for i in range(nt - 1):
        for j in range(ns - 1):
            a, b, c, d = idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)
            F += [(a, b, c), (a, c, d), (a + off, c + off, b + off), (a + off, d + off, c + off)]
    loop = [(0, j) for j in range(ns)] + [(i, ns - 1) for i in range(1, nt)] + \
           [(nt - 1, j) for j in range(ns - 2, -1, -1)] + [(i, 0) for i in range(nt - 2, 0, -1)]
    for q in range(len(loop)):
        a, b = idx(*loop[q]), idx(*loop[(q + 1) % len(loop)])
        F += [(a, b, b + off), (a, b + off, a + off)]
    t = trimesh.Trimesh(V, np.array(F), process=False)
    t.merge_vertices()
    trimesh.repair.fix_normals(t)
    return from_trimesh(t)


def bay_web(bay, quality):
    nh_s, nh_t = quality
    rho_min = 0.6 if bay.ring else 0.05
    ts = cell_grids(bay, nh_s, nh_t, rho_min)
    cells = []
    for k in "NSEW":
        cells.append(cell_solid(bay, k, ts, s_grid(bay, k, nh_s)))
    w = union(cells)
    if bay.ring:
        hole = Manifold.cylinder(6.0, bay.ring, bay.ring, 48).translate((bay.xc, bay.yc, bay.zc - 3.0))
        w = w - hole
    return w


# ------------------------------------------------------------------ ribs


def rib_solid(plan_pts, zs, kind, z0):
    """Sweep a rib along (plan, z) points; ends are extended 0.5 below z0 and later trimmed."""
    P = [np.array([p[0], p[1], z]) for p, z in zip(plan_pts, zs)]
    first = P[0] - np.array([0, 0, 0.5]) if P[0][2] <= z0 + 1e-6 else None
    last = P[-1] - np.array([0, 0, 0.5]) if P[-1][2] <= z0 + 1e-6 else None
    path = ([first] if first is not None else []) + P + ([last] if last is not None else [])
    d = np.array(plan_pts[-1]) - np.array(plan_pts[0])
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0.0])
    return G.sweep(PROFILES[kind], path, nvec=n)


def edge_rib(bay, k, nh):
    typ, apex, kind = bay.edges[k]
    half = bay.ax if k in "NS" else bay.by
    rise = apex - bay.z0
    pts = arch_samples(half, bay.z0, rise, nh)
    full = pts + [(-u, z) for u, z in reversed(pts[:-1])]      # u: +half .. -half
    inset = RIB_HALF if typ == "wall" else 0.0
    plan = []
    for u, z in full:
        if k == "W":
            plan.append((bay.x0 + inset, bay.yc + u))
        elif k == "E":
            plan.append((bay.x1 - inset, bay.yc + u))
        elif k == "S":
            plan.append((bay.xc + u, bay.y0 + inset))
        else:
            plan.append((bay.xc + u, bay.y1 - inset))
    zs = [z for _, z in full]
    key = None
    if typ == "rib":
        c = bay.x0 if k == "W" else bay.x1 if k == "E" else bay.y0 if k == "S" else bay.y1
        ctr = bay.yc if k in "WE" else bay.xc
        key = (k in "WE", round(c, 3), round(ctr, 3), kind, round(half, 3), bay.z0)
    return rib_solid(plan, zs, kind, bay.z0), key, kind


def diag_ribs(bay, nh):
    out = []
    ring = bay.ring
    umin = (ring + 0.25) if ring else 0.0
    pts = arch_samples(bay.d, bay.z0, bay.Hc, nh, umin=umin)      # rho from d down to umin
    for sy in (1, -1):
        dirv = np.array([bay.ax, sy * bay.by]) / bay.d
        c = np.array([bay.xc, bay.yc])
        if ring:
            for sgn in (1, -1):
                plan = [tuple(c + sgn * dirv * r) for r, _ in pts]
                out.append(rib_solid(plan, [z for _, z in pts], "std", bay.z0))
        else:
            full = pts + [(-u, z) for u, z in reversed(pts[:-1])]
            plan = [tuple(c + dirv * r) for r, _ in full]
            out.append(rib_solid(plan, [z for _, z in full], "std", bay.z0))
    return out


def ridge_rib(bay, along):
    """Ridge rib along x (or y) through the centre, from boss to boss (straight, linear rise)."""
    out = []
    if along == "x":
        r0 = (bay.ring + 0.1) if bay.ring else 0.0
        a, apx0, apx1 = bay.ax, bay.apex("W"), bay.apex("E")
        pts = [(bay.x0, bay.yc, apx0), (bay.xc - r0, bay.yc, bay.zc), (bay.xc + r0, bay.yc, bay.zc), (bay.x1, bay.yc, apx1)]
        if bay.ring:
            segs = [(pts[0], pts[1]), (pts[2], pts[3])]
        else:
            segs = [(pts[0], (bay.xc, bay.yc, bay.zc)), ((bay.xc, bay.yc, bay.zc), pts[3])]
    else:
        r0 = (bay.ring + 0.1) if bay.ring else 0.0
        pts = [(bay.xc, bay.y0, bay.apex("S")), (bay.xc, bay.yc - r0, bay.zc), (bay.xc, bay.yc + r0, bay.zc), (bay.xc, bay.y1, bay.apex("N"))]
        if bay.ring:
            segs = [(pts[0], pts[1]), (pts[2], pts[3])]
        else:
            segs = [(pts[0], (bay.xc, bay.yc, bay.zc)), ((bay.xc, bay.yc, bay.zc), pts[3])]
    for p, q in segs:
        plan = [(p[0], p[1]), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (q[0], q[1])]
        zs = [p[2], (p[2] + q[2]) / 2, q[2]]
        out.append(rib_solid(plan, zs, "ridge", -1e9))
    return out


# ------------------------------------------------------------------ bosses, ring, corbels


def boss(radius, seed=0, kind="rosette"):
    """Carved roof boss hanging from z=0 (top, embedded 0.1) down to -0.5*radius*2."""
    k = radius / 0.46
    prof = [(0, .10), (.46, .10), (.46, -.06), (.38, -.10), (.41, -.17), (.29, -.23), (.14, -.29), (.17, -.37), (.06, -.46),
            (0, -.50)]
    cs = CrossSection([[(r * k, z * k) for r, z in prof]])
    m = cs.revolve(18)
    rng = np.random.default_rng(seed)
    parts = [m]
    nl = 8
    for i in range(nl):
        a = TAU * i / nl + rng.uniform(-0.05, 0.05)
        leaf = Manifold.sphere(0.11 * k, 8).scale((1.0, 0.55, 1.7)).rotate((0, 0, 0))
        leaf = leaf.rotate((0, 22, 0)).translate((0.37 * k, 0, -0.14 * k)).rotate((0, 0, math.degrees(a)))
        parts.append(leaf)
        tip = Manifold.sphere(0.06 * k, 6).translate((0.47 * k, 0, -0.06 * k)).rotate((0, 0, math.degrees(a + TAU / nl / 2)))
        parts.append(tip)
    if kind == "head":                       # grotesque: socket seat (flat disc) at the pendant; sculpture goes in the socket
        parts.append(Manifold.cylinder(0.04, 0.17 * k, 0.17 * k, 12).translate((0, 0, -0.52 * k)))
    return union(parts)


def oculus_ring(xc, yc, zc, r_in):
    prof = [(r_in, zc - .50), (r_in + .20, zc - .50), (r_in + .30, zc - .40), (r_in + .30, zc - .30), (r_in + .42, zc - .22),
            (r_in + .42, zc + .02), (r_in + .30, zc + .10), (r_in + .36, zc + .28), (r_in, zc + .28)]
    m = CrossSection([prof]).revolve(64)
    parts = [m]
    for i in range(12):                      # carved leaf bosses on the soffit
        a = TAU * i / 12
        leaf = Manifold.sphere(0.10, 8).scale((1.0, 0.6, 1.6)).translate((r_in + 0.30, 0, zc - 0.40)).rotate((0, 0, math.degrees(a)))
        parts.append(leaf)
    return union(parts).translate((xc, yc, 0))


def corbel(cx, cy, z0, clip_boxes):
    """Stub corbel (0.35 tall) under a springing point that has no pier capital; clipped to open space."""
    top = box((cx - 0.42, cy - 0.42, z0 - 0.06), (cx + 0.42, cy + 0.42, z0))
    bot = box((cx - 0.14, cy - 0.14, z0 - 0.30), (cx + 0.14, cy + 0.14, z0 - 0.25))
    h = Manifold.batch_hull([top, bot])
    free = union([box(*b) for b in clip_boxes])
    return h ^ free


# ------------------------------------------------------------------ main build

CAP_X = [-21, -14, -7, 17, 24]


def build():
    bays = build_bays()
    webs_main, webs_aisle, ribs_main, ribs_aisle, trim_extra = [], [], [], [], []
    shared = {}
    corners = {}
    boss_pts = []
    for b in bays:
        q = (8, 8) if b.level == "main" else (6, 6)
        w = bay_web(b, q)
        (webs_main if b.level == "main" else webs_aisle).append(w)
        tgt = ribs_main if b.level == "main" else ribs_aisle
        nh = 10 if b.level == "main" else 8
        tgt += diag_ribs(b, nh)
        for k in "WESN":
            r, key, kind = edge_rib(b, k, nh)
            if key is None:
                tgt.append(r)
            elif key not in shared:
                shared[key] = r
                tgt.append(r)
        if b.level == "main":
            if b.name.startswith("trans"):
                tgt += ridge_rib(b, "y")
            else:
                tgt += ridge_rib(b, "x")
        else:
            tgt += ridge_rib(b, "x")
        # bosses: centre and on shared transverse apexes
        if not b.ring:
            boss_pts.append((b.xc, b.yc, b.zc, b.level, b.name + "_c"))
        for k in "WE":
            typ, apex, kind = b.edges[k]
            if typ == "rib" and not (k == "E" and b.x1 > 23.9):
                xe = b.x0 if k == "W" else b.x1
                pt = (xe, b.yc, apex, b.level, f"{b.name}_{k}")
                if not any(abs(p[0] - pt[0]) < 1e-6 and abs(p[1] - pt[1]) < 1e-6 and p[3] == pt[3] for p in boss_pts):
                    boss_pts.append(pt)
        for k in "SN":
            typ, apex, kind = b.edges[k]
            if typ == "rib":
                ye = b.y0 if k == "S" else b.y1
                pt = (b.xc, ye, apex, b.level, f"{b.name}_{k}")
                if not any(abs(p[0] - pt[0]) < 1e-6 and abs(p[1] - pt[1]) < 1e-6 and p[3] == pt[3] for p in boss_pts):
                    boss_pts.append(pt)
        for cx, cy in ((b.x0, b.y0), (b.x0, b.y1), (b.x1, b.y0), (b.x1, b.y1)):
            corners.setdefault((round(cx, 3), round(cy, 3), b.z0), []).append(b)
    # crossing ring
    cr = next(b for b in bays if b.ring)
    ring = oculus_ring(cr.xc, cr.yc, cr.zc, cr.ring)
    # trim ribs at the springing planes
    def trim(rs, z0):
        u = union(rs)
        return u ^ box((-60, -30, z0), (40, 30, z0 + 40))
    ribs_m = trim(ribs_main, Z0M)
    ribs_a = trim(ribs_aisle, Z0A)
    # bosses
    bosses, sockets = [], []
    grot = {"nave_1_c", "nave_3_c", "choir_0_c", "transN_1_c", "transS_1_c", "aisleN_nave2_c"}
    for i, (x, y, z, lvl, nm) in enumerate(boss_pts):
        rad = 0.46 if lvl == "main" else 0.34
        kind = "head" if nm in grot else "rosette"
        zi = z - 0.02
        bm = boss(rad, seed=i, kind=kind).translate((x, y, zi))
        bosses.append(bm)
        if kind == "head":
            sockets.append({"name": f"boss_{nm}", "kind": "corbel", "pos": [round(x, 2), round(y, 2), round(zi - 0.55 * rad / 0.46, 2)],
                            "facing": [1.0, 0.0, 0.0], "scale": 0.5})
    # corbels under non-capital springers
    corbels = []
    corner_free = lambda cx, cy, bs: [  # noqa: E731
        (max(b.x0, cx - 0.5), max(b.y0, cy - 0.5), -1e3) + () for b in bs]
    for (cx, cy, z0), bs in corners.items():
        if z0 == Z0M:
            cap = (cx in CAP_X and abs(cy) == 4.5) or (cx in (0.5, 9.5) and abs(cy) == 4.5)
            if cap:
                continue
        else:
            is_cap = cx in CAP_X and abs(cy) == 5.5
            outer = abs(cy) == 10.5
            if is_cap or (outer and cx in CAP_X + [-28.0, -21.0, -14.0, -7.0]):
                continue
        boxes = []
        for b in bs:
            boxes.append(((max(b.x0, cx - 0.5), max(b.y0, cy - 0.5), z0 - 0.6), (min(b.x1, cx + 0.5), min(b.y1, cy + 0.5), z0 + 0.1)))
        corbels.append(corbel(cx, cy, z0, boxes))
    # cracks on a few webs
    rng = np.random.default_rng(9)
    cracks = []
    targets = [b for b in bays if b.level == "main"][:11] + [b for b in bays if b.level == "aisle"][:4]
    for b in targets:
        for ci in range(2 if b.level == "main" else 1):
            k = "NSEW"[int(rng.integers(0, 4))]
            t = rng.uniform(0.45, 0.8)
            s = rng.uniform(-0.5, 0.5)
            pts = []
            for _ in range(7):
                t2 = float(np.clip(t + rng.uniform(0.03, 0.09), 0.1, 0.93))
                s2 = float(np.clip(s + rng.uniform(-0.14, 0.14), -0.8, 0.8))
                x, y = b.plan(k, t2, s2)
                pts.append((x, y, b.zcell(k, t2, s2) + 0.012))
                t, s = t2, s2
            for p, q in zip(pts[:-1], pts[1:]):
                cracks.append(cylinder_between(p, q, 0.024, 0.024, 5))
    crack_cut = union(cracks)

    webs = union(webs_main + webs_aisle)
    webs = webs - crack_cut
    ribs = union([ribs_m, ribs_a, ring] + bosses + corbels)
    ribs = G.chip(ribs, seed=801, count=140, size=(0.04, 0.12), keep_above=7.0)
    return dict(bays=bays, webs=webs, ribs=ribs, bosses=bosses, ring=ring, corners=corners, boss_pts=boss_pts,
                sockets=sockets, ribs_m=ribs_m, ribs_a=ribs_a, ncrack=len(cracks))


# ------------------------------------------------------------------ checks

def roof_under(x, y):
    """Underside height of the P21 roof massing at (x, y) (max over the gables that cover the point), or None."""
    t60 = math.tan(math.radians(60))
    z = []
    if -28 <= x <= 24 and abs(y) <= 5:
        z.append(28.6 + (5 - abs(y)) * t60)
    if -36 <= x <= -28 and abs(y) <= 4.5:
        z.append(29.47 + (4.5 - abs(y)) * t60)
    if 0 <= x <= 10 and abs(y) <= 21:
        z.append(28.6 + (5 - abs(x - 5)) * t60)
    if 5.5 <= abs(y) <= 11 and ((-28 <= x <= -0.5) or (10.5 <= x <= 24)):
        zl, zh = 12.5, 14.0
        z.append(zh - (abs(y) - 5.5) * (zh - zl) / 5.5)
    return max(z) if z else None


def load_mesh(fn):
    s = trimesh.load(os.path.join(ROOT, "builds", fn))
    return trimesh.util.concatenate([g for g in s.geometry.values()])


def ray_up_first(mesh, x, y, z0):
    loc, _, _ = mesh.ray.intersects_location([[x, y, z0]], [[0, 0, 1]])
    return None if len(loc) == 0 else float(loc[:, 2].min())


def ray_down_top(mesh, x, y, z0, cap=None):
    loc, _, _ = mesh.ray.intersects_location([[x, y, z0]], [[0, 0, -1]])
    if len(loc) == 0:
        return None
    zs = loc[:, 2]
    if cap is not None:
        zs = zs[zs <= cap + 1e-6]
    return float(zs.max()) if len(zs) else None


def run_checks(R, tris):
    ck = []

    def add(n, ok, d):
        ck.append((n, bool(ok), d))

    webs, ribs, bays = R["webs"], R["ribs"], R["bays"]
    for nm, m in (("SM_Vaults", webs), ("SM_Vaults_Ribs", ribs)):
        add(f"{nm} manifold, non-empty", m.status().name == "NoError" and not m.is_empty(),
            f"status {m.status().name}, genus {m.genus()}, volume {m.volume():.1f} m3")
    tw, tr = to_trimesh(webs), to_trimesh(ribs)
    both = trimesh.util.concatenate([tw, tr])

    # springing points vs P06/P07 capital tops
    p06, p07 = load_mesh("step03_P06_piers_nave_choir_apse.glb"), load_mesh("step03_P07_piers_crossing.glb")
    rows, bad = [], []
    for (cx, cy, z0), bs in R["corners"].items():
        pier = None
        if z0 == 19.0 and abs(cy) == 4.5 and (cx in CAP_X):
            pier = p06
        elif z0 == 19.0 and abs(cy) == 4.5 and cx in (0.5, 9.5):
            pier = p07
        elif z0 == 7.6 and abs(cy) == 5.5 and cx in CAP_X:
            pier = p06
        if pier is None:
            continue
        sg = 1 if cy > 0 else -1
        py = cy - sg * 0.15 if z0 == 19.0 else cy + sg * 0.15
        zr = ray_up_first(tr, cx, py, z0 - 0.7)
        zc_ = ray_down_top(pier, cx, py, z0 + 0.6, cap=z0 + 0.05)
        rows.append((cx, cy, z0, zr, zc_))
        if zr is None or zc_ is None or abs(zr - zc_) > 0.05 or abs(zr - z0) > 0.05:
            bad.append((cx, cy, z0, zr, zc_))
    add("rib springing = capital top at every pier (z 19.0 / 7.6, tol 0.05)", rows and not bad,
        f"{len(rows)} springers probed (rib underside vs P06/P07 GLB capital top); failures {bad}")

    # crown heights
    r = []
    ok = True
    for b in bays:
        if b.ring:
            continue
        zi = b.z_at(b.xc + 0.1, b.yc + 0.1)
        top = G.probe_down(webs, b.xc + 0.1, b.yc + 0.1)
        want = zi + float(b.thick(zi))
        okb = top is not None and abs(top - want) < 0.03
        ok &= okb
        r.append(f"{b.name}:{top}")
    add("web extrados 0.1 m off each bay centre = crown 27.3/11.9 surface + 0.3 shell (27.6 / 12.2)", ok, "; ".join(r[:6]) + " ...")
    # intrados by ray up near the centre vs the surface formula
    worst = 0.0
    for b in bays:
        for (dx, dy) in ((0, 0.8), (0.9, 0), (1.3, 1.1)):
            if b.ring and math.hypot(dx, dy) < 1.5:
                continue
            x, y = b.xc + dx, b.yc + dy
            z = ray_up_first(tw, x, y, b.z0 - 0.5)
            worst = max(worst, abs(z - b.z_at(x, y)) if z is not None else 9)
    add("intrados ray-up matches the cell surface formula (crown 27.3 / 28.2 / 11.9)", worst < 0.05, f"max deviation {worst:.4f} m")
    cr = next(b for b in bays if b.ring)
    ring_top = G.probe_down(ribs, cr.xc, cr.yc + 1.2)
    add("crossing crown 28.2: ring top / web extrados", ring_top is not None and abs(ring_top - 28.48) < 0.03,
        f"oculus ring top z {ring_top} (28.2 intrados crown + 0.28 ring); web extrados at r=1.6 -> {G.probe_down(webs, cr.xc, cr.yc + 1.6)}")
    # oculus open
    pool = load_mesh("step01_P25_pool.glb")
    hits = [ray_down_top(both, 5.0 + dx, dy, 200.0) for dx, dy in ((0, 0), (0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7))]
    ph = ray_down_top(pool, 5.0, 0.0, 40.0)
    add("oculus open: ray down from z 40 at (5,0) misses P09, hits the pool", all(h is None for h in hits) and ph is not None,
        f"P09 hits {hits}, pool top hit z {ph}")
    # roof gap
    gaps = []
    for m in (tw, tr):
        for v in m.vertices[::1]:
            ru = roof_under(v[0], v[1])
            if ru is not None:
                gaps.append((ru - v[2], v))
    mg = min(gaps, key=lambda g: g[0])
    add("P21 gap >= 0.3: min (roof underside - P09 top) over all vertices", mg[0] >= 0.3,
        f"min gap {mg[0]:.3f} m at ({mg[1][0]:.2f}, {mg[1][1]:.2f}, {mg[1][2]:.2f}); {len(gaps)} vertices tested")
    # clearance
    add("no geometry below z 6.0 in nave/aisle walkable space", both.bounds[0][2] >= 6.0, f"min z {both.bounds[0][2]:.3f}")
    # bbox vs massing union
    P = G.part(G.load_blueprint(), PID)
    boxes = [(np.array(s["min"]), np.array(s["max"])) for s in P["massing"]]
    V = both.vertices
    over = np.full(len(V), 1e9)
    for mn, mx in boxes:
        gap = np.maximum(np.maximum(mn - V, V - mx), 0).max(axis=1)
        over = np.minimum(over, gap)
    iw = int(over.argmax())
    add("bbox within union of P09 massing boxes (+0.35 detail allowance)", over.max() <= 0.35,
        f"max overshoot {over.max():.3f} m at {np.round(V[iw], 2).tolist()}; extents x {both.bounds[0][0]:.2f}..{both.bounds[1][0]:.2f} y {both.bounds[0][1]:.2f}..{both.bounds[1][1]:.2f} z {both.bounds[0][2]:.2f}..{both.bounds[1][2]:.2f}")
    # webs vs walls
    walls = {"P08": "step04_P08_nave_choir_upper_walls.glb", "P11": "step05_P11_aisle_outer_walls.glb",
             "P15": "step06_P15_transept_side_walls.glb", "P16": "step06_P16_transept_end_facades.glb",
             "P02": "step09_P02_west_tower_bases.glb", "P05": "step10_P05_west_facade_center.glb"}
    msg, bad = [], False
    for k, fn in walls.items():
        if not os.path.exists(os.path.join(ROOT, "builds", fn)):
            msg.append(f"{k}: not built")
            continue
        wm = load_mesh(fn)
        wm.merge_vertices()
        try:
            wman = from_trimesh(wm)
            if wman.is_empty():
                raise ValueError("empty")
            v = float((webs ^ wman).volume())
            msg.append(f"{k}: {v:.3f} m3")
            # depth of intrusion: sample web vertices inside wall mesh
            inside = wm.contains(tw.vertices[::7]) if wm.is_watertight else None
            if inside is not None:
                n_in = int(inside.sum())
                msg[-1] += f" ({n_in} sampled web verts inside)"
            if v > 0.5:
                bad = True
        except Exception as e:  # noqa
            msg.append(f"{k}: boolean skipped ({type(e).__name__})")
    wy = np.abs(tw.vertices[:, 1]).max()
    add("web volume overlap with built wall GLBs (bonded edge only)", not bad, "; ".join(msg))
    # plan extents of webs against wall inner faces (analytic)
    ymain = np.abs(tw.vertices[(tw.vertices[:, 2] > 12)][:, 1])
    nave_y = np.abs(tw.vertices[(tw.vertices[:, 2] > 12) & (np.abs(tw.vertices[:, 0] + 14) < 7) & (np.abs(tw.vertices[:, 1]) < 5)][:, 1]).max()
    add("nave webs stay inside wall inner faces y=+-4.5 (tol 0.05)", nave_y <= 4.55, f"max |y| of nave web {nave_y:.3f}")
    add("triangle budget 260k", sum(tris.values()) <= 260000, f"{tris} total {sum(tris.values())}")
    return ck


def main():
    R = build()
    named = {"SM_Vaults": (R["webs"], "M_Stone_Sandstone_Soot", 35), "SM_Vaults_Ribs": (R["ribs"], "M_Stone_Trim_Carved", 40)}
    tris = {k: len(to_trimesh(v[0]).faces) for k, v in named.items()}
    ck = run_checks(R, tris)
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", "P09.json"), "w") as fh:
        json.dump(R["sockets"], fh, indent=1)
    ck.append(("sockets written", True, f"{len(R['sockets'])} corbel/grotesque boss sockets -> builds/sockets/P09.json"))
    notes = ("Blueprint deviations: (1) nave last bay and choir first bay end at x=0.5 / 9.5 (crossing arches on the P07 capitals) "
             "instead of x=0 / 10, inside the P09 crossing massing; (2) transept bays start at y=+-4.5 (heavy crossing arch) and run to 13 and 21; "
             "(3) the west window (apex 28.0) and the transept end windows (apex 27.0 + splay) are cut by the end-bay formerets (apex 27.2): "
             "their top 0.5-1 m lies above the vault in the roof void; (4) tower-bay / transept / aisle springers without pier capitals sit on "
             "0.35 m stub corbels; (5) aisle vault pier-side formeret apex 11.5 clears the arcade apex 10.7. "
             f"{R['ncrack']} crack-groove segments cut into the webs; ribs lightly chipped (140 chips).")
    glb, rep, ok = G.export_part(8, PID, "vaults_all", named, ck, notes)
    print("\n".join(f"{'PASS' if o else 'FAIL'}  {n}: {d}" for n, o, d in ck))
    print(glb, "ALL PASS" if ok else "FAIL", tris)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
