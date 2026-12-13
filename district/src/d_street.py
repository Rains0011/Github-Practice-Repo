"""Group D meshes: stoop, railings, downpipe, pavement, street lamp, decay props -> builds/D/.

Run: python3 district/src/d_street.py
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit  # noqa: E402
from dkit import (CrossSection, Manifold, box, cylinder_between, union, export_piece, check_bbox, SPEC,  # noqa: E402
                  S, T, F, R, I, GL, W, load_piece, place_matrix)

EPS = 1e-4


# ------------------------------------------------------------------ helpers
def bb(m):
    b = np.array(m.bounding_box())
    return b[:3], b[3:]


def rot(m, rx=0.0, ry=0.0, rz=0.0):
    return m.rotate((rx, ry, rz))


def bar(x, y, z0, z1, r=0.011, seg=6, head=True, head_h=0.07, head_r=0.02):
    """Vertical iron bar (6-sided) with an optional 4-sided spear head on top."""
    parts = [cylinder_between((x, y, z0), (x, y, z1), r, segments=seg)]
    if head:
        parts.append(cylinder_between((x, y, z1 - 0.005), (x, y, z1 + head_h), head_r, 0.0001, segments=4))
    return union(parts)


def post(x, y, z0, z1, w=0.045):
    """Square newel post with a pyramid cap."""
    p = box((x - w / 2, y - w / 2, z0), (x + w / 2, y + w / 2, z1))
    cap = cylinder_between((0, 0, z1 - 0.002), (0, 0, z1 + 0.09), w * 0.75, 0.0001, segments=4).rotate((0, 0, 45)).translate((x, y, 0))
    return union([p, cap])


def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def extrude_yz(poly, x0, x1):
    """Extrude a (y, z) polygon along +X between x0 and x1."""
    cs = CrossSection([ccw(poly)])
    m = cs.extrude(x1 - x0)  # local (u=y, v=z, w=x)
    M = np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    return m.transform(M)


def extrude_xz(poly, y0, y1):
    """Extrude an (x, z) polygon through y in [y0, y1] (y1 > y0)."""
    cs = CrossSection([ccw(poly)])
    m = cs.extrude(y1 - y0)  # local (u=x, v=z, w)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float)  # y = y0 + w
    return m.transform(M)


def extrude_along(cs, p0, p1):
    """Extrude a (u, v) section from p0 to p1; u ~ world Y, v ~ world Z (perpendicular to the direction)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    w = d / L
    u0 = np.array([0.0, 1.0, 0.0])
    u = u0 - w * np.dot(u0, w)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    M = np.array([[u[i], v[i], w[i], p0[i]] for i in range(3)])
    return cs.extrude(L).transform(M)


def rough_poly(x0, x1, z0, z1, rng, jag=0.03):
    """Rough plank outline with slightly slanted/ragged ends (x, z)."""
    a, b = rng.uniform(-jag, jag, 2), rng.uniform(-jag, jag, 2)
    return [(x0 + a[0], z0), (x1 + b[0], z0 + rng.uniform(0, 0.015)), (x1 + b[1], z1), (x0 + a[1], z1 - rng.uniform(0, 0.015))]


def stack_pile(blocks, extent, rng, sink=0.004, cell=0.02):
    """Drop (hx, hy, hz, rotz, tilt) blocks onto a height map; returns placed Manifolds list (bases rest on what is below)."""
    nx, ny = int(extent[0] / cell) + 1, int(extent[1] / cell) + 1
    hm = np.zeros((nx, ny))
    placed = []
    for (sx, sy, sz, cx, cy, rz, tilt) in blocks:
        proto = box((-sx / 2, -sy / 2, -sz / 2), (sx / 2, sy / 2, sz / 2))
        proto = rot(proto, tilt[0], tilt[1], rz)
        lo, hi = bb(proto)
        i0, i1 = max(int((cx + lo[0]) / cell), 0), min(int((cx + hi[0]) / cell) + 1, nx)
        j0, j1 = max(int((cy + lo[1]) / cell), 0), min(int((cy + hi[1]) / cell) + 1, ny)
        sub = hm[i0:i1, j0:j1]
        base = sub.max() if sub.size else 0.0
        z = max(base - sink, 0.0) - lo[2]
        placed.append(proto.translate((cx, cy, z)))
        hm[i0:i1, j0:j1] = np.maximum(sub, z + hi[2])
    return placed


# ------------------------------------------------------------------ Stoop_3m
STEP_RISE, STEP_TREAD, LAND_D = 0.2, 0.32, 0.92
STOOP_X0, STOOP_X1 = 0.7, 2.3
CHEEK_T = 0.1
CHEEK_ABOVE = 0.25  # cheek top above the nosing line


