"""Shared helpers for step 9/10 (P02 west tower bases, P05 west facade centre). Own file of the P02/P05 builder."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402
from p1516_kit import cut_slab, relief_slab, corbel, shaft_cluster, unit, U_of, hcourse  # noqa: E402,F401
from p08_nave_walls import arch_roll, splay_cutter, round_prof, segments  # noqa: E402,F401

Z = np.array([0.0, 0.0, 1.0])
TAU = 2 * math.pi


def tag(m):
    print(m, flush=True)


class Face:
    """A vertical wall face: pt = (x, y) on the face at u=0, n = outward horizontal normal, u = cross(Z, n)."""

    def __init__(self, pt, n):
        self.pt = (float(pt[0]), float(pt[1]))
        n = unit([n[0], n[1], 0.0])
        self.n = n
        self.u = np.array(U_of(n))

    def at(self, u, z=0.0, off=0.0):
        p = np.array([self.pt[0], self.pt[1], z]) + self.u * u + self.n * off
        return p

    def cut(self, cs, depth, du=0.0):
        return cut_slab(cs.translate((du, 0.0)) if du else cs, self.pt, self.n, tuple(self.u), depth)

    def relief(self, cs, proj, du=0.0, emb=0.08):
        return relief_slab(cs.translate((du, 0.0)) if du else cs, self.pt, self.n, tuple(self.u), proj, emb)

    def course(self, u0, u1, z, prof=None, off=0.0):
        if u1 - u0 < 0.05:
            return None
        return hcourse(self.at(u0, z, off), self.at(u1, z, off), self.n, prof)

    def corbels(self, u0, u1, z_top, pitch=0.6, w=0.24, proj=0.22, h=0.55, skip=()):
        k = int((u1 - u0) // pitch)
        if k < 1:
            return []
        s0 = u0 + ((u1 - u0) - (k - 1) * pitch) / 2
        out = []
        for i in range(k):
            uu = s0 + i * pitch
            if any(a - 0.12 < uu < b + 0.12 for a, b in skip):
                continue
            out.append(corbel(self.at(uu, z_top), self.n, w=w, proj=proj, h=h, z_top=z_top))
        return out

    def roll(self, w, spring, apex, off, r, sill=None, uc=0.0):
        return arch_roll(self.pt[0] + self.u[0] * uc, self.pt[1] + self.u[1] * uc, self.n, w, spring, apex, off, r, sill=sill)

    def hood(self, w, spring, apex, uc=0.0, gap=0.08, profile=G.PROFILE_DRIP, label_len=0.35):
        o = self.at(uc)
        return G.hood_mould(w, spring, apex, (o[0], o[1]), tuple(self.u), tuple(self.n), 0.0, profile=profile, gap=gap,
                            label_len=label_len)


# ------------------------------------------------------------------ blind lancet panels

def lancet_cutters(face, uc, w, z0, z1, depth=0.11, sub_depth=0.24, rise=0.95):
    """Blind two-light lancet: shallow outer recess, deeper sub-lights and a foil in the head (cutters)."""
    spring = z1 - w * rise
    out = [face.cut(G.arch(w, spring, z1, z0), depth, uc)]
    sw = (w - 0.2) / 2
    if sw < 0.12:
        return out
    ssp = spring - 0.25
    sap = ssp + sw * 0.95
    for s in (-1, 1):
        out.append(face.cut(G.arch(sw, ssp, sap, z0 + 0.22), sub_depth, uc + s * (sw / 2 + 0.03)))
    rr = min(w * 0.2, (z1 - sap) * 0.4)
    if rr > 0.07:
        zc = (sap + z1) / 2 + 0.01
        out.append(face.cut(G.foil(rr, 4 if w > 0.75 else 3, (0.0, zc), 0.45, 0.0, 14), sub_depth, uc))
    return out


def panel_field(face, ucs, rows, w, excl=(), depth=0.11, min_h=3.0, rise=0.95):
    """Lancet panels at columns ucs, rows [(z0, z1)]. excl: rectangles (ua, ub, za, zb) in face (u, z)."""
    out = []
    for z0, z1 in rows:
        for uc in ucs:
            a, b = uc - w / 2 - 0.05, uc + w / 2 + 0.05
            zz0, zz1 = z0, z1
            ok = True
            for ua, ub, za, zb in excl:
                if b > ua and a < ub and zz1 > za and zz0 < zb:
                    # try the part above the exclusion, then below it
                    if zz1 - (zb + 0.35) >= min_h and zz0 < zb:
                        zz0 = zb + 0.35
                    elif za - 0.35 - zz0 >= min_h and zz1 > za:
                        zz1 = za - 0.35
                    else:
                        ok = False
                        break
            if ok and zz1 - zz0 >= min_h * 0.8:
                out += lancet_cutters(face, uc, w, zz0, zz1, depth, depth + 0.13, rise)
    return out


def columns(u0, u1, pitch=1.0):
    """Centres of equal columns of pitch ~`pitch` filling [u0, u1]."""
    k = max(1, int(round((u1 - u0) / pitch)))
    p = (u1 - u0) / k
    return [u0 + p * (i + 0.5) for i in range(k)], p


def pierced_strip(p_a, p_b, thick, z0, z1, n, pitch=0.62, r=0.19, solid=(), margin=0.3):
    """Parapet strip between plan points p_a..p_b (centre line), thick across, with foil piercings through.
    n = outward normal (unit). Returns solid."""
    p_a = np.array(p_a[:2], float)
    p_b = np.array(p_b[:2], float)
    L = float(np.linalg.norm(p_b - p_a))
    t = (p_b - p_a) / L
    n2 = np.array(n[:2], float)
    c0 = (p_a + p_b) / 2
    # body as extruded rectangle
    cs = CrossSection([[(-L / 2, -thick / 2), (L / 2, -thick / 2), (L / 2, thick / 2), (-L / 2, thick / 2)]])
    # local frame: x along t, y along n2
    M = np.array([[t[0], n2[0], 0, c0[0]], [t[1], n2[1], 0, c0[1]], [0, 0, 1, z0]], float)
    body = cs.extrude(z1 - z0).transform(M)
    k = int((L - 2 * margin) // pitch)
    zc = (z0 + z1) / 2 + 0.02
    cut = []
    foil = G.foil(r, 4, (0.0, 0.0), 0.42, 0.0, 12)
    base = foil.extrude(thick + 0.2).translate((0, 0, -(thick + 0.2) / 2))   # along z
    for i in range(k):
        s = -L / 2 + margin + (L - 2 * margin - (k - 1) * pitch) / 2 + i * pitch
        if any(abs(s - a) < h for a, h in solid):
            continue
        # rotate so extrusion axis (z) lies along n2: map local (x,y,z) -> (t, z, n2)
        Mf = np.array([[t[0], 0, n2[0], c0[0] + t[0] * s], [t[1], 0, n2[1], c0[1] + t[1] * s], [0, 1, 0, zc]], float)
        cut.append(base.transform(Mf))
    return body - union(cut) if cut else body


def prism_hull(rect0, z0, rect1, z1):
    """Hull between two plan rectangles (x0, y0, x1, y1) at heights z0, z1 (weathering wedge)."""
    a = box((rect0[0], rect0[1], z0), (rect0[2], rect0[3], z0 + 0.002))
    b = box((rect1[0], rect1[1], z1 - 0.002), (rect1[2], rect1[3], z1))
    return Manifold.batch_hull([a, b])


class Prober:
    def __init__(self, m):
        self.t = to_trimesh(m)

    def hit(self, o, d):
        loc, _, _ = self.t.ray.intersects_location([o], [d])
        if len(loc) == 0:
            return None
        return float(np.linalg.norm(loc - np.asarray(o), axis=1).min())

    def many_down(self, pts, z_from):
        """Highest hit z for downward rays at each (x, y) (None if no hit)."""
        o = np.array([[x, y, z_from] for x, y in pts], float)
        d = np.tile([0.0, 0.0, -1.0], (len(o), 1))
        loc, ir, _ = self.t.ray.intersects_location(o, d)
        best = {}
        for p, i in zip(loc, ir):
            best[i] = max(best.get(i, -1e9), p[2])
        return [best.get(i) for i in range(len(o))]


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


def mirror_sockets(socks, a="_N_", b="_S_"):
    out = []
    for s in socks:
        t = dict(s)
        t["name"] = s["name"].replace(a, b)
        t["pos"] = [s["pos"][0], -s["pos"][1], s["pos"][2]]
        t["facing"] = [s["facing"][0], -s["facing"][1], 0.0]
        out.append(t)
    return out


def glb_trimeshes(path):
    import trimesh
    if not os.path.exists(path):
        return None
    sc = trimesh.load(path)
    out = []
    for g in sc.geometry.values():
        t = g.copy()
        t.merge_vertices(merge_tex=True, merge_norm=True)
        out.append(t)
    return out


def portal_orders(face, uc, w, spring, apex, steps, depth_total, roll_r=0.075, jamb_z0=0.35, hood=True,
                  min_depth=0.5):
    """Splayed portal: through opening w (narrowest) + stepped archivolt orders widening outward.

    steps: per-side width step of each order (len = number of orders). Order k recess is sunk D_k from the face
    (deepest = innermost). Returns dict(cuts=[...], trim=[...], widths=[W0..Wn], depths=[D1..Dn], apexes=[...])."""
    n_o = len(steps)
    cuts, trim = [], []
    W = [w]
    for s in steps:
        W.append(W[-1] + 2 * s)
    ap = [spring + (apex - spring) * Wk / w for Wk in W]
    D = [depth_total - (depth_total - min_depth) * (k / max(1, n_o - 1)) for k in range(n_o)]   # inner deepest
    D = [max(min_depth, depth_total - (depth_total - min_depth) * 0.0 - (depth_total - min_depth) * k / max(1, n_o - 1)) for k in range(n_o)]
    D = [d * 0.97 for d in D]
    cuts.append(face.cut(G.arch(w, spring, apex, 0.0), depth_total + 0.15, uc))
    for k in range(1, n_o + 1):
        cuts.append(face.cut(G.arch(W[k], spring, ap[k], 0.0), D[k - 1], uc))
    for k in range(1, n_o + 1):
        wc = W[k - 1] + steps[k - 1]
        apc = spring + (apex - spring) * wc / w
        trim.append(face.roll(wc, spring, apc, -D[k - 1] + roll_r * 0.45, roll_r, sill=jamb_z0, uc=uc))
    if hood:
        trim.append(face.hood(W[-1], spring, ap[-1], uc, gap=0.1))
    return dict(cuts=cuts, trim=trim, widths=W, depths=D, apexes=ap)
