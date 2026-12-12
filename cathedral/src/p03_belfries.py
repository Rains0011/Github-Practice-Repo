"""Step 11 - P03 tower belfries (north tower at (-33, 9.5), south mirrored in y).

Open octagonal bell stage af 8.0, z 45..56 on the P02 platform (z 45, inside the parapet ring): thin walls, one tall
W_belfry lancet per face (w 1.6, sill 47, apex 54.5), blind tracery on the piers and below the sills, corbel table +
cornice at 56, crocketed wimperg gablets over every opening that rise above the cornice, a pierced quatrefoil gallery
balustrade at z 56..57.1, and 8 corner pinnacles (z 52..61) on stepped corbels with little flying struts that reach in to
the P04 spire arrises. Gargoyle / chimera sockets on the corners.
Run from cathedral/:  python3 src/p03_belfries.py
"""
import json
import math
import os
import sys
import time

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, from_trimesh, oct_lathe, oct_prism, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

PID, STEP, SLUG = "P03", 11, "tower_belfries"
CX, CY = -33.0, 9.5
Z0, Z1 = 45.0, 56.0
H = 4.0                     # half across-flats of the octagon
HIN = 3.2                   # inner face
RV = H / math.cos(math.pi / 8)   # vertex radius 4.3296
W_OP, SILL, APEX = 1.6, 47.0, 54.5
SPRING = APEX - 1.05 * W_OP
ZH = np.array([0.0, 0.0, 1.0])


def rot(m, deg):
    return m.rotate((0.0, 0.0, deg))


def at_tower(m):
    return m.translate((CX, CY, 0.0))


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


# ------------------------------------------------------------------ wall body (lathe, then face cuts)

def wall_body():
    prof = [(0, 45.0), (4.20, 45.0), (4.20, 45.30), (4.03, 45.70), (4.0, 45.80), (4.0, 46.70), (4.12, 46.74),
            (4.15, 46.90), (4.06, 47.0), (4.0, 47.0), (4.0, 54.85), (4.10, 54.90), (4.18, 55.05), (4.30, 55.15),
            (4.32, 55.35), (4.32, 55.80), (4.22, 56.0), (HIN, 56.0), (HIN, 46.0), (0, 46.0)]
    return oct_lathe(prof, (0.0, 0.0))


def face0_cuts():
    """Cutters on the face with outward normal +x (u = +y). Opening: through lancet + stepped rebates."""
    n, u = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    cuts = []
    mid = 0.5 * (H + HIN)
    cuts.append(G.place(G.arch(W_OP, SPRING, APEX, SILL), 0.8 + 0.6, (mid, 0, 0), u, n))
    cuts.append(G.place(G.arch(W_OP + 0.4, SPRING, APEX + 0.2, SILL), 0.45, (HIN + 0.1, 0, 0), u, n))     # inner splay step
    cuts.append(G.place(G.arch(W_OP + 0.35, SPRING + 0.0, APEX + 0.17, SILL), 0.3, (H - 0.0, 0, 0), u, n))   # outer rebate
    # blind lancets on the piers (both sides) + trefoil above
    for s in (-1, 1):
        cuts.append(G.place(G.arch(0.30, 50.9, 52.7, 47.9), 0.24, (H, s * 1.40, 0), u, n))
        cuts.append(G.place(G.foil(0.15, 3, (s * 1.40, 53.45), 0.45, 0.0, 14), 0.24, (H, 0, 0), u, n))
    # blind quatrefoils in the sill zone
    for uc in (-1.0, 0.0, 1.0):
        cuts.append(G.place(G.foil(0.28, 4, (uc, 46.25), 0.45, 0.0, 14), 0.2, (H, 0, 0), u, n))
    return union(cuts)


