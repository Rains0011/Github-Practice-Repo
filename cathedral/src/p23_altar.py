"""P23 high altar, reredos, candle stands, corona chandelier, chains and aisle gates (all world coordinates)."""
import math

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

import gothic as G
from geom import box, cylinder_between, frame, union
from p23_kit import (TAU, cone, ext_x, poly, prism_xy, rect_cs, spiral_pts, sphere, torus, tube)

CEN = (24.0, 0.0)
ANG = [-90, -54, -18, 18, 54, 90]


# ================================================================= platform + altar (marble)

def apse_cs(R, xw=0.0):
    pts = [(CEN[0] + R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in ANG]
    return CrossSection([pts]) ^ rect_cs(CEN[0] + xw, -20, 60, 20)


def moulded(cs, z0, z1, cham=0.03, inset=0.0):
    c0 = cs.offset(-inset, JoinType.Miter) if inset else cs
    a = prism_xy(c0, z0, z1 - cham)
    b = prism_xy(c0.offset(-cham, JoinType.Miter), z1 - 0.001, z1)
    return Manifold.batch_hull([a, b])


def platform():
    tiers = [(4.0, 0.0, 0.15), (3.95, 0.45, 0.30), (3.9, 0.9, 0.45)]
    return union([moulded(apse_cs(R, xw), 0.0, top, 0.025) for R, xw, top in tiers])


def niche_cut(cs, depth, origin_xy, u_axis, normal):
    return G.place(cs, depth, (origin_xy[0], origin_xy[1], 0.0), u_axis, normal)


def altar_body():
    parts = []
    foot = rect_cs(25.9, -1.5, 27.2, 1.5)
    parts.append(moulded(foot, 0.45, 0.58, 0.03))
    body = box((26.06, -1.42, 0.58), (27.2, 1.42, 1.38))
    cuts = []
    lancet = G.cusped_light(0.4, 1.05, 1.28, 0.72, cusp=0.2)
    for yc in (-1.08, -0.54, 0.0, 0.54, 1.08):
        cuts.append(niche_cut(lancet, 0.14, (26.06, yc), (0, 1, 0), (-1, 0, 0)))
    for sg in (-1, 1):
        for xc in (26.45, 26.82):
            cuts.append(niche_cut(lancet, 0.14, (xc, sg * 1.42), (1, 0, 0), (0, sg, 0)))
    parts.append(body - union(cuts))
    # corner colonnettes with base rings and capitals
    for sx in (26.1, 27.16):
        for sy in (-1.38, 1.38):
            parts.append(cylinder_between((sx, sy, 0.58), (sx, sy, 1.38), 0.045, 0.045, 10))
            parts.append(cylinder_between((sx, sy, 1.32), (sx, sy, 1.38), 0.062, 0.062, 10))
    # mensa: undercut, moulded slab
    ms = rect_cs(25.95, -1.55, 27.2, 1.55)
    a = prism_xy(ms.offset(-0.07, JoinType.Miter), 1.38, 1.39)
    b = prism_xy(ms, 1.44, 1.5)
    mensa = Manifold.batch_hull([a, b])
    # five consecration crosses incised into the top
    crosses = []
    for (x, y) in ((26.15, -1.3), (26.15, 1.3), (27.0, -1.3), (27.0, 1.3), (26.58, 0.0)):
        crosses.append(box((x - 0.06, y - 0.008, 1.492), (x + 0.06, y + 0.008, 1.51)))
        crosses.append(box((x - 0.008, y - 0.06, 1.492), (x + 0.008, y + 0.06, 1.51)))
    mensa = mensa - union(crosses)
    parts.append(mensa)
    return union(parts)


# ================================================================= reredos (trim)

def reredos():
    X0, X1 = 27.2, 27.6
    prof = poly([(-1.3, 0.45), (1.3, 0.45), (1.3, 1.55), (1.68, 1.85), (1.68, 4.4), (-1.68, 4.4), (-1.68, 1.85), (-1.3, 1.55)])
    body = ext_x(prof, X0, X1)
    cope = ext_x(rect_cs(-1.74, 4.4, 1.74, 4.52), X0 - 0.06, X1 + 0.06)
    cuts = []
    niches = [(0.0, 0.84, 2.45, 3.55, 4.1), (-1.05, 0.7, 2.45, 3.35, 3.9), (1.05, 0.7, 2.45, 3.35, 3.9)]
    for yc, w, sill, spr, apx in niches:
        cs = G.cusped_light(w, spr, apx, sill, cusp=0.2)
        cuts.append(niche_cut(cs, 0.58, (27.19, yc), (0, 1, 0), (-1, 0, 0)))
    # predella: blind quatrefoils
    for yc, r in ((0.0, 0.2), (-1.05, 0.2), (1.05, 0.2), (-0.53, 0.15), (0.53, 0.15), (-1.46, 0.12), (1.46, 0.12)):
        cuts.append(niche_cut(G.foil(r, 4, (0.0, 2.1)), 0.12, (27.2, yc), (0, 1, 0), (-1, 0, 0)))
    # panels on the upper face between the niches: tall blind lancets
    for yc in (-0.53, 0.53, -1.5, 1.5):
        cuts.append(niche_cut(G.arch(0.16, 3.2, 3.5, 2.55), 0.1, (27.2, yc), (0, 1, 0), (-1, 0, 0)))
    parts = [body - union(cuts), cope]
    # niche corbels (seat for saints) and shafts
    for yc, w, sill, spr, apx in niches:
        cor = Manifold.batch_hull([box((27.1, yc - w * 0.42, sill - 0.08), (27.22, yc + w * 0.42, sill)),
                                   box((27.14, yc - 0.1, sill - 0.38), (27.22, yc + 0.1, sill - 0.3))])
        parts.append(cor)
        for sg in (-1, 1):
            parts.append(cylinder_between((27.12, yc + sg * (w / 2 + 0.07), sill + 0.05), (27.12, yc + sg * (w / 2 + 0.07), spr + 0.1), 0.035, 0.035, 8))
    # crest: three crocketed gables, corner and divider pinnacles
    z = 4.52
    parts.append(G.gablet((27.2, 0.0), (-1, 0, 0), 1.2, z, 1.7, depth=0.22))
    for sg in (-1, 1):
        parts.append(G.gablet((27.2, sg * 1.05), (-1, 0, 0), 0.95, z, 1.0, depth=0.2))
    for sg in (-1, 1):
        parts.append(box((27.25, sg * 1.62 - 0.15, z), (27.55, sg * 1.62 + 0.15, z + 0.6)))
        parts.append(G.spirelet((27.4, sg * 1.62), z + 0.6, z + 1.9, 0.3, 0.02, sides=4, rot=45, crockets=2, crocket_size=0.11))
        parts.append(G.spirelet((27.4, sg * 0.56), z, z + 0.95, 0.2, 0.02, sides=4, rot=45, crockets=1, crocket_size=0.09))
    parts.append(G.spirelet((27.4, 0.0), z + 1.65, z + 2.35, 0.26, 0.02, sides=4, rot=45, crockets=2, crocket_size=0.1))
    parts.append(box((27.3, -0.13, z + 1.55), (27.5, 0.13, z + 1.67)))
    return union(parts), niches


# ================================================================= iron: stands, corona, chains

def candle_stand(x, y, z0, h=2.05):
    parts = []
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2
        foot = (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), z0)
        mid = (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z0 + 0.32)
        parts.append(tube([foot, (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), z0 + 0.1), mid, (x, y, z0 + 0.55)], 0.016, 5, nvec=(0, 0, 1)))
        parts.append(cone((foot[0], foot[1], z0 + 0.0), (foot[0] + 0.04 * math.cos(a), foot[1] + 0.04 * math.sin(a), z0 + 0.0), 0.02, 4)
                     if False else sphere(0.025, foot, 6))
    parts.append(cylinder_between((x, y, z0 + 0.5), (x, y, z0 + h), 0.018, 0.018, 8))
    for zz in (0.75, 1.15, 1.55):
        parts.append(sphere(0.045, (x, y, z0 + zz), 8))
    # drip pan with thorns, pricket
    zt = z0 + h
    parts.append(cylinder_between((x, y, zt), (x, y, zt + 0.02), 0.11, 0.11, 14))
    parts.append(cylinder_between((x, y, zt - 0.06), (x, y, zt), 0.03, 0.11, 14))
    parts.append(cone((x, y, zt + 0.02), (x, y, zt + 0.17), 0.012, 5))
    for k in range(8):
        a = TAU * k / 8
        parts.append(cone((x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), zt + 0.015),
                          (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), zt + 0.13), 0.012, 4))
    # thorny side arms with small cups
    for k in range(3):
        a = TAU * k / 3 + 0.5
        p0 = (x, y, z0 + 1.35)
        p1 = (x + 0.28 * math.cos(a), y + 0.28 * math.sin(a), z0 + 1.45)
        p2 = (x + 0.32 * math.cos(a), y + 0.32 * math.sin(a), z0 + 1.75)
        parts.append(tube([p0, (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), z0 + 1.34), p1, p2], 0.011, 5, nvec=(0, 0, 1)))
        parts.append(cylinder_between((p2[0], p2[1], p2[2]), (p2[0], p2[1], p2[2] + 0.03), 0.045, 0.045, 10))
        parts.append(cone((p2[0], p2[1], p2[2] + 0.03), (p2[0], p2[1], p2[2] + 0.14), 0.01, 4))
    wax = [cylinder_between((x, y, zt + 0.1), (x, y, zt + 0.52), 0.034, 0.03, 10)]
    for k in range(3):
        a = TAU * k / 3 + 0.5
        wax.append(cylinder_between((x + 0.32 * math.cos(a), y + 0.32 * math.sin(a), z0 + 1.8),
                                    (x + 0.32 * math.cos(a), y + 0.32 * math.sin(a), z0 + 2.05), 0.024, 0.021, 8))
    return union(parts), union(wax)