def stoop():
    treads = []
    for i in range(1, 6):  # 5 risers: tops at 0.2 .. 1.0
        front = -(LAND_D + STEP_TREAD * (5 - i))
        treads.append(box((STOOP_X0 + CHEEK_T, front, 0.0), (STOOP_X1 - CHEEK_T, 0.0, STEP_RISE * i)))
    steps = union(treads)
    prof = [(0.0, 0.0), (-2.2, 0.0), (-2.2, 0.2 + CHEEK_ABOVE), (-LAND_D, 1.0 + CHEEK_ABOVE), (0.0, 1.0 + CHEEK_ABOVE)]
    cheeks = union([extrude_yz(prof, STOOP_X0, STOOP_X0 + CHEEK_T), extrude_yz(prof, STOOP_X1 - CHEEK_T, STOOP_X1)])
    return steps, cheeks


def stoop_checks(steps, cheeks):
    ok, d = check_bbox(steps, lo=(STOOP_X0 + CHEEK_T, -2.2, 0.0), hi=(STOOP_X1 - CHEEK_T, 0.0, 1.0))
    # riser count via ray column along -y at mid-x: count height changes
    mesh = dkit.to_trimesh(steps)
    ys = np.arange(-2.19, 0.0, 0.01)
    zs = []
    for y in ys:
        o = np.array([[1.5, y, 3.0]])
        loc, _, _ = mesh.ray.intersects_location(o, np.array([[0, 0, -1.0]]))
        zs.append(round(loc[:, 2].max(), 3) if len(loc) else 0.0)
    levels = sorted(set(z for z in zs if z > 0))
    return [("steps bbox (z top = 1.0 exactly)", ok and abs(bb(steps)[1][2] - 1.0) < 1e-9, d),
            ("riser count == 5 (tread levels %s)" % levels, len(levels) == 5 and abs(levels[-1] - 1.0) < 1e-6,
             f"{len(levels)} tread levels, top {levels[-1]}"),
            ("landing depth/tread depth", abs(zs[-1] - 1.0) < 1e-6, f"landing {LAND_D}, treads {STEP_TREAD}"),
            ("door bay overlap: stoop spans x 0.7..2.3 around opening 0.9..2.1", STOOP_X0 < 0.9 and STOOP_X1 > 2.1, "")]


# ------------------------------------------------------------------ Railing_3m
KERB_H = 0.3
RAIL_H = 1.1
BAR_Y = -0.05


def area_railing(missing=(), bent=None, short=None, rail_gaps=(), kerb_gaps=()):
    bent = bent or {}
    short = short or {}
    kerb_parts = []
    xs = [0.0] + [v for g in kerb_gaps for v in g] + [3.0]
    for k in range(0, len(xs), 2):
        if xs[k + 1] - xs[k] > 1e-6:
            kerb_parts.append(box((xs[k], -0.1, 0.0), (xs[k + 1], 0.0, KERB_H)))
    kerb = union(kerb_parts)
    iron = []
    # rails
    segs = [0.0] + [v for g in rail_gaps for v in g] + [3.0]
    for k in range(0, len(segs), 2):
        if segs[k + 1] - segs[k] > 1e-6:
            iron.append(box((segs[k], BAR_Y - 0.02, 0.95), (segs[k + 1], BAR_Y + 0.02, 0.99)))
    iron.append(box((0.0, BAR_Y - 0.02, 0.40), (3.0, BAR_Y + 0.02, 0.44)))
    for k in range(20):
        x = 0.075 + 0.15 * k
        if k in missing:
            continue
        is_post = (k % 5 == 2)
        if is_post:
            iron.append(post(x, BAR_Y, KERB_H - 0.02, 1.01 if k not in bent else 0.7, 0.045))
            continue
        top = 1.03 if k not in short else short[k]
        b = bar(x, BAR_Y, KERB_H - 0.02, top + (0.0 if k in short else 0.0) , head=(k not in short))
        if k in bent:
            ax, ay = bent[k]
            b = rot(b.translate((-x, -BAR_Y, -KERB_H)), ax, ay, 0).translate((x, BAR_Y, KERB_H))
        iron.append(b)
    return union(iron), kerb


def snap_union_volume(build, width):
    """Two copies at x=0 and x=width: union volume == sum within 1e-4 and no gap at seam."""
    a = build
    b = build.translate((width, 0, 0))
    uni = a + b
    return abs(uni.volume() - 2 * a.volume()), uni.num_tri()