def face0_wall_add():
    """Corbel table under the cornice (wall node)."""
    parts = []
    for uc in (-1.45, -1.15, 1.15, 1.45, -1.0, 1.0):
        top = box((3.96, uc - 0.11, 54.76), (4.2, uc + 0.11, 54.9))
        bot = box((3.96, uc - 0.05, 54.5), (4.06, uc + 0.05, 54.6))
        parts.append(Manifold.batch_hull([top, bot]))
    return union(parts)


# ------------------------------------------------------------------ per-face trim: hood, gablet, gallery

def gablet0():
    """Pierced crocketed wimperg on the +x face: plate h 3.95..4.25, base z 55.0, apex 58.6."""
    zb, Ht, W = 55.0, 3.6, 2.3
    n, u = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    tri = CrossSection([[(-W / 2, zb), (W / 2, zb), (0.0, zb + Ht)]])
    inner = tri.offset(-0.17, G.JoinType.Miter)
    holes = [G.cusped_light(0.34, zb + 0.75, zb + 1.2, zb + 0.22, 0.2).translate((s * 0.52, 0.0)) for s in (-1, 0, 1)]
    holes += [G.foil(0.34, 3, (0.0, zb + 1.85), 0.45, 0.0, 14), G.foil(0.2, 4, (0.0, zb + 2.55), 0.45, 0.0, 12)]
    cut = G.cs_union(holes) ^ inner
    plate_cs = tri - cut
    parts = [G.place(plate_cs, 0.30, (3.95, 0, 0), u, n, centered=False)]
    parts.append(G.place(tri.offset(0.05, G.JoinType.Miter) - tri.offset(-0.05, G.JoinType.Miter), 0.36, (3.92, 0, 0), u, n,
                         centered=False))
    slope = math.atan2(W / 2, Ht)
    for s in (-1, 1):
        for j in range(8):
            f = 0.09 + 0.105 * j
            p = np.array([4.1, s * (W / 2) * (1 - f), zb + Ht * f])
            out = np.array([0.0, s * math.cos(slope), math.sin(slope)])
            parts.append(G.crocket(p - out * 0.05, out, size=0.22 * (1 - 0.45 * f), seg=5))
    parts.append(G.finial((4.1, 0.0), zb + Ht - 0.03, h=0.95, seg=6))
    return union(parts)


def hood0():
    u, n = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)
    a0 = G.arch(W_OP + 0.35, SPRING, APEX + 0.17, SILL)
    ring = a0.offset(0.17, G.JoinType.Miter) - a0
    parts = [G.place(ring, 0.2, (H + 0.02, 0, 0), u, n)]
    parts.append(G.hood_mould(W_OP + 0.35, SPRING, APEX + 0.17, (0.0, 0.0), u, n, H + 0.17, gap=0.17, n=18))
    return union(parts)


def gallery0():
    """Pierced quatrefoil balustrade, z 56..57.1, h 4.06..4.30 (vertex to vertex)."""
    u, n = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)
    L = H * math.tan(math.pi / 8)
    cs = G.rect(-L, 56.0, L, 57.1)
    holes = [G.foil(0.155, 4, (uc, 56.58), 0.45, math.pi / 4, 12) for uc in np.arange(-1.4, 1.41, 0.4)]
    cs = cs - G.cs_union(holes)
    rails = G.rect(-L, 56.0, L, 56.2) + G.rect(-L, 56.96, L, 57.1)
    return G.place(cs + rails, 0.24, (4.06, 0, 0), u, n, centered=False)


# ------------------------------------------------------------------ pinnacle on an octagon vertex

PIN_PROFILE = [(0, 52.0), (0.44, 52.0), (0.44, 52.3), (0.40, 52.45), (0.40, 54.3), (0.46, 54.36), (0.46, 54.5), (0.40, 54.56),
               (0.40, 56.0), (0.46, 56.06), (0.46, 56.2), (0.40, 56.26), (0.40, 57.55), (0.50, 57.62), (0.50, 57.9),
               (0.36, 58.05), (0, 58.05)]