def link_template(wire=0.03, W=0.16, Lo=0.30):
    Rc = W / 2 - wire
    a = Lo - 2 * (Rc + wire)
    pts = []
    for k in range(7):
        t = math.pi * k / 6
        pts.append((Rc * math.cos(t), a / 2 + Rc * math.sin(t), 0.0))
    for k in range(7):
        t = math.pi + math.pi * k / 6
        pts.append((Rc * math.cos(t), -a / 2 + Rc * math.sin(t), 0.0))
    return tube(pts, wire, 5, nvec=(0, 0, 1), closed=True)


def chain_along(points, pitch=0.19, wire=0.03, W=0.16, Lo=0.30, ref=(0, 0, 1)):
    """Chain of alternately turned links along a polyline; returns (Manifold, list of link centres)."""
    P = np.asarray(points, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    n = max(2, int(cum[-1] / pitch))
    pitch2 = cum[-1] / n
    tmpl = link_template(wire, W, Lo)
    links, centres = [], []
    ref = np.asarray(ref, float)
    for i in range(n):
        s0 = i * pitch2
        s1 = s0 + pitch2 * 0.5
        c = np.array([np.interp(s1, cum, P[:, k]) for k in range(3)])
        ca = np.array([np.interp(max(s1 - 0.05, 0), cum, P[:, k]) for k in range(3)])
        cb = np.array([np.interp(min(s1 + 0.05, cum[-1]), cum, P[:, k]) for k in range(3)])
        t = cb - ca
        t /= np.linalg.norm(t)
        e1 = np.cross(t, ref)
        if np.linalg.norm(e1) < 1e-3:
            e1 = np.cross(t, [1.0, 0, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(t, e1)
        if i % 2 == 0:
            xw, nn = e1, e2
        else:
            xw, nn = e2, -e1
        links.append(tmpl.transform(frame(c, xw, t, nn)))
        centres.append(c)
    return union(links), centres


def catenary(p0, p1, sag, n=24):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    out = []
    for i in range(n + 1):
        f = i / n
        p = p0 * (1 - f) + p1 * f
        p[2] -= sag * 4 * f * (1 - f)
        out.append(p)
    return out


def anchor_lug(p, n_out, size=(0.2, 0.3), thick=0.035):
    """Iron lug plate flat on a wall/pier surface (touching, not penetrating) with an eye ring."""
    n = np.asarray(n_out, float)
    n /= np.linalg.norm(n)
    u = np.cross([0, 0, 1.0], n)
    u /= np.linalg.norm(u)
    plate = Manifold.cube((size[0], thick, size[1]), True).transform(frame(np.asarray(p) + n * thick / 2, u, n, np.array([0, 0, 1.0])))
    eye = torus(0.05, 0.016, np.asarray(p) + n * (thick + 0.0) + np.array([0, 0, -0.0]), u, 12, 5)
    eye = torus(0.05, 0.016, np.asarray(p) + n * (thick + 0.045), u, 12, 5)
    bolts = [cylinder_between(np.asarray(p) + n * thick + u * sx * 0.07 + np.array([0, 0, sz * 0.11]),
                              np.asarray(p) + n * (thick + 0.025) + u * sx * 0.07 + np.array([0, 0, sz * 0.11]), 0.022, 0.012, 6)
             for sx in (-1, 1) for sz in (-1, 1)]
    return union([plate, eye] + bolts)


def hook(p, z_dir=-1.0, r=0.03):
    p = np.asarray(p, float)
    pts = [p + [0, 0, 0.0], p + [0, 0, -0.1], p + [0.0, 0.07, -0.19], p + [0.0, 0.14, -0.2], p + [0.0, 0.19, -0.15], p + [0.0, 0.2, -0.08]]
    return tube(pts, r, 5, nvec=(1, 0, 0)) if False else tube([tuple(q) for q in pts], r, 5, nvec=(1.0, 0, 0))


def corona(cx, cy, z, R=0.95):
    """Hanging iron corona: crown ring with 12 prickets, thorns, spokes up to a hub, spiked pendant."""
    iron, wax = [], []
    band = CrossSection([[(R - 0.04, -0.03), (R + 0.04, -0.03), (R + 0.04, 0.03), (R - 0.04, 0.03)]]).revolve(28)
    iron.append(band.translate((cx, cy, z)))
    ring2 = CrossSection([[(0.46, -0.02), (0.52, -0.02), (0.52, 0.02), (0.46, 0.02)]]).revolve(20)
    iron.append(ring2.translate((cx, cy, z + 0.62)))
    hub_z = z + 1.35
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        iron.append(cylinder_between((px, py, z + 0.03), (px, py, z + 0.07), 0.055, 0.075, 12))
        iron.append(cylinder_between((px, py, z + 0.07), (px, py, z + 0.085), 0.09, 0.09, 12))
        iron.append(cone((px, py, z + 0.085), (px, py, z + 0.2), 0.012, 5))
        wax.append(cylinder_between((px, py, z + 0.12), (px, py, z + 0.36), 0.028, 0.025, 8))
        a2 = TAU * k / 12
        qx, qy = cx + (R + 0.04) * math.cos(a2), cy + (R + 0.04) * math.sin(a2)
        iron.append(cone((qx, qy, z), (qx + 0.16 * math.cos(a2), qy + 0.16 * math.sin(a2), z + 0.1), 0.02, 5))
        iron.append(cone((qx, qy, z - 0.03), (qx + 0.02 * math.cos(a2), qy + 0.02 * math.sin(a2), z - 0.3), 0.022, 5))
    for k in range(6):
        a = TAU * k / 6
        pts = []
        for i in range(9):
            f = i / 8
            r_ = R * (1 - f) ** 1.6 + 0.07 * f
            zz = z + (hub_z - z) * (math.sin(f * math.pi / 2))
            pts.append((cx + r_ * math.cos(a), cy + r_ * math.sin(a), zz))
        iron.append(tube(pts, 0.017, 5, nvec=(-math.sin(a), math.cos(a), 0)))
        # crocket-like thorns on the spoke
        for f in (0.35, 0.65):
            r_ = R * (1 - f) ** 1.6 + 0.07 * f
            zz = z + (hub_z - z) * math.sin(f * math.pi / 2)
            iron.append(cone((cx + r_ * math.cos(a), cy + r_ * math.sin(a), zz),
                             (cx + (r_ + 0.1) * math.cos(a), cy + (r_ + 0.1) * math.sin(a), zz + 0.12), 0.014, 4))
    for k in range(2):
        a = math.pi * k / 2
        iron.append(cylinder_between((cx - R * math.cos(a), cy - R * math.sin(a), z - 0.03), (cx + R * math.cos(a), cy + R * math.sin(a), z - 0.03), 0.014, 0.014, 6))
    iron.append(sphere(0.09, (cx, cy, z - 0.03), 10))
    iron.append(cone((cx, cy, z - 0.08), (cx, cy, z - 0.75), 0.075, 8))
    iron.append(sphere(0.07, (cx, cy, hub_z), 10))
    iron.append(cone((cx, cy, hub_z + 0.05), (cx, cy, hub_z + 0.32), 0.05, 8))
    iron.append(torus(0.075, 0.02, (cx, cy, hub_z + 0.36), (1, 0, 0), 14, 5))
    return union(iron), union(wax), hub_z + 0.36


# ================================================================= gates + screens

def _gate_leaf_local(width, height=3.35, scroll=True):
    """Gate leaf in local coords: X from hinge (0) to free edge, Y thickness, Z up."""
    t = 0.022
    parts = []
    parts.append(box((0, -t, 0.08), (0.055, t, height)))
    parts.append(box((width - 0.055, -t, 0.08), (width, t, height)))
    for z0, z1 in ((0.14, 0.2), (2.28, 2.34), (height - 0.06, height)):
        parts.append(box((0, -t, z0), (width, t, z1)))
    nb = int((width - 0.2) / 0.118)
    for i in range(nb + 1):
        x = 0.1 + (width - 0.2) * i / nb
        tall = (i % 2 == 0)
        ztop = height + (0.2 if tall else 0.08)
        parts.append(cylinder_between((x, 0, 0.14), (x, 0, ztop), 0.011, 0.011, 6))
        parts.append(cone((x, 0, ztop - 0.01), (x, 0, ztop + 0.16), 0.026, 5))
        parts.append(cylinder_between((x, 0, ztop - 0.04), (x, 0, ztop - 0.02), 0.02, 0.02, 6))
    # scroll panel between the mid rail and the top rail
    cell = (width - 0.12) / 4
    for c in range(4):
        xc = 0.06 + cell * (c + 0.5)
        for sg in (-1, 1):
            pts = spiral_pts((xc, 2.34), (0.0, 1.0), -sg, 0.17, n=9)
            pts = [(xc + (p[0] - xc) * sg * -1 * -1 if False else xc + sg * (p[0] - xc) * -1, p[1]) for p in pts]
            parts.append(tube([(p[0], 0.0, p[1]) for p in pts], 0.011, 5, nvec=(0, 1, 0)))
    # thorns up the stiles
    for z in np.arange(0.5, height - 0.1, 0.42):
        parts.append(cone((0.0, -t, z), (0.0, -t - 0.09, z + 0.05), 0.014, 4))
        parts.append(cone((0.0, t, z), (0.0, t + 0.09, z + 0.05), 0.014, 4))
        parts.append(cone((width, -t, z + 0.2), (width, -t - 0.09, z + 0.25), 0.014, 4))
        parts.append(cone((width, t, z + 0.2), (width, t + 0.09, z + 0.25), 0.014, 4))
    # lock box and drop handle on the closing stile
    parts.append(box((width - 0.14, -0.04, 1.25), (width - 0.02, 0.04, 1.5)))
    parts.append(torus(0.05, 0.01, (width - 0.08, 0.05, 1.2), (0, 1, 0), 12, 5))
    return union(parts)


def gate_pair(y_in, y_out, ajar_deg, ajar_leaf, x=24.0, hinge_out=True, height=3.35):
    """Iron screen with a pair of gates between y_in (pier side) and y_out (wall side). Returns (fixed, [leaf A, leaf B])."""
    sgn = 1.0 if y_out > y_in else -1.0       # direction from the pier toward the wall
    post_w = 0.16
    span = abs(y_out - y_in)
    lw = (span - 2 * post_w - 0.03) / 2
    fixed = []
    # posts (square, with cap, finial spike and thorny collar)
    for yy in (y_in + sgn * post_w / 2, y_out - sgn * post_w / 2):
        fixed.append(box((x - 0.08, yy - 0.08, 0), (x + 0.08, yy + 0.08, 3.75)))
        fixed.append(box((x - 0.105, yy - 0.105, 3.75), (x + 0.105, yy + 0.105, 3.83)))
        fixed.append(cone((x, yy, 3.83), (x, yy, 4.55), 0.075, 4))
        fixed.append(sphere(0.06, (x, yy, 3.9), 8))
        for k in range(4):
            a = TAU * k / 4 + math.pi / 4
            fixed.append(cone((x + 0.08 * math.cos(a), yy + 0.08 * math.sin(a), 3.7), (x + 0.2 * math.cos(a), yy + 0.2 * math.sin(a), 3.85), 0.025, 4))
        fixed.append(box((x - 0.115, yy - 0.115, 0), (x + 0.115, yy + 0.115, 0.14)))
    # overthrow: pointed arch with bars and spiked cresting
    yc = (y_in + y_out) / 2
    wspan = span - 2 * post_w
    arch_pts = G.arch_points(wspan - 0.04, 3.75, 4.95, None, 14)
    right = [(u, v) for u, v in arch_pts]
    path = [(x, yc + u, v) for u, v in right]
    fixed.append(tube(path, 0.022, 6, nvec=(1, 0, 0)))
    fixed.append(box((x - 0.022, yc - wspan / 2, 3.75), (x + 0.022, yc + wspan / 2, 3.81)))
    nb = int(wspan / 0.15)
    for i in range(nb + 1):
        u = -wspan / 2 + 0.07 + (wspan - 0.14) * i / nb
        hw = G.arch_points  # noqa
        # height of the arch at lateral u
        a = (wspan - 0.04) / 2
        rise = 4.95 - 3.75
        Rr = (a * a + rise * rise) / (2 * a)
        cx0 = a - Rr
        zz = 3.75 + math.sqrt(max(Rr * Rr - (abs(u) - cx0) ** 2, 0.0)) if abs(u) > a * 0.0 else 4.95
        zz = max(zz - 0.03, 3.9)
        fixed.append(cylinder_between((x, yc + u, 3.78), (x, yc + u, zz), 0.01, 0.01, 6))
    for i in range(0, len(path) - 1, 1):
        px, py, pz = path[i]
        if abs(py - yc) < 0.05:
            continue
        # spikes normal to the arch
        nx = np.array([py - yc, pz - 3.75 + 0.0])
    for j in range(12):
        f = (j + 0.5) / 12
        k = int(f * (len(path) - 1))
        px, py, pz = path[k]
        # outward normal (approx radial from the centre of curvature)
        vy, vz = (py - yc), (pz - 3.0)
        l = math.hypot(vy, vz)
        fixed.append(cone((px, py, pz), (px, py + 0.2 * vy / l, pz + 0.2 * vz / l), 0.022, 4))
    fixed.append(cone((x, yc, 4.95), (x, yc, 5.75), 0.05, 6))
    fixed.append(torus(0.1, 0.014, (x, yc, 5.1), (1, 0, 0), 14, 5))
    fixed.append(sphere(0.045, (x, yc, 5.0), 8))
    # gate leaves
    leaves = []
    leaf_local = _gate_leaf_local(lw, height)
    for name, hy, sgn_leaf in (("N" if y_out > y_in else "S", None, None),):
        pass
    for idx in range(2):
        # leaf 0 hinged at the pier-side post, leaf 1 at the wall-side post
        if idx == 0:
            hy = y_in + sgn * post_w
            a_dir = np.array([0.0, sgn, 0.0])
        else:
            hy = y_out - sgn * post_w
            a_dir = np.array([0.0, -sgn, 0.0])
        t_dir = np.cross([0, 0, 1.0], a_dir)       # so that a x t = z
        t_dir = -t_dir if False else t_dir
        # make (a, t, z) right-handed: a x t = z  => t = z x a
        t_dir = np.cross([0, 0, 1.0], a_dir)
        m = leaf_local.transform(frame((x, hy, 0), a_dir, t_dir, (0, 0, 1)))
        if idx == ajar_leaf:
            # swing toward +x (the ambulatory) about the hinge
            ang = math.degrees(math.atan2(a_dir[1], a_dir[0]))     # current heading
            target = 0.0                                          # +x
            # rotate so the heading moves toward +x by ajar_deg
            sgn_rot = 1.0 if a_dir[1] < 0 else -1.0
            m = m.translate((-x, -hy, 0)).rotate((0, 0, sgn_rot * ajar_deg)).translate((x, hy, 0))
        leaves.append(m)
    return union(fixed), leaves
