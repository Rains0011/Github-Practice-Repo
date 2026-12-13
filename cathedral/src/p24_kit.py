"""P24 helper kit: low-level solids for procedural sculpture stand-ins (unit space: x forward, y left, z up)."""
import math
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection
from geom import cylinder_between, union, box

SEGF = [1.0]

def sg(n):
    return max(4, int(round(n * SEGF[0])))

def ell(c, r, rot=None, seg=8):
    m = Manifold.sphere(1.0, sg(seg)).scale(tuple(r))
    if rot is not None:
        m = m.rotate(tuple(rot))
    return m.translate(tuple(c))

def ball(c, r, seg=6):
    return Manifold.sphere(r, sg(seg)).translate(tuple(c))

def hullof(items):
    return Manifold.batch_hull(list(items))

def limb(p0, p1, r0, r1, seg=6):
    return hullof([ball(p0, r0, seg), ball(p1, r1, seg)])

def cone(p0, p1, r0, r1=0.0, seg=6):
    return cylinder_between(p0, p1, r0, r1, sg(seg))

def cube(c, size, rot=None):
    m = Manifold.cube(tuple(size), True)
    if rot is not None:
        m = m.rotate(tuple(rot))
    return m.translate(tuple(c))

def pivot_rot(m, pivot, rot):
    return m.translate(tuple(-np.asarray(pivot))).rotate(tuple(rot)).translate(tuple(pivot))

def plate(points, r=0.012, seg=6):
    return hullof([ball(p, r, seg) for p in points])

def loft(rings):
    """Closed solid from a stack of equal-length CCW (seen from +z) rings of 3D points."""
    rings = [np.asarray(r, float) for r in rings]
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    cb = rings[0].mean(0); ct = rings[-1].mean(0)
    verts += [cb, ct]
    ib, it = len(verts) - 2, len(verts) - 1
    f = []
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j; b = i * n + (j + 1) % n
            a2 = a + n; b2 = b + n
            f += [(a, b, b2), (a, b2, a2)]
    for j in range(n):
        a = j; b = (j + 1) % n
        f.append((ib, b, a))
        o = (len(rings) - 1) * n
        f.append((it, o + a, o + b))
    mesh = Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=np.asarray(f, np.uint32))
    return Manifold(mesh)

def robe(zs, rx, ry, fold, k=7, phase=0.0, n=28, cx=None, twist=0.0):
    """Robe loft with vertical drapery folds. zs/rx/ry/fold are per-ring lists."""
    rings = []
    for i, z in enumerate(zs):
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        w = 1.0 + fold[i] * np.cos(k * (th + twist * i) + phase) + 0.5 * fold[i] * np.cos(2.3 * k * th + 1.3 * phase)
        x = rx[i] * w * np.cos(th) + (cx[i] if cx else 0.0)
        y = ry[i] * w * np.sin(th)
        rings.append(np.c_[x, y, np.full(n, z)])
    return loft(rings)

def mirror_y(m):
    return m.mirror((0, 1, 0))