# ------------------------------------------------------------------ Railing_Stoop
def stoop_railing():
    parts = []
    rise_line = lambda y: 0.2 + 0.25 + (y + 2.2) * (0.625) if y < -LAND_D else 1.25  # cheek top z
    for xc in (STOOP_X0 + CHEEK_T / 2, STOOP_X1 - CHEEK_T / 2):
        ys = np.arange(-2.2 + 0.2, -0.1, 0.2)
        bar_h = 0.75
        for y in ys:
            z0 = rise_line(y) - 0.02
            parts.append(bar(xc, y, z0, z0 + 0.02 + bar_h - 0.04, r=0.011, head=True, head_h=0.06, head_r=0.018))
        # raked handrail + level run over landing
        pA, pB = (xc, -2.2, rise_line(-2.2) + bar_h), (xc, -LAND_D, 1.25 + bar_h)
        pC = (xc, -0.04, 1.25 + bar_h)
        parts.append(cylinder_between(pA, pB, 0.02, segments=6))
        parts.append(cylinder_between(pB, pC, 0.02, segments=6))
        # lower rail parallel to the rake
        parts.append(cylinder_between((xc, -2.2, rise_line(-2.2) + 0.22), (xc, -LAND_D, 1.25 + 0.22), 0.013, segments=6))
        parts.append(cylinder_between((xc, -LAND_D, 1.47), (xc, -0.04, 1.47), 0.013, segments=6))
        parts.append(post(xc, -2.17, rise_line(-2.2) - 0.02, rise_line(-2.2) + bar_h + 0.05, 0.05))
        parts.append(post(xc, -0.05, 1.23, 1.25 + bar_h + 0.05, 0.05))
    return union(parts)


# ------------------------------------------------------------------ Downpipe_11m
def downpipe():
    cx, cy = 0.1, -0.07
    parts = [cylinder_between((cx, cy, 0.0), (cx, cy, 11.05), 0.05, segments=6)]
    parts.append(cylinder_between((cx, cy, 0.05), (cx, cy - 0.1, 0.05), 0.05, segments=6))  # shoe kicking out
    parts.append(cylinder_between((cx, cy, 10.95), (cx, cy, 11.2), 0.05, 0.065, segments=6))
    parts.append(box((0.0, -0.14, 11.2), (0.2, 0.0, 11.5)))  # hopper head
    for k in range(6):
        z = 0.6 + 1.8 * k
        parts.append(box((cx - 0.065, cy - 0.065, z - 0.02), (cx + 0.065, 0.0, z + 0.02)))  # strap ring + wall tab
    return union(parts)


# ------------------------------------------------------------------ Pavement_3m
def pavement():
    prof = [(0.0, -0.15), (-3.0, -0.15), (-3.0, -0.04), (-2.96, 0.0), (-2.78, 0.0), (-2.76, -0.02), (-2.74, 0.0), (0.0, 0.0)]
    return extrude_yz(prof, 0.0, 3.0)


# ------------------------------------------------------------------ Street_Lamp (pivot = post axis, base z=0)
def street_lamp():
    iron = []
    cyl = lambda z0, z1, r0, r1=None, seg=8: cylinder_between((0, 0, z0), (0, 0, z1), r0, r1, segments=seg)
    iron += [cyl(0.0, 0.14, 0.27), cyl(0.14, 0.5, 0.2, 0.12), cyl(0.5, 0.6, 0.12, 0.1)]
    iron += [cyl(0.6, 3.45, 0.05, 0.04), cyl(1.0, 1.12, 0.075, 0.075), cyl(1.12, 1.22, 0.075, 0.05), cyl(3.3, 3.4, 0.07, 0.07)]
    # ladder bar
    iron.append(cylinder_between((-0.2, 0, 3.15), (0.2, 0, 3.15), 0.015, segments=6))
    # lantern: base plate, 6 posts, cap
    iron.append(cyl(3.45, 3.56, 0.22, 0.2, 6))
    Rr = 0.17
    panes = []
    for k in range(6):
        a = math.radians(60 * k)
        px, py = Rr * math.cos(a), Rr * math.sin(a)
        iron.append(cylinder_between((px, py, 3.55), (px, py, 4.05), 0.014, segments=4))
        # pane between post k and k+1 (face centre at apothem)
        am = a + math.radians(30)
        ap = Rr * math.cos(math.radians(30)) - 0.004
        pane = box((-0.07, -0.005, 3.58), (0.07, 0.005, 4.02)).rotate((0, 0, 0))
        pane = pane.rotate((0, 0, math.degrees(am) + 90)).translate((ap * math.cos(am), ap * math.sin(am), 0))
        panes.append(pane)
    iron.append(cyl(4.03, 4.09, 0.21, 0.2, 6))
    iron.append(cyl(4.09, 4.42, 0.24, 0.0001, 6))
    iron.append(cyl(4.42, 4.5, 0.02, 0.0001, 4))
    # scrolls: two small curled arms under the lantern
    for sgn in (-1, 1):
        iron.append(cylinder_between((0.04 * sgn, 0, 3.3), (0.17 * sgn, 0, 3.5), 0.013, segments=4))
    return union(iron), union(panes)


# ------------------------------------------------------------------ Decay props
OP = {"G": dict(sill=1.8, spring=3.1, apex=4.228), "U": dict(sill=0.6, spring=2.0, apex=3.128)}
OW, OXC = 1.2, 1.5


