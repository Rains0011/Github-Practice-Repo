"""Shared helpers for procedural parts: manifold solids -> UV'd trimesh -> glTF for Unreal.

Conventions (see BRIEF.md): metres, Z-up, +X east, church origin at footprint bbox bottom-center.
glTF is Y-up, so export applies the standard Z-up -> Y-up conversion (x, y, z) -> (x, z, -y).
"""
import json
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COS8 = math.cos(math.pi / 8)

# ----------------------------------------------------------------- blueprint

def load_blueprint():
    with open(os.path.join(ROOT, "parts.json")) as fh:
        return json.load(fh)


def part(bp, pid):
    return next(p for p in bp["parts"] if p["id"] == pid)

# ------------------------------------------------------------------ solids

def oct_lathe(profile_h_z, center=(0.0, 0.0), sides=8):
    """Revolve a closed (h, z) profile into a regular polygonal solid whose flats face the axes.

    h is the half across-flats distance (the distance from centre to a flat), so a
    profile point at h = 2.5 lies exactly on the faces of an af = 5.0 octagon.
    """
    k = 1.0 / math.cos(math.pi / sides)
    cs = CrossSection([[(h * k, z) for h, z in profile_h_z]])
    if cs.area() < 0:
        cs = CrossSection([[(h * k, z) for h, z in reversed(profile_h_z)]])
    m = cs.revolve(sides)
    return m.rotate((0.0, 0.0, 180.0 / sides)).translate((center[0], center[1], 0.0))


def oct_prism(af, z0, z1, center=(0.0, 0.0), sides=8):
    h = af / 2.0
    return oct_lathe([(0.0, z0), (h, z0), (h, z1), (0.0, z1)], center, sides)


def frame(origin, x_axis, y_axis, z_axis):
    """3x4 affine matrix mapping local axes to world vectors (columns)."""
    return np.array([[x_axis[i], y_axis[i], z_axis[i], origin[i]] for i in range(3)], dtype=float)


def extrude_profile(points_uv, depth, origin, u_axis, v_axis, w_axis):
    """Extrude a closed 2D polygon (u, v) by depth along w, placed with a local frame."""
    cs = CrossSection([points_uv])
    if cs.area() < 0:
        cs = CrossSection([list(reversed(points_uv))])
    return cs.extrude(depth).transform(frame(origin, u_axis, v_axis, w_axis))


def box(mn, mx):
    size = [mx[i] - mn[i] for i in range(3)]
    return Manifold.cube(size).translate(tuple(mn))


def cylinder_between(p0, p1, r0, r1=None, segments=16):
    """Cylinder/cone from point p0 to p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    z = d / L
    x = np.cross(z, [0.0, 0.0, 1.0]) if abs(z[2]) < 0.99 else np.array([1.0, 0.0, 0.0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    c = Manifold.cylinder(L, r0, r0 if r1 is None else r1, segments)
    return c.transform(frame(p0, x, y, z))


def union(items):
    items = [i for i in items if i is not None]
    return Manifold.batch_boolean(items, manifold3d_op("Add")) if len(items) > 1 else items[0]


def manifold3d_op(name):
    import manifold3d
    return getattr(manifold3d.OpType, name)

# ------------------------------------------------------------- conversion

def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
    f = np.asarray(mesh.tri_verts).astype(np.int64)
    return trimesh.Trimesh(v, f, process=True)


def from_trimesh(t: trimesh.Trimesh) -> Manifold:
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def shaded_with_box_uv(t: trimesh.Trimesh, crease_deg=35.0, uv_scale=1.0):
    """Split vertices on creases (flat stone facets, smooth round iron) and add world-space box UVs (1 UV = 1 m)."""
    s = trimesh.graph.smooth_shade(t, angle=math.radians(crease_deg))
    n = s.vertex_normals
    v = s.vertices
    ax = np.argmax(np.abs(n), axis=1)
    uv = np.where(ax[:, None] == 2, v[:, [0, 1]], np.where(ax[:, None] == 0, v[:, [1, 2]], v[:, [0, 2]]))
    return s, uv * uv_scale


def pbr(name, color_hex, metallic=0.0, roughness=0.8, alpha=1.0, emissive=None):
    c = [int(color_hex[i:i + 2], 16) / 255.0 for i in (1, 3, 5)] + [alpha]
    kw = dict(name=name, baseColorFactor=c, metallicFactor=metallic, roughnessFactor=roughness, doubleSided=False)
    if alpha < 1.0:
        kw["alphaMode"] = "BLEND"
    if emissive:
        kw["emissiveFactor"] = [int(emissive[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return trimesh.visual.material.PBRMaterial(**kw)


def textured(m, material, crease_deg=35.0):
    t = to_trimesh(m) if isinstance(m, Manifold) else m
    s, uv = shaded_with_box_uv(t, crease_deg)
    s.visual = trimesh.visual.TextureVisuals(uv=uv, material=material)
    return s


ZUP_TO_YUP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], dtype=float)


def export_glb(named_meshes, path):
    """named_meshes: {node_name: trimesh}. Exported in church coordinates (snap to UE origin)."""
    scene = trimesh.Scene()
    for name, mesh in named_meshes.items():
        scene.add_geometry(mesh, node_name=name, geom_name=name, transform=ZUP_TO_YUP)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene.export(path)
    return path
