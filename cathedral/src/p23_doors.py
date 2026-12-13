"""P23 doors: oak plank leaves with V-grooves, strap hinges with thorned C-scrolls, studs, grotesque ring pulls.

Everything is built in door-local coordinates (s lateral, z up, d depth along the outward normal), then placed with lframe().
"""
import math

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

import gothic as G
from geom import box, cylinder_between, frame, union
from p23_kit import cone, escutcheon, poly, prism_sz, rect_cs, spiral_pts, sphere, tube

CLR = 0.012          # gap between a closed leaf and the reveal


def lframe(c, n):
    """Door-local (s, z, d) -> world 3x4 matrix. u = z x n so that u x z = n (right handed)."""
    n = np.asarray(n, float)
    u = np.array([-n[1], n[0], 0.0])
    return frame((c[0], c[1], 0.0), u, (0, 0, 1), (n[0], n[1], 0.0))


def swing(m, ps, pd, deg):
    """Rotate a door-local solid about the vertical axis through (s=ps, d=pd) by deg."""
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    M = np.array([[c, 0, s_, ps - ps * c - pd * s_],
                  [0, 1, 0, 0],
                  [-s_, 0, c, pd + ps * s_ - pd * c]], float)
    return m.transform(M)


def arch_hw(w, spring, apex, z):
    """Half width of the pointed arch opening at height z (0 above the apex)."""
    a = w / 2.0
    if z <= spring:
        return a
    rise = apex - spring
    R = (a * a + rise * rise) / (2 * a)
    cx = a - R
    h = z - spring
    if h >= rise:
        return 0.0
    return cx + math.sqrt(max(R * R - h * h, 0.0))


# ------------------------------------------------------------------ iron