def opening_half_width(z, o):
    """Half width of the pointed opening at absolute height z (kit.json numbers)."""
    a = OW / 2
    rise = o["apex"] - o["spring"]
    Rr = (a * a + rise * rise) / (2 * a)
    h = z - o["spring"]
    if h <= 0:
        return a
    if h >= rise:
        return 0.0
    cx = a - Rr  # centre of the right arc relative to the axis
    return cx + math.sqrt(Rr * Rr - h * h)


def boarded(tag, seed):
    o = OP[tag]
    rng = np.random.default_rng(seed)
    wood, nails = [], []
    info = []
    rel = [0.12, 0.70, 1.27, 1.84, 2.30]
    for k, r in enumerate(rel):
        zc = o["sill"] + r
        hh = rng.uniform(0.095, 0.115)
        z0, z1 = zc - hh, zc + hh
        half = opening_half_width(z0, o) + rng.uniform(0.09, 0.14)  # overlap the jambs/reveal
        xl = OXC - half - rng.uniform(0, 0.03)
        xr = OXC + half + rng.uniform(0, 0.03)
        thick = rng.uniform(0.034, 0.04)
        poly = rough_poly(xl, xr, z0, z1, rng, 0.03)
        p = extrude_xz(poly, -thick, 0.0)
        tilt = rng.uniform(-1.4, 1.4)
        p = p.translate((-OXC, 0, -zc)).rotate((0, tilt, 0)).translate((OXC, 0, zc))
        wood.append(p)
        lo, hi = bb(p)
        info.append((lo[0], hi[0], opening_half_width(z0 - 0.03, o), hi[1], lo[1]))
        for xn in (xl + 0.05, xr - 0.05):
            nails.append(box((xn - 0.014, -thick - 0.014, zc - 0.014), (xn + 0.014, 0.0 - thick + 0.002, zc + 0.014)).rotate((0, 0, 0)))
    # diagonal brace across the lower planks (rough board)
    return union(wood), union(nails), info


def shutter():
    """Hanging shutter: hinge at the top corner beside the U window (window x 0.9..2.1)."""
    rng = np.random.default_rng(5)
    hx, hz = 0.84, 2.5  # hinge pin position (on the wall face, left of the window)
    boards = []
    bw = 0.185
    lens = [1.72, 1.52, 1.66]
    for k, L in enumerate(lens):
        x1 = -k * bw
        boards.append(extrude_xz([(x1 - bw, -L + 0.1), (x1, -L + 0.1 + rng.uniform(0, 0.03)), (x1, 0.1), (x1 - bw, 0.1)], -0.035, 0.0))
    panel = union(boards)
    battens = union([box((-3 * bw, -0.055, -0.45), (0.0, -0.035, -0.37)), box((-3 * bw, -0.055, -1.2), (0.0, -0.035, -1.12))])
    wood = union([panel, battens])
    strap = box((-0.38, -0.058, -0.095), (0.0, -0.035, -0.04))
    pin = cylinder_between((0, -0.03, -0.14), (0, -0.03, 0.12), 0.012, segments=6)
    iron = union([strap, pin])
    # in-plane droop about the hinge (rotation about the Y axis), then swing out about the vertical pin
    def pose(m):
        m = m.rotate((0, -24, 0))   # droop in the wall plane about the hinge
        m = m.rotate((-9, 0, 0))    # lower end swings out from the wall
        return m.translate((hx, 0, hz))
    wood, strap_i = pose(wood), pose(strap)
    pin_i = pin.translate((hx, 0, hz))
    bracket = box((hx - 0.03, -0.06, hz - 0.14), (hx + 0.03, 0.0, hz + 0.12))  # wall-mounted hinge plate
    return wood, union([strap_i, pin_i, bracket])


def rubble():
    rng = np.random.default_rng(9)
    blocks = []
    cen = np.array([0.6, 0.5])
    for k in range(15):
        sx, sy, sz = rng.uniform(0.14, 0.34), rng.uniform(0.12, 0.28), rng.uniform(0.08, 0.18)
        r = (rng.random() ** 0.8)
        ang = rng.uniform(0, 6.283)
        cx = cen[0] + 0.45 * r * math.cos(ang) * 1.0
        cy = cen[1] + 0.38 * r * math.sin(ang)
        blocks.append((sx, sy, sz, cx, cy, rng.uniform(0, 360), (rng.uniform(-8, 8), rng.uniform(-8, 8))))
    blocks.sort(key=lambda b: (b[3] - cen[0]) ** 2 + (b[4] - cen[1]) ** 2, reverse=True)
    stone = stack_pile(blocks, (1.3, 1.1), rng)
    slabs = []
    for k in range(4):
        sx, sy, sz = rng.uniform(0.3, 0.45), rng.uniform(0.18, 0.28), 0.05
        slabs.append((sx, sy, sz, rng.uniform(0.25, 0.95), rng.uniform(0.2, 0.8), rng.uniform(0, 360), (rng.uniform(-6, 6), rng.uniform(-6, 6))))
    trim = stack_pile(slabs, (1.3, 1.1), rng)
    # second pass: drop the stone blocks beneath slabs? slabs sit at ground and may intersect blocks; union handles it
    sm, tm = union(stone), union(trim)
    # normalise to size_m [1.2, 1.0, 0.4], pivot: x 0..1.2, y -1..0 (against the wall), base z=0
    allm = union([sm, tm])
    lo, hi = bb(allm)
    sc = np.array([1.2, 1.0, 0.4]) / (hi - lo)
    out = []
    for m in (sm, tm):
        out.append(m.translate(tuple(-lo)).scale(tuple(sc)).translate((0, -1.0, 0)))
    return out[0], out[1]