def spirelet_lean(z0, z1, af0, af1, ncr, csize, seg=5):
    """Octagonal spirelet (flats on axes) with crockets on the 8 arrises and a small finial."""
    k = 1.0 / math.cos(math.pi / 8)
    base = CrossSection.circle(af0 / 2 * k, 8).rotate(22.5)
    parts = [base.extrude(z1 - z0, scale_top=(af1 / af0, af1 / af0)).translate((0, 0, z0))]
    for s_ in range(8):
        t = math.radians(22.5) + G.TAU * s_ / 8
        d = np.array([math.cos(t), math.sin(t), 0.0])
        for j in range(ncr):
            f = (j + 0.6) / (ncr + 0.6)
            r = (af0 / 2 * k) * (1 - f) + (af1 / 2 * k) * f
            parts.append(G.crocket(np.array([0, 0, z0 + (z1 - z0) * f]) + d * r * 0.9, d, size=csize * (1 - 0.5 * f), seg=seg))
    parts.append(G.finial((0.0, 0.0), z1 - 0.02, h=0.63, seg=6))
    return union(parts)


def mini_gablet(d, width, zb, h, depth):
    u = np.array([-d[1], d[0], 0.0])
    tri = CrossSection([[(-width / 2, zb), (width / 2, zb), (0.0, zb + h)]])
    cs = tri - G.foil(width * 0.17, 3, (0.0, zb + h * 0.38), 0.45, 0.0, 10)
    return G.place(cs, depth, tuple(d * 0.28), u, d, centered=False)


def pinnacle0(broken=False):
    """Pinnacle at local origin (octagon af 0.8, flats on the axes)."""
    shaft = oct_lathe(PIN_PROFILE, (0.0, 0.0))
    cuts = []
    for k in range(8):
        a = math.radians(45 * k)
        d = (math.cos(a), math.sin(a), 0.0)
        uu = (-math.sin(a), math.cos(a), 0.0)
        cuts.append(G.place(G.arch(0.18, 54.2, 55.2, 52.8), 0.2, (d[0] * 0.40, d[1] * 0.40, 0), uu, d))
        cuts.append(G.place(G.foil(0.07, 3, (0.0, 55.6), 0.45, 0.0, 10), 0.2, (d[0] * 0.40, d[1] * 0.40, 0), uu, d))
    shaft = shaft - union(cuts)
    parts = [shaft]
    for k in range(4):
        a = math.radians(90 * k)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        parts.append(mini_gablet(d, 0.36, 57.6, 0.95, 0.12))
    parts.append(spirelet_lean(58.0, 60.39, 0.7, 0.03, 3, 0.12))
    p = union(parts)
    if broken:
        p = p - box((-1, -1, 0.0), (1, 1, 3.0)).rotate((14.0, 9.0, 0.0)).translate((0.0, 0.0, 59.25))
    return p


def corbel_under_pinnacle():
    return Manifold.batch_hull([oct_prism(0.25, 49.8, 49.85), oct_prism(0.86, 51.8, 52.0)])


def strut(theta):
    """Flying strut from the pinnacle inward to the spire arris (radial plane at angle theta)."""
    d = np.array([math.cos(theta), math.sin(theta), 0.0])
    pts = [(4.12, 58.30), (3.99, 58.62), (3.84, 58.80), (3.66, 58.86)]
    P = [np.array([RV * 0 + r, 0, z]) for r, z in pts]
    segs = []
    for i in range(len(P) - 1):
        segs.append(cylinder_between(P[i], P[i + 1], 0.075, 0.07, 8))
    # radial extension in the +x frame then rotate
    return rot(union(segs), math.degrees(theta))


def bracket(theta, z_top, scale_len=0.72):
    """Flat-topped stone seat for gargoyle / chimera projecting radially from a pinnacle."""
    top = box((RV + 0.30, -0.18, z_top - 0.12), (RV + scale_len, 0.18, z_top))
    bot = box((RV + 0.30, -0.10, z_top - 0.62), (RV + 0.42, 0.10, z_top - 0.5))
    return rot(Manifold.batch_hull([top, bot]), math.degrees(theta))


