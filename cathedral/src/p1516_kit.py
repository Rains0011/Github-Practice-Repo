"""Local helpers shared by the step-6 scripts (P15 transept side walls, P16 transept end façades)."""
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import box, cylinder_between, to_trimesh, union  # noqa: E402

TAU = 2 * math.pi


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def cut_slab(cs, face_pt, n, u, depth, over=0.3):
    """Recess cutter: (u, v=z) shape sunk `depth` into a wall whose outside face passes through face_pt."""
    n = unit(n)
    c = np.array([face_pt[0], face_pt[1], 0.0]) + n * ((over - depth) / 2)
    return G.place(cs, depth + over, tuple(c), u, n)


def relief_slab(cs, face_pt, n, u, proj, emb=0.06):
    """Raised solid standing `proj` proud of the face (embedded `emb` into it)."""
    n = unit(n)
    c = np.array([face_pt[0], face_pt[1], 0.0]) + n * ((proj - emb) / 2)
    return G.place(cs, proj + emb, tuple(c), u, n)


def corbel(p, n, w=0.22, proj=0.3, h=0.3, z_top=None):
    """Wedge corbel hanging from point p (on the wall face) outward along n."""
    n = unit(n)
    t = np.array([-n[1], n[0], 0.0])
    zt = p[2] if z_top is None else z_top
    top = G.place(CrossSection([[(-w / 2, zt - 0.02), (w / 2, zt - 0.02), (w / 2, zt), (-w / 2, zt)]]), proj + 0.05,
                  (p[0] + n[0] * (proj - 0.05) / 2, p[1] + n[1] * (proj - 0.05) / 2, 0.0), t, n)
    low = G.place(CrossSection([[(-0.03, zt - h), (0.03, zt - h), (0.03, zt - h + 0.04), (-0.03, zt - h + 0.04)]]), 0.06,
                  (p[0] + n[0] * 0.03, p[1] + n[1] * 0.03, 0.0), t, n)
    return Manifold.batch_hull([top, low])


def oct_pts(c, af, z):
    R = af / 2 / math.cos(math.pi / 8)
    return [np.array([c[0] + R * math.cos(math.radians(22.5 + 45 * k)), c[1] + R * math.sin(math.radians(22.5 + 45 * k)), z])
            for k in range(8)]


def shaft_cluster(cx, cy, z0, z1, r=0.13, t=(0.0, 1.0), side=0.19, rs=0.065, seg=12):
    """Wall shaft with two slim flankers, base block and capital with abacus. Returns trim solid."""
    parts = [cylinder_between((cx, cy, z0), (cx, cy, z1 - 0.5), r, r, seg)]
    for s in (-1, 1):
        parts.append(cylinder_between((cx + t[0] * s * side, cy + t[1] * s * side, z0), (cx + t[0] * s * side, cy + t[1] * s * side, z1 - 0.55), rs, rs, 8))
    # base
    parts.append(box((cx - 0.2, cy - 0.2, z0 - 0.02), (cx + 0.2, cy + 0.2, z0 + 0.22)))
    parts.append(cylinder_between((cx, cy, z0 + 0.22), (cx, cy, z0 + 0.34), 0.17, r, seg))
    # capital: bell + abacus
    parts.append(cylinder_between((cx, cy, z1 - 0.5), (cx, cy, z1 - 0.2), r, r + 0.07, seg))
    parts.append(cylinder_between((cx, cy, z1 - 0.2), (cx, cy, z1 - 0.12), r + 0.09, r + 0.09, seg))
    parts.append(box((cx - 0.21, cy - 0.21, z1 - 0.12), (cx + 0.21, cy + 0.21, z1)))
    return union(parts)


def rake_path(p0, p1, n=1):
    return [np.asarray(p0, float), np.asarray(p1, float)]


class Probe:
    """Cached ray probes against a manifold (via trimesh)."""

    def __init__(self, m):
        self.t = to_trimesh(m)

    def hits(self, o, d):
        loc, _, _ = self.t.ray.intersects_location([o], [unit(d)])
        return loc

    def first(self, o, d):
        loc = self.hits(o, d)
        if len(loc) == 0:
            return None
        return float(np.linalg.norm(loc - np.asarray(o), axis=1).min())

    def top(self, x, y, z_from=80.0):
        loc = self.hits([x, y, z_from], [0, 0, -1])
        return None if len(loc) == 0 else float(loc[:, 2].max())

    def bottom(self, x, y, z_from=-5.0):
        loc = self.hits([x, y, z_from], [0, 0, 1])
        return None if len(loc) == 0 else float(loc[:, 2].min())


def U_of(n):
    """u axis with u x n = -z (viewer outside the wall sees +u to the right), as gothic.hood_mould expects."""
    return tuple(float(x) for x in np.cross([0.0, 0.0, 1.0], unit(n)))


def hcourse(p0, p1, n, profile=None):
    """Horizontal moulded course; path direction is chosen so the profile's b axis points up (n x t = +z)."""
    profile = G.PROFILE_STRING_COURSE if profile is None else profile
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    if np.cross(unit(n), p1 - p0)[2] < 0:
        p0, p1 = p1, p0
    return G.sweep(profile, [p0, p1], nvec=unit(n))