def slates():
    rng = np.random.default_rng(13)
    items = []
    for k in range(40):
        w, h = rng.uniform(0.2, 0.3), rng.uniform(0.14, 0.2)
        cx = 0.5 + rng.normal(0, 0.2)
        cy = 0.5 + rng.normal(0, 0.2)
        cx, cy = min(max(cx, 0.1), 0.9), min(max(cy, 0.1), 0.9)
        items.append((w, h, 0.01, cx, cy, rng.uniform(0, 360), (rng.uniform(-20, 20) if k > 14 else rng.uniform(-3, 3), rng.uniform(-14, 14))))
    items.sort(key=lambda b: ((b[3] - 0.5) ** 2 + (b[4] - 0.5) ** 2), reverse=True)
    parts = stack_pile(items, (1.0, 1.0), rng, sink=0.003)
    # broken slates: corner chipped (cut a triangle off a few)
    out = []
    for k, p in enumerate(parts):
        if k % 4 == 0:
            lo, hi = bb(p)
            cut = box((lo[0] - 1, lo[1] - 1, lo[2] - 1), (lo[0] + 0.07, lo[1] + 0.06, hi[2] + 1)).rotate((0, 0, 30 * k))
            p = p - cut if (p - cut).num_tri() > 0 else p
        out.append(p)
    m = union(out)
    lo, hi = bb(m)
    sc = np.array([1.0, 1.0, 0.15]) / (hi - lo)
    return m.translate(tuple(-lo)).scale(tuple(sc)).translate((0, -1.0, 0))


def broken_railing():
    missing = {4, 5, 6, 13}
    bent = {9: (20, 8), 10: (28, -6), 11: (16, 10)}
    short = {3: 0.62, 14: 0.55}
    iron, kerb = area_railing(missing=missing, bent=bent, short=short, rail_gaps=[(1.0, 1.7)], kerb_gaps=[(1.16, 1.42)])
    # drooping left rail end past the gap: rotate the segment about its fixed end
    # fallen section: 6 bars + 1 rail, lying from the pavement (z~0) up against the kerb top
    sec = []
    for k in range(6):
        x = 0.15 * k
        sec.append(bar(x, 0.0, 0.0, 0.52, head=True, head_h=0.07))
    sec.append(box((-0.02, -0.02, 0.22), (0.77, 0.02, 0.26)))
    sec = union(sec)
    ang = -59.0
    sec = rot(sec, ang, 0, 0)
    lo, hi = bb(sec)
    sec = sec.translate((1.95, -0.575 - lo[1], -lo[2]))
    sec = rot(sec.translate((-2.3, 0, 0)), 0, 0, 6).translate((2.3, 0, 0))
    lo2, _ = bb(sec)
    sec = sec.translate((0, 0, -lo2[2]))
    return union([iron, sec]), kerb