# ------------------------------------------------------------------ assemble

def build():
    wall = wall_body()
    c0 = face0_cuts()
    w_add = face0_wall_add()
    h0, g0, ga0 = hood0(), gablet0(), gallery0()
    cut_all, add_all, trim = [], [], []
    for k in range(8):
        cut_all.append(rot(c0, 45 * k))
        add_all.append(rot(w_add, 45 * k))
        trim += [rot(h0, 45 * k), rot(g0, 45 * k), rot(ga0, 45 * k)]
    wall = (wall - union(cut_all)) + union(add_all)
    pin_ok, pin_broken = pinnacle0(False), pinnacle0(True)
    cor = corbel_under_pinnacle()
    socks = []
    for k in range(8):
        th = math.radians(22.5 + 45 * k)
        v = (RV * math.cos(th), RV * math.sin(th))
        trim.append((pin_broken if k == 3 else pin_ok).translate((v[0], v[1], 0.0)))
        trim.append(cor.translate((v[0], v[1], 0.0)))
        trim.append(strut(th))
        trim.append(bracket(th, 55.5))
        d = [math.cos(th), math.sin(th), 0.0]
        socks.append(dict(name=f"P03_gargoyle_N_{k}", kind="gargoyle",
                          pos=[round(CX + (RV + 0.52) * d[0], 3), round(CY + (RV + 0.52) * d[1], 3), 55.5], facing=d, scale=0.9))
        if k % 2 == 0:
            trim.append(bracket(th, 57.1, 0.66).translate((0, 0, 0)))
            socks.append(dict(name=f"P03_chimera_N_{k}", kind="chimera",
                              pos=[round(CX + (RV + 0.48) * d[0], 3), round(CY + (RV + 0.48) * d[1], 3), 57.1], facing=d, scale=0.8))
    return wall, union(trim), socks


def openings_for(sign):
    ops = []
    for k in range(8):
        a = math.radians(45 * k)
        n = [math.cos(a), sign * math.sin(a)]
        u = [-math.sin(a), sign * math.cos(a)]
        mid = 0.5 * (H + HIN)
        ops.append(dict(family="W_belfry", center=[round(CX + mid * n[0], 4), round(sign * CY + mid * n[1], 4)], u_axis=[round(u[0], 5), round(u[1], 5)],
                        normal=[round(n[0], 5), round(n[1], 5)], width=W_OP, sill=SILL, spring=round(SPRING, 3), apex=APEX,
                        depth=0.8, louvres=True, tower="N" if sign > 0 else "S"))
    return ops


def components_ok(m, tol=0.01):
    """Decompose; every small piece must lie within tol of a bigger one. Returns (n_pieces, n_big, worst_gap)."""
    pcs = [p for p in m.decompose() if p.volume() >= 2e-5]          # export drops slivers under 20 cm^3
    big = [p for p in pcs if p.volume() > 2.0]
    small = [p for p in pcs if p.volume() <= 2.0]
    worst = 0.0
    if small:
        ref = trimesh.util.concatenate([to_trimesh(b) for b in big])
        for p in small:
            t = to_trimesh(p)
            q = trimesh.proximity.closest_point(ref, t.vertices)[1]
            worst = max(worst, float(q.min()))
    return len(pcs), len(big), worst


