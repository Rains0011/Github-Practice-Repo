"""P23 helper kit: iron/wood primitives and access to the already built GLBs (for overlap and clearance checks).

Local door frame: (s, z, d) = (lateral along u, up, depth along the outward normal).
"""
import glob
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

import gothic as G
from geom import ROOT, box, cylinder_between, frame, from_trimesh, union

TAU = 2 * math.pi
INV_YUP = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)


# ------------------------------------------------------------------ small primitives

def poly(pts):
    pts = [tuple(p) for p in pts]
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a < 0:
        pts = list(reversed(pts))
    return CrossSection([pts])


def rect_cs(u0, v0, u1, v1):
    return CrossSection([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])


def prism_sz(cs, d0, d1):
    """Extrude a (s, z) section across depth d0..d1 in door-local coordinates (x=s, y=z, z=d)."""
    return cs.extrude(d1 - d0).translate((0, 0, d0))


def prism_xy(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


def ext_x(cs, x0, x1):
    """Extrude a (y, z) section along world x from x0 to x1."""
    m = cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    return m.translate((x0, 0, 0))


def cone(p0, p1, r, seg=6):
    return cylinder_between(p0, p1, r, 0.0, seg)


def tube(path, r=0.012, sides=5, nvec=(0, 0, 1), closed=False):
    """Round bar swept along a polyline (G.sweep with a regular polygon profile)."""
    prof = [(r * math.cos(TAU * k / sides), r * math.sin(TAU * k / sides)) for k in range(sides)]
    m = G.sweep(prof, path, closed=closed, nvec=nvec)
    if m.volume() < 0:
        m = G.sweep(list(reversed(prof)), path, closed=closed, nvec=nvec)
    return m


def torus(R, r, center, axis=(0, 0, 1), seg=14, sides=6):
    t = CrossSection.circle(r, sides).translate((R, 0)).revolve(seg)
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    x = np.cross(a, [0, 0, 1.0]) if abs(a[2]) < 0.99 else np.array([1.0, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(a, x)
    return t.transform(frame(center, x, y, a))


def sphere(r, c, seg=8):
    return Manifold.sphere(r, seg).translate(tuple(c))


def spiral_pts(p0, heading, turn, R0, n=11, ds=None, shrink=0.87):
    """2D C-scroll polyline: starts at p0 heading `heading` (unit 2-vector), curls toward `turn` (+1 ccw / -1 cw)."""
    ds = ds if ds is not None else R0 * 0.36
    p = np.array(p0, float)
    h = math.atan2(heading[1], heading[0])
    R = R0
    pts = [p.copy()]
    for _ in range(n):
        h += turn * ds / R
        p = p + ds * np.array([math.cos(h), math.sin(h)])
        pts.append(p.copy())
        R *= shrink
    return pts


# ------------------------------------------------------------------ grotesque escutcheon + ring

def escutcheon(s, z, d1, scale=1.0):
    """Spiked iron plate carrying a grotesque face (brow, eyes, nose, fanged jaw, horns) and a hanging ring.
    Local door coordinates, plate back on d1, features outward (+d)."""
    k = scale
    star = poly([((0.135 if i % 2 == 0 else 0.085) * k * math.cos(TAU * i / 16 + math.pi / 2),
                  (0.135 if i % 2 == 0 else 0.085) * k * math.sin(TAU * i / 16 + math.pi / 2)) for i in range(16)])
    parts = [prism_sz(star, d1, d1 + 0.016).translate((s, z, 0))]
    d = d1 + 0.016
    # brow ridge (angled slab), eyes, nose, jaw with fangs, horns
    for sg in (-1, 1):
        brow = box((-0.05, -0.012, 0), (0.05, 0.012, 0.022)).rotate((0, 0, sg * -14.0)).translate((s + sg * 0.055, z + 0.045 * k, d))
        parts.append(brow)
        parts.append(sphere(0.017 * k, (s + sg * 0.052, z + 0.02 * k, d + 0.01), 6))
        parts.append(cone((s + sg * 0.1 * k, z + 0.07 * k, d), (s + sg * 0.17 * k, z + 0.17 * k, d + 0.03), 0.014 * k, 5))
    parts.append(cone((s, z + 0.04 * k, d), (s, z - 0.03 * k, d + 0.05 * k), 0.022 * k, 4))
    jaw = box((-0.065 * k, -0.012, 0), (0.065 * k, 0.012, 0.02)).translate((s, z - 0.065 * k, d))
    parts.append(jaw)
    for i in range(5):
        x = (i - 2) * 0.026 * k
        up = i % 2 == 0
        parts.append(cone((s + x, z - 0.065 * k, d + 0.01), (s + x, z - 0.065 * k + (0.04 if up else -0.04) * k, d + 0.016), 0.009 * k, 4))
    # ring through the jaw staple
    parts.append(torus(0.07 * k, 0.0105, (s, z - 0.14 * k, d + 0.035), (0, 0, 1), 16, 6))
    parts.append(cylinder_between((s, z - 0.065 * k, d + 0.006), (s, z - 0.075 * k, d + 0.04), 0.01, 0.01, 6))
    return union(parts)


# ------------------------------------------------------------------ built geometry access

_BUILT = None


def built_nodes(verbose=False):
    """All finished GLBs except this step's: [(file, node, Manifold, bounds)] in church coordinates."""
    global _BUILT
    if _BUILT is not None:
        return _BUILT
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "builds", "step*.glb"))):
        b = os.path.basename(f)
        if b.startswith(("step16", "step17")) or "context" in b:
            continue
        sc = trimesh.load(f)
        for n in sc.graph.nodes_geometry:
            T, gn = sc.graph[n]
            m = sc.geometry[gn].copy()
            m.apply_transform(INV_YUP @ T)
            m = trimesh.Trimesh(m.vertices, m.faces, process=True)
            m.merge_vertices()
            try:
                M = from_trimesh(m)
                if M.status().name != "NoError" or M.is_empty():
                    raise ValueError(M.status().name)
            except Exception as e:  # pragma: no cover
                if verbose:
                    print("skip", b, n, e)
                continue
            out.append((b, n, M, m.bounds.copy()))
    _BUILT = out
    return out


def built_crop(mn, mx):
    """Union of every built node clipped to a world box (Manifold) or None."""
    bx = box(mn, mx)
    parts = []
    for _, _, M, bb in built_nodes():
        if np.all(bb[1] >= np.asarray(mn)) and np.all(bb[0] <= np.asarray(mx)):
            c = M ^ bx
            if not c.is_empty():
                parts.append(c)
    return union(parts) if parts else None


def built_trimesh_crop(mn, mx):
    c = built_crop(mn, mx)
    if c is None:
        return None
    mesh = c.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3].astype(float), np.asarray(mesh.tri_verts), process=True)