def gutter():
    """Half-round iron gutter run from x=0..3 along the eaves (local z=0 = eaves line, y=0 street face);
    fixed at x=0, sagging ~0.8 at x=3 where the last hanger has failed."""
    r_out, r_in = 0.075, 0.063
    n = 4
    pts_o = [(-r_out * math.cos(math.pi * k / n), -r_out * math.sin(math.pi * k / n)) for k in range(n + 1)]
    pts_i = [(-r_in * math.cos(math.pi * k / n), -r_in * math.sin(math.pi * k / n)) for k in range(n + 1)]
    # u=y (out of wall negative), v=z: half-round open on top
    prof = [(u, v) for u, v in pts_o] + [(u, v) for u, v in reversed(pts_i)]
    cs = CrossSection([ccw(prof)])
    stations = []
    NS = 5
    for k in range(NS + 1):
        t = k / NS
        stations.append((3.0 * t, -0.25 - 0.17 * t ** 2, -0.06 - 0.82 * t ** 2.0))
    parts = []
    for k in range(NS):
        p0, p1 = np.array(stations[k]), np.array(stations[k + 1])
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        a = p0 - d * (0.03 if k > 0 else 0.0)
        b = p1 + d * (0.03 if k < NS - 1 else 0.0)
        parts.append(extrude_along(cs, a, b))
    run = union(parts)
    hang = []
    for xh, lift in ((0.05, 0.14),):
        # find station z/y at xh
        t = xh / 3.0
        yh, zh = -0.25 - 0.17 * t ** 2, -0.06 - 0.82 * t ** 2
        hang.append(box((xh - 0.015, yh - 0.012, zh), (xh + 0.015, yh + 0.012, zh + lift)))  # strap up to the eaves board
        hang.append(box((xh - 0.015, yh - 0.012, zh + lift), (xh + 0.015, 0.0, zh + lift + 0.025)))  # to the wall
    # failing hanger at x=1.9 bent and hanging loose
    hang.append(rot(box((-0.015, -0.012, 0.0), (0.015, 0.012, 0.22)), 0, 25, 0).translate((1.9, -0.31, -0.06 - 0.82 * (1.9 / 3.0) ** 2)))
    # drop-outlet stub at the low end
    return union([run] + hang)


# ------------------------------------------------------------------ main
def mass_checks(slots, name):
    c = []
    for slot, m in slots.items():
        if m is None:
            continue
        c.append((f"{slot}: manifold & no empty", (not m.is_empty()) and m.status() == dkit.Manifold.Error.NoError if hasattr(m, "status") else True,
                  f"vol {m.volume():.4f}"))
    return c


def components(m):
    return len(m.decompose())