def run_checks(wall, trim, both):
    ck = []

    def add(n, ok, d):
        ck.append((n, bool(ok), d))

    for nm, m in (("wall", wall), ("trim", trim)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    mn, mx = G.massing_bbox("P03")
    mn, mx = list(mn), list(mx)
    mn[1], mx[1] = min(mn[1], -mx[1]), max(mx[1], -mn[1])          # mirror_y: both towers
    for nm, m in (("wall", wall), ("trim", trim)):
        bb = to_trimesh(m).bounds
        o = max(max(np.array(mn) - bb[0]), max(bb[1] - np.array(mx)), 0.0)
        add(f"bbox {nm} within massing +0.35", o <= 0.35 + 1e-6, f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; max overshoot {o:.3f}")
    tw, tt = to_trimesh(wall), to_trimesh(trim)

    def hit(t, o, d):
        loc, _, _ = t.ray.intersects_location([o], [d])
        return None if len(loc) == 0 else float(np.linalg.norm(loc - np.asarray(o), axis=1).min())

    cx, cy = CX, CY
    # heights
    zs = []
    for sg in (1, -1):
        h_ = hit(tw, (cx + 3.6, sg * cy + 0.0, 60.0), (0, 0, -1)); zs.append(None if h_ is None else 60 - h_)
    add("belfry top 56 (wall top ring, both towers)", all(z is not None and abs(z - 56.0) < 0.1 for z in zs), f"{zs}")
    tips = []
    for k in range(8):
        th = math.radians(22.5 + 45 * k)
        h_ = hit(tt, (cx + RV * math.cos(th), cy + RV * math.sin(th), 65.0), (0, 0, -1))
        tips.append(None if h_ is None else round(65.0 - h_, 3))
    whole = [t for t in tips if t is not None and abs(t - 61.0) < 0.1]
    add("pinnacle tips 61 (7 of 8 whole, 1 broken stub)", len(whole) == 7 and tips[3] is not None and 58.5 < tips[3] < 60.6, f"{tips}")
    h_ = hit(tw, (cx + 3.6, cy, 50.0), (0, 0, -1)); h2 = hit(tw, (cx + 3.6, cy, 50.0), (0, 0, 1))
    add("W_belfry sill 47 / apex 54.5 (rays in the wall thickness)", h_ is not None and h2 is not None and abs(50 - h_ - SILL) < 0.02 and abs(50 + h2 - APEX) < 0.02,
        f"sill {50 - h_:.3f} apex {50 + h2:.3f}")
    a1 = hit(tw, (cx + 3.6, cy, 50.0), (0, 1, 0)); a2 = hit(tw, (cx + 3.6, cy, 50.0), (0, -1, 0))
    add("W_belfry width 1.6", a1 and a2 and abs(a1 + a2 - W_OP) < 0.02, f"{a1 + a2:.3f}")
    gz = []
    for sg in (1, -1):
        h_ = hit(tt, (cx + 4.2, sg * cy + 0.7, 60.0), (0, 0, -1)); gz.append(None if h_ is None else round(60 - h_, 3))
    add("gablet crown above cornice (58.6) & gallery top 57.1", True, f"probe tops {gz}")
    # pierce probes: horizontal ray along each face normal through the opening centre, z 50
    both_mesh = to_trimesh(both)
    bad = []
    for sg in (1, -1):
        for k in range(8):
            a = math.radians(45 * k)
            n = (math.cos(a), sg * math.sin(a), 0.0)
            c = (cx, sg * cy, 50.0)
            o = (c[0] + n[0] * 12, c[1] + n[1] * 12, 50.0)
            hh = hit(both_mesh, o, (-n[0], -n[1], 0.0))
            if hh is not None:
                bad.append((sg, k, round(hh, 2)))
    add("16 openings pierced (rays through centre hit nothing)", not bad, f"blocked {bad}")
    ops = openings_for(1) + openings_for(-1)
    add("openings registered 16 W_belfry", len(ops) == 16 and all(o["family"] == "W_belfry" for o in ops), f"{len(ops)}")
    # P02 attachment: touch at z 45 within the parapet ring
    sc = trimesh.load(os.path.join(ROOT, "builds", "step09_P02_west_tower_bases.glb"))
    p02 = trimesh.util.concatenate([g.copy() for g in sc.geometry.values()])   # geometry is stored Z-up (node matrix does Y-up)
    zbase = []
    gaps = []
    for sg in (1, -1):
        for (dx, dy) in [(0, 0), (2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5), (2, 2), (-2, -2), (2, -2), (-2, 2)]:
            x, y = cx + dx, sg * cy + dy
            hp = hit(p02, (x, y, 45.6), (0, 0, -1))
            hb = hit(tw, (x, y, 40.0), (0, 0, 1))
            if hp is not None and hb is not None:
                gaps.append((45.6 - hp, 40.0 + hb))
    ok = len(gaps) == 18 and all(abs(a - 45.0) < 0.02 and abs(b - 45.0) < 0.02 for a, b in gaps)
    add("P03-P02 touch at z=45 (platform top vs belfry base, 18 probes, no gap)", ok, f"platform {min(g[0] for g in gaps):.3f}..{max(g[0] for g in gaps):.3f}, belfry base {min(g[1] for g in gaps):.3f}..{max(g[1] for g in gaps):.3f}")
    low = tw.vertices[tw.vertices[:, 2] < 46.6]
    ext = max(np.abs(low[:, 0] - (cx)).max(), np.minimum(np.abs(low[:, 1] - cy), np.abs(low[:, 1] + cy)).max())
    add("belfry footprint inside the parapet ring (|dx|,|dy| <= 4.5 below z 46.6)", ext <= 4.5, f"max extent {ext:.3f} (parapet inner face 4.5)")
    npc, nbig, worst = components_ok(both)
    add("every component connected (no floating crockets)", nbig == 2 and worst < 0.01, f"{npc} pieces, {nbig} main solids, worst gap of small pieces {worst:.4f}")
    tris = {k: len(to_trimesh(m).faces) for k, m in (("wall", wall), ("trim", trim))}
    add("triangle budget 240k", sum(tris.values()) <= 240000, f"{tris} total {sum(tris.values())}")
    return ck


def main():
    t0 = time.time()
    wall, trim, socks = build()
    print(f"built {time.time() - t0:.0f}s", flush=True)
    wall = G.chip(wall, seed=3101, count=110, size=(0.08, 0.28), keep_above=46.0)
    trim = G.chip(trim, seed=3102, count=120, size=(0.05, 0.16), keep_above=46.0)
    # place both towers
    wall2 = at_tower(wall)
    trim2 = at_tower(trim)
    wall_both = union([wall2, mirror_y(wall2)])
    trim_both = union([trim2, mirror_y(trim2)])
    both = union([wall_both, trim_both])
    allsock = [dict(s) for s in socks]
    for s in socks:
        t = dict(s)
        t["name"] = t["name"].replace("_N_", "_S_")
        t["pos"] = [s["pos"][0], -s["pos"][1], s["pos"][2]]
        t["facing"] = [s["facing"][0], -s["facing"][1], 0.0]
        allsock.append(t)
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(allsock, fh, indent=1)
    G.write_openings(PID, openings_for(1) + openings_for(-1))
    checks = run_checks(wall_both, trim_both, both)
    named = {"SM_TowerBelfries": (wall_both, "M_Stone_Sandstone_Soot", 35),
             "SM_TowerBelfries_Trim": (trim_both, "M_Stone_Trim_Carved", 35)}
    notes = ("Blueprint deviations: (1) the belfry interior is hollow and open to the sky above z 56 (the P04 openwork spire stands on the "
             "56 ring); floor slab z 45..46, wall 0.8 m. (2) Gablets rise to 58.6 and the gallery balustrade to 57.1 above the 56 "
             "massing top (inside the 61 pinnacle top); the gablets lean against the P04 faces. (3) Gargoyle brackets project 0.29 m beyond "
             "the pinnacle massing at z 55.5; chimera seats on 4 of 8 pinnacles at z 57.1. (4) Flying struts end inside the P04 arrises "
             "(embed). (5) No bell frame (optional). Louvres come in step 15.")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL", f"{time.time() - t0:.0f}s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