def strap(s_h, s_end, zc, w0, w1, d1, thick=0.026, scrolls=2):
    """Strap hinge from the hinge edge s_h toward s_end: eye end, taper, leaf-shaped tip, C-scrolls, thorns, studs."""
    sg = 1.0 if s_end > s_h else -1.0
    L = abs(s_end - s_h)
    A = [(0.0, 0.55 * w0), (0.2, 0.5 * w0), (max(L - 0.34, 0.25), 0.5 * w1), (max(L - 0.22, 0.3), 0.95 * w1), (L, 0.0)]
    outline = A + [(t, -k) for t, k in reversed(A[:-1])]
    pts = [(s_h + sg * t, zc + k) for t, k in outline]
    parts = [prism_sz(poly(pts), d1, d1 + thick)]
    ds = d1 + thick * 0.5
    parts.append(cylinder_between((s_h + sg * 0.045, zc - 0.58 * w0, ds), (s_h + sg * 0.045, zc + 0.58 * w0, ds), 0.032, 0.032, 6))
    for i in range(scrolls):
        up = (i % 2 == 0)
        t0 = L * (0.36 + 0.28 * (i // 2 + (i % 2) * 0.5))
        vy = 1.0 if up else -1.0
        base = (s_h + sg * t0, zc + vy * 0.45 * w1)
        toward_tip = (i // 2) % 2 == 0
        turn = -sg * vy * (1 if toward_tip else -1)
        pts2 = spiral_pts(base, (0.0, vy), turn, 0.15 + 0.03 * (w0 > 0.19), n=10)
        parts.append(tube([(p[0], p[1], ds + 0.004) for p in pts2], 0.0105, 5))
    # tip: a pair of out-curling horns
    for vy in (1.0, -1.0):
        base = (s_h + sg * (L - 0.2), zc + vy * 0.5 * w1)
        pts2 = spiral_pts(base, (0.5 * sg, vy), -sg * vy * -1.0, 0.1, n=8)
        parts.append(tube([(p[0], p[1], ds + 0.004) for p in pts2], 0.0095, 5))
    n_t = max(2, int(L / 0.45))
    for j in range(n_t):
        t = 0.3 + (L - 0.75) * j / max(n_t - 1, 1)
        side = 1 if j % 2 == 0 else -1
        p = (s_h + sg * t, zc + side * 0.5 * w1 * 0.8, ds)
        q = (p[0] + sg * 0.012, p[1] + side * 0.11, ds + 0.012)
        parts.append(cone(p, q, 0.017, 5))
    for j in range(6):
        t = 0.16 + 0.3 * j
        if t > L - 0.45:
            break
        parts.append(cylinder_between((s_h + sg * t, zc, d1 + thick - 0.004), (s_h + sg * t, zc, d1 + thick + 0.03), 0.025, 0.01, 6))
    return union(parts)


# ------------------------------------------------------------------ wood

def groove_cutters(s_lo, s_hi, d1, plank=0.21, gd=0.022, gw=0.016):
    n = max(2, int(round((s_hi - s_lo) / plank)))
    cuts = []
    for k in range(1, n):
        s = s_lo + (s_hi - s_lo) * k / n
        tri = poly([(s - gw, -d1 - 0.002), (s + gw, -d1 - 0.002), (s, -d1 + gd)])      # section in (s, -d)
        m = tri.extrude(14.0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float))
        cuts.append(m.translate((0, -1.0, 0)))
    return union(cuts)


def leaf_wood(prof, d0, d1, back=0.045, plank=0.21):
    b = prof.bounds()
    s_lo, zmin, s_hi, zmax = b
    slab = prism_sz(prof, d0, d1) - groove_cutters(s_lo, s_hi, d1, plank)
    inner = prof.offset(-0.03, JoinType.Miter)
    parts = [slab]
    zs = [zmin + 0.5, zmin + (zmax - zmin) * 0.52, zmax - 0.55]
    for zc in zs:
        band = rect_cs(s_lo - 1, zc - 0.07, s_hi + 1, zc + 0.07)
        parts.append(prism_sz(inner ^ band, d0 - back, d0 + 0.002))
    pts = [(s_lo + 0.08, zs[0] - 0.07), (s_lo + 0.2, zs[0] - 0.07), (s_hi - 0.08, zs[-1] + 0.07), (s_hi - 0.2, zs[-1] + 0.07)]
    parts.append(prism_sz(poly(pts) ^ inner, d0 - back, d0 + 0.002))
    return union(parts)


# ------------------------------------------------------------------ whole doorways

def build_door(op, kind, ajar=None):
    """Return dict(leaves=[...]) with door-local solids per leaf and the world matrix.

    op: opening registry entry. ajar: None or {'A': deg, 'B': deg} (A hinged at -s, B at +s; angles swing inward).
    """
    c, n = op["center"], op["normal"]
    w, spring, apex = op["width"], op["spring"], op["apex"]
    if kind == "main":
        d0, d1 = -0.38, -0.24
        top = 4.3 - CLR
        specs = [dict(name="A", prof=rect_cs(-2.5 + CLR, CLR, -0.3 - CLR, top), hinge="lo"),
                 dict(name="B", prof=rect_cs(0.3 + CLR, CLR, 2.5 - CLR, top), hinge="hi")]
        strap_z = [0.62, 2.1, 3.55]
        sw = (0.22, 0.105)
        ring = (1.25, 1.2)
    elif kind == "side":
        d0, d1 = -0.85, -0.70
        full = G.arch(w, spring, apex, 0.0).offset(-CLR, JoinType.Miter)
        specs = [dict(name="A", prof=full ^ rect_cs(-w, -1, -0.006, apex + 1), hinge="lo"),
                 dict(name="B", prof=full ^ rect_cs(0.006, -1, w, apex + 1), hinge="hi")]
        strap_z = [0.9, 2.6, 4.3, 5.9]
        sw = (0.17, 0.085)
        ring = (1.35, 1.0)
    else:  # transept
        d0, d1 = -0.45, -0.33
        full = G.arch(w, spring, apex, 0.0).offset(-CLR, JoinType.Miter)
        specs = [dict(name="A", prof=full ^ rect_cs(-w, -1, -0.006, apex + 1), hinge="lo"),
                 dict(name="B", prof=full ^ rect_cs(0.006, -1, w, apex + 1), hinge="hi")]
        strap_z = [0.9, 2.8, 4.7, 6.6]
        sw = (0.19, 0.095)
        ring = (1.4, 1.0)

    leaves = []
    for sp in specs:
        prof = sp["prof"]
        outer = prof
        b = prof.bounds()
        s_lo, s_hi = b[0], b[2]
        hinge_s = s_lo if sp["hinge"] == "lo" else s_hi
        free_s = s_hi if sp["hinge"] == "lo" else s_lo
        sg = 1.0 if sp["hinge"] == "lo" else -1.0         # direction from hinge toward the free edge
        wicket = None
        wood_parts, iron_parts = [], []
        hole = None
        if kind == "main":
            prof = prof - rect_cs(-0.43, -1, 0.43, 0.5 + CLR)      # trumeau plinth notch
        if kind == "main" and sp["name"] == "B":
            hole = G.arch(0.9, 1.5, 1.98, 0.25).translate((1.25, 0))
            prof = prof - hole
            wk = hole.offset(-CLR, JoinType.Miter)
            wicket = wk
        wood = leaf_wood(prof, d0, d1, plank=0.26 if kind == "main" else 0.21)
        wood_parts.append(wood)
        if wicket is not None:
            wood_parts.append(leaf_wood(wicket, d0 + 0.02, d1 - 0.02, back=0.035, plank=0.2))
            ring_o = hole.offset(0.05, JoinType.Round) - hole
            iron_parts.append(prism_sz(ring_o, d1, d1 + 0.02))
            wb = wicket.bounds()
            for zc in (0.55, 1.5):
                iron_parts.append(strap(wb[2], wb[0] + 0.12, zc, 0.12, 0.07, d1 + 0.0, thick=0.02, scrolls=1))
            iron_parts.append(escutcheon(wb[0] + 0.2, 1.05, d1 + 0.02, 0.75))
            for k in range(7):
                ang = math.pi * k / 6
                pass
        # strap hinges across the full leaf
        for zc in strap_z:
            if zc + sw[0] > b[3] - 0.15:
                continue
            hw = arch_hw(w, spring, apex, zc) if kind != "main" else None
            if kind == "main":
                s_start, s_stop = hinge_s, free_s - sg * 0.1
            else:
                s_start = (-hw + CLR) if sp["hinge"] == "lo" else (hw - CLR)
                s_stop = free_s - sg * 0.1
            # the wicket leaf skips straps that would cross the hole
            if hole is not None:
                hb = hole.bounds()
                if hb[1] - 0.2 < zc < hb[3] + 0.15:
                    s_stop = hb[2] + 0.1 if sp["hinge"] == "hi" else s_stop
                    if abs(s_stop - s_start) < 0.35:
                        continue
            if abs(s_stop - s_start) < 0.4:
                continue
            iron_parts.append(strap(s_start, s_stop, zc, sw[0], sw[1], d1, scrolls=2 if kind == 'main' else 1))
        # ring pull + escutcheon near the free edge
        s_e = free_s - sg * (0.34 if kind != "main" else 0.3 if sp["name"] == "A" else 0.52)
        if kind == "main" and sp["name"] == "B":
            s_e = 0.55
        iron_parts.append(escutcheon(s_e, ring[0], d1 + 0.026 * 0, 1.0 if kind != "main" else 1.25))
        wood_all = union(wood_parts)
        iron_all = union(iron_parts)
        pivot = (hinge_s + (0.06 if sp['hinge'] == 'lo' else -0.06), d0 - 0.06)
        ang = 0.0
        if ajar and sp["name"] in ajar:
            ang = ajar[sp["name"]] * (1.0 if sp["hinge"] == "lo" else -1.0)
        if ang:
            wood_all = swing(wood_all, pivot[0], pivot[1], ang)
            iron_all = swing(iron_all, pivot[0], pivot[1], ang)
        leaves.append(dict(name=sp["name"], wood=wood_all, iron=iron_all, outer=outer, hinge=sp["hinge"], pivot=pivot, ang=ang))
    hole = rect_cs(-2.5, 0.0, 2.5, 4.3) if kind == "main" else G.arch(w, spring, apex, 0.0)
    return dict(leaves=leaves, d0=d0, d1=d1, M=lframe(c, n), kind=kind, hole=hole)