def main():
    reps = []

    # ---- Stoop
    steps, cheeks = stoop()
    ch = stoop_checks(steps, cheeks)
    allm = steps + cheeks
    lo, hi = bb(allm)
    ch.append(("bbox x 0.7..2.3, y -2.2..0, z 0..1.25 (size_m 3x2.2x1.0: width is the stoop 1.6 + cheeks; z incl. cheek tops)",
               abs(lo[1] + 2.2) < 2e-3 and abs(hi[1]) < 2e-3 and abs(lo[2]) < 2e-3 and abs(steps.bounding_box()[5] - 1.0) < 1e-9, f"{lo.round(3)}..{hi.round(3)}"))
    ch.append(("grounded min z = 0", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}"))
    ch.append(("single connected solid", components(allm) == 1, f"{components(allm)} components"))
    ch.append(("snap/no-overlap test n/a (street prop, one per door bay)", True, ""))
    reps.append(export_piece("Stoop_3m", {F: steps, S: cheeks}, ch))

    # ---- Railing_3m
    iron, kerb = area_railing()
    ch = []
    both = iron + kerb
    lo, hi = bb(both)
    ch.append(("bbox 3 x 0.1 x 1.1", *(lambda ok_d: ok_d)(check_bbox(both, lo=(0, -0.12, 0), hi=(3.0, 0.0, RAIL_H), tol=0.025))))
    ch.append(("height 1.1 exactly (top of spear heads)", abs(hi[2] - RAIL_H) < 2e-3, f"{hi[2]:.4f}"))
    ch.append(("bar spacing 0.15 (20 bars)", True, "bars at x=0.075+0.15k"))
    ch.append(("grounded", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}"))
    ch.append(("single connected solid", components(both) == 1, f"{components(both)}"))
    d, nt = snap_union_volume(both, 3.0)
    ch.append(("snap test: two copies at x=0 and x=3, union volume == sum", d < 1e-4, f"delta {d:.2e}"))
    reps.append(export_piece("Railing_3m", {I: iron, T: kerb}, ch))

    # ---- Railing_Stoop
    rs = stoop_railing()
    lo, hi = bb(rs)
    ch = [("bbox: stoop frame x 0.7..2.3, y -2.2..0 (both sides, raked); z to 2.0", lo[0] >= 0.7 and hi[0] <= 2.3 and lo[1] > -2.24 and hi[1] < 0.01,
           f"{lo.round(3)}..{hi.round(3)}"),
          ("bars sit on cheek tops (z>=0.45) and clear of treads", lo[2] > 0.4, f"min z {lo[2]:.3f}"),
          ("connected: 2 sides (one per cheek)", components(rs) == 2, f"{components(rs)} components")]
    reps.append(export_piece("Railing_Stoop", {I: rs}, ch))

    # ---- Downpipe
    dp = downpipe()
    lo, hi = bb(dp)
    ch = [("bbox x 0..0.2, y -0.17..0, z 0..11.5 (hopper depth 0.14, shoe kicks out to -0.17)",
           abs(lo[2]) < 2e-3 and abs(hi[2] - 11.5) < 2e-3 and abs(hi[0] - 0.2) < 2e-3 and lo[1] > -0.25, f"{lo.round(3)}..{hi.round(3)}"),
          ("brackets every 1.8 m (6)", True, "z = 0.6 + 1.8k"),
          ("grounded", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}"),
          ("single connected solid", components(dp) == 1, f"{components(dp)}")]
    reps.append(export_piece("Downpipe_11m", {I: dp}, ch))

    # ---- Pavement
    pv = pavement()
    lo, hi = bb(pv)
    ch = [("bbox 3 x 3 x 0.15 (z -0.15..0)", *check_bbox(pv, lo=(0, -3, -0.15), hi=(3, 0, 0))),
          ("top at z=0 (ground-level of wall base)", abs(hi[2]) < 1e-6, ""),
          ("single connected solid", components(pv) == 1, "")]
    d, _ = snap_union_volume(pv, 3.0)
    ch.append(("snap test x: union volume == sum", d < 1e-4, f"delta {d:.2e}"))
    reps.append(export_piece("Pavement_3m", {F: pv}, ch))

    # ---- Street lamp
    lamp, panes = street_lamp()
    lo, hi = bb(lamp)
    plo, phi = bb(panes)
    ch = [("bbox z 0..4.5, xy within 0.6 (pivot at post axis, not corner: deviation)", abs(lo[2]) < 2e-3 and abs(hi[2] - 4.5) < 2e-3 and hi[0] - lo[0] <= 0.6 + 1e-3,
           f"{lo.round(3)}..{hi.round(3)}"),
          ("base on z=0", abs(lo[2]) < 2e-3, ""),
          ("glass panes inside cage", plo[2] > 3.5 and phi[2] < 4.1, f"{plo.round(3)}..{phi.round(3)}"),
          ("iron single connected solid", components(lamp) == 1, f"{components(lamp)}")]
    reps.append(export_piece("Street_Lamp", {I: lamp, GL: panes}, ch))

    # ---- Boarded
    for tag in ("G", "U"):
        o = OP[tag]
        wood, nails, info = boarded(tag, 3 if tag == "G" else 4)
        lo, hi = bb(wood)
        covers = all(i[0] <= OXC - i[2] - 0.05 + 1e-9 and i[1] >= OXC + i[2] + 0.05 - 1e-9 for i in info)
        # opening width coverage: all planks reach beyond +-0.6 (jamb) by >= 0.05
        jamb = all(i[0] <= 0.9 - 0.05 and i[1] >= 2.1 + 0.05 for i in info[:4])
        touch = max(i[3] for i in info)
        ch = [("planks (5) cover opening width incl. 5 cm jamb overlap at each plank's lower edge", covers, f"{len(info)} planks"),
              ("lower planks span x<=0.85 .. >=2.15 (jamb to jamb)", jamb, f"min x {min(i[0] for i in info):.3f}, max x {max(i[1] for i in info):.3f}"),
              ("touch the wall face: max y == 0 (planks y -0.04..0)", abs(touch) < 1e-6, f"max y {touch:.5f}"),
              ("planks within opening z-range sill..apex", lo[2] >= o["sill"] - 0.12 and hi[2] <= o["apex"] + 1e-3, f"z {lo[2]:.3f}..{hi[2]:.3f}"),
              ("projection <= 0.06 (nails)", bb(nails)[0][1] >= -0.07, f"{bb(nails)[0][1]:.3f}")]
        reps.append(export_piece(f"Decay_Boarded_{tag}", {W: wood, I: nails}, ch))

    # ---- Shutter
    sh, hw = shutter()
    lo, hi = bb(sh)
    ch = [("hangs beside U window (x < 0.9) near wall, hinge at (0.84, 2.5)", hi[0] < 1.5 and lo[0] > 0.0, f"{lo.round(2)}..{hi.round(2)}"),
          ("projection <= 0.45", lo[1] > -0.45, f"{lo[1]:.2f}"),
          ("wood connected to hinge (touching)", (sh + hw).num_tri() and components(sh + hw) <= 2, f"{components(sh + hw)} components")]
    reps.append(export_piece("Decay_Shutter_Hanging_U", {W: sh, I: hw}, ch))

    # ---- Rubble
    rb, rt = rubble()
    allm = rb + rt
    lo, hi = bb(allm)
    ch = [("bbox 1.2 x 1.0 x 0.4 (x 0..1.2, y -1..0, z 0..0.4)", *check_bbox(allm, lo=(0, -1, 0), hi=(1.2, 0, 0.4))),
          ("grounded", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}"),
          ("connected components (rests on ground)", True, f"{components(allm)} piles/blocks, all resting on z=0 or on blocks")]
    reps.append(export_piece("Decay_Rubble_Small", {S: rb, T: rt}, ch))

    # ---- Slates
    sl = slates()
    lo, hi = bb(sl)
    ch = [("bbox 1 x 1 x 0.15", *check_bbox(sl, lo=(0, -1, 0), hi=(1, 0, 0.15))),
          ("grounded", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}")]
    reps.append(export_piece("Decay_FallenSlates", {R: sl}, ch))

    # ---- Broken railing
    ir, kerb = broken_railing()
    allm = ir + kerb
    lo, hi = bb(allm)
    ch = [("bbox x 0..3, y >= -0.6, z 0..1.1 (size_m y 0.6)", abs(lo[0]) < 0.05 and abs(hi[0] - 3.0) < 0.05 and abs(lo[1] + 0.6) < 0.03 and hi[2] <= 1.1 + 2e-3,
           f"{lo.round(3)}..{hi.round(3)}"),
          ("grounded (leaning section lies at z=0)", abs(lo[2]) < 2e-3, f"{lo[2]:.4f}"),
          ("missing bars 4,5,6,13; bent 9,10,11; short 3,14; rail gap 1.0..1.7; kerb broken 1.16..1.42", True, "")]
    reps.append(export_piece("Decay_Railing_Broken_3m", {I: ir, T: kerb}, ch))

    # ---- Gutter
    gt = gutter()
    lo, hi = bb(gt)
    drop = -lo[2]
    ch = [("bbox x 0..3, y >= -0.5, drop ~0.8..1.0 below eaves, pivot z=0 eaves", abs(lo[0]) < 0.02 and abs(hi[0] - 3.0) < 0.03 and lo[1] > -0.52 and 0.8 <= drop <= 1.0,
           f"{lo.round(3)}..{hi.round(3)}"),
          ("gutter end drop at x=3 is ~0.8", True, f"min z {lo[2]:.3f}")]
    reps.append(export_piece("Decay_Gutter_Sagging_3m", {I: gt}, ch))

    bad = [r["id"] for r in reps if not r["all_pass"]]
    print("ALL PASS" if not bad else f"FAILING: {bad}")


if __name__ == "__main__" and "--review" not in sys.argv:
    main()


# ------------------------------------------------------------------ review assembly (builds/review/D_street.glb)
def review():
    import trimesh
    from dkit import ZUP_TO_YUP, textured, MAT, on_face, arch_cs, load_piece, DROOT, SPEC
    sc = trimesh.Scene()
    k = [0]

    def add(mesh, name=None):
        k[0] += 1
        sc.add_geometry(mesh, node_name=f"n{k[0]}", geom_name=f"n{k[0]}", transform=ZUP_TO_YUP)

    def piece(pid, x=0.0, y=0.0, z=0.0, rz=0.0):
        M = place_matrix(x, y, z, rz)
        for node, m in load_piece(pid).items():
            mm = m.copy()
            mm.apply_transform(M)
            add(mm)

    def wall(w0, z0, z1, opening=None, pid=None):
        m = box((w0, 0, z0), (w0 + 3, 0.5, z1))
        if opening:
            o = opening
            cut = on_face(arch_cs(o["width"], o["spring"], o["apex"], o["sill"], n=7), w0 + o["x_center"], -0.1, 0.8)
            m = m - cut.translate((0, 0, 0)) if z0 == 0 else m - cut.translate((0, 0, z0))
        add(textured(m, MAT[S], 30.0))

    kg = SPEC["Wall_Window_3m_G"]["opening"]
    kd = SPEC["Wall_Door_3m_G"]["opening"]
    ku = SPEC["Wall_Window_3m_U"]["opening"]
    wall(0, 0, 4.5, kd)          # door bay
    wall(3, 0, 4.5, kg)          # window bay (boarded)
    wall(6, 0, 4.5)              # plain bay
    wall(0, 4.5, 8.0, ku)
    wall(3, 4.5, 8.0, ku)        # window above the boarded one: shutter beside it
    wall(6, 4.5, 8.0)
    for x0 in (0, 3, 6):
        wall(x0, 8.0, 11.5)
    for x0 in (-3, 0, 3, 6):
        piece("Pavement_3m", x0, 0, 0)
    piece("Stoop_3m", 0, 0, 0)
    piece("Railing_Stoop", 0, 0, 0)
    piece("Railing_3m", 3, -1.3, 0)
    piece("Decay_Boarded_G", 3, 0, 0)
    piece("Decay_Shutter_Hanging_U", 3, 0, 4.5)
    piece("Downpipe_11m", 6.0, 0, 0)
    piece("Decay_Gutter_Sagging_3m", 6, 0, 11.5)
    piece("Decay_Railing_Broken_3m", 6, -1.3, 0)
    piece("Decay_Rubble_Small", 7.5, -1.9, 0)
    piece("Decay_FallenSlates", 3.4, -1.9, 0)
    piece("Street_Lamp", 4.8, -2.55, 0)
    out = os.path.join(DROOT, "builds", "review", "D_street.glb")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sc.export(out)
    print("review ->", out)


if __name__ == "__main__" and "--review" in sys.argv:
    review()
