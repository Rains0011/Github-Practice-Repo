"""District modular kit helpers. Shared by every district piece script.

Conventions (see ../kit.json and ../../STYLE.md section 8):
  * metres, Z-up while building; exported glTF is Y-up (same matrix as the cathedral)
  * pivot = bottom-left corner of the piece's street face: (0,0,0); +X along the facade, +Y into the building,
    street face at y = 0, wall body y in [0, 0.5]; trim/inserts project toward -Y (max 0.25 m)
  * one GLB per piece: builds/<group>/SM_<id>.glb, one node per material slot (UE: import with
    "Combine Static Meshes" on -> one static mesh with a section per slot)
  * UVs: box projection in piece-local metres, 1 UV = 1 m (seamless when snapped on the 1 m grid)
"""
import json
import math
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
DROOT = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(DROOT, ".."))
sys.path.insert(0, os.path.join(REPO, "cathedral", "src"))

from manifold3d import CrossSection, Manifold  # noqa: E402,F401
from geom import box, cylinder_between, union, to_trimesh, from_trimesh, textured, ZUP_TO_YUP  # noqa: E402,F401
import gothic as G  # noqa: E402  (arch, circle, foil, rect, place, sweep, PROFILE_*, MAT)

MAT = G.MAT
KIT = json.load(open(os.path.join(DROOT, "kit.json")))
GRID = KIT["meta"]["grid"]
SPEC = {p["id"]: p for p in KIT["pieces"]}
WALL_T = GRID["wall_thickness"]
PITCH = math.radians(GRID["roof_pitch_deg"])

S, T, F, R, I, GL, W = ("M_Stone_Sandstone_Soot", "M_Stone_Trim_Carved", "M_Stone_Floor", "M_Roof_Lead",
                        "M_Iron_Wrought", "M_Glass_Stained", "M_Wood_Door")


def scaled_profile(profile, k=0.6):
    return [(x * k, y * k) for x, y in profile]


def arch_cs(w, spring, apex, sill=None, n=7):
    """Low-poly two-centred pointed arch (u centred on 0, v absolute)."""
    return G.arch(w, spring, apex, sill, n=n)


def on_face(cs, x_center, y0, depth):
    """Extrude a (u, v) section into the wall: u -> +X (offset x_center), v -> +Z, slab from y0 to y0 + depth."""
    return G.place(cs, depth, (x_center, y0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), centered=False)


def run_x(profile, x0, x1, z, y_face=0.0):
    """Straight trim run along +X on the street face: profile (out, up) points; out = toward -Y."""
    pts = [(-o, u) for o, u in profile]  # (y-ish, z) section; mirrored so 'out' is -Y
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    cs = CrossSection([pts if area > 0 else pts[::-1]])
    m = cs.extrude(x1 - x0)  # along local Z
    # local: X=-out, Y=up, Z=length  ->  world: x = x0 + Z, y = y_face + X, z = z + Y
    M = np.array([[0, 0, 1, x0], [1, 0, 0, y_face], [0, 1, 0, z]], float)
    return m.transform(M)


def tris(m):
    if isinstance(m, Manifold):
        return m.num_tri()
    return len(m.faces)


def export_piece(pid, slots, checks, notes="", extra_nodes=None):
    """slots: {slot_name: Manifold | trimesh}. checks: list of (name, ok, detail). Writes GLB + JSON report."""
    spec = SPEC[pid]
    group = spec["group"]
    named = {}
    total = 0
    for slot, geo in slots.items():
        if geo is None:
            continue
        if isinstance(geo, Manifold):
            if geo.is_empty():
                continue
            geo = to_trimesh(geo)
        if len(geo.faces) == 0:
            continue
        t = textured(geo, MAT[slot], crease_deg=30.0)
        node = f"SM_{pid}" if len(slots) == 1 else f"SM_{pid}__{slot}"
        named[node] = t
        total += len(geo.faces)
    if extra_nodes:
        named.update(extra_nodes)
    allv = np.vstack([m.vertices for m in named.values()])
    lo, hi = allv.min(0), allv.max(0)
    checks = list(checks)
    checks.append(("tri budget", total <= spec["tri_budget"], f"{total} / {spec['tri_budget']}"))
    if group in ("A", "B"):
        checks.append(("projection <= 0.25 m", lo[1] >= -0.25 - 1e-6, f"min y {lo[1]:.3f}"))
    # String course / cornice pivots sit ON the storey line / eaves; pavement and sagging gutter hang below by design
    below_ok = group == "C" or pid.startswith(("Trim_String", "Trim_Cornice", "Pavement", "Decay_Gutter"))
    checks.append(("pivot: nothing below z=0 except roof/chimney embeds and line-pivot trims", lo[2] >= -1e-6 or below_ok,
                   f"min z {lo[2]:.3f}"))
    out_dir = os.path.join(DROOT, "builds", group)
    os.makedirs(out_dir, exist_ok=True)
    scene = trimesh.Scene()
    for name, mesh in named.items():
        scene.add_geometry(mesh, node_name=name, geom_name=name, transform=ZUP_TO_YUP)
    path = os.path.join(out_dir, f"SM_{pid}.glb")
    scene.export(path)
    rep = dict(id=pid, group=group, glb=os.path.relpath(path, REPO), tris=total, budget=spec["tri_budget"],
               bbox=[lo.round(4).tolist(), hi.round(4).tolist()], nodes=list(named),
               checks=[dict(name=n, ok=bool(o), detail=d) for n, o, d in checks],
               all_pass=all(bool(o) for _, o, _ in checks), notes=notes)
    json.dump(rep, open(os.path.join(out_dir, f"SM_{pid}.json"), "w"), indent=1)
    flag = "PASS" if rep["all_pass"] else "FAIL"
    print(f"{pid}: {total} tris, bbox {rep['bbox']}, {flag}")
    for n, o, d in checks:
        if not o:
            print(f"   FAIL {n}: {d}")
    return rep


def check_bbox(m, lo=None, hi=None, tol=0.002):
    """Return (ok, detail) comparing a Manifold/trimesh bbox to expected lo/hi (None entries ignored)."""
    if isinstance(m, Manifold):
        b = np.array(m.bounding_box())
        blo, bhi = b[:3], b[3:]
    else:
        blo, bhi = m.vertices.min(0), m.vertices.max(0)
    ok = True
    for i in range(3):
        if lo is not None and lo[i] is not None and abs(blo[i] - lo[i]) > tol:
            ok = False
        if hi is not None and hi[i] is not None and abs(bhi[i] - hi[i]) > tol:
            ok = False
    return ok, f"bbox {np.round(blo, 3).tolist()}..{np.round(bhi, 3).tolist()} expected {lo}..{hi}"


# ----------------------------------------------------------------------------- assembly for reviews

def load_piece(pid):
    """Load builds/<group>/SM_<pid>.glb back as {node: trimesh} in Z-up piece-local coordinates."""
    spec = SPEC[pid]
    path = os.path.join(DROOT, "builds", spec["group"], f"SM_{pid}.glb")
    sc = trimesh.load(path, force="scene")
    inv = np.linalg.inv(ZUP_TO_YUP)
    out = {}
    for node in sc.graph.nodes_geometry:
        Tm, g = sc.graph[node]
        m = sc.geometry[g].copy()
        m.apply_transform(inv @ Tm)
        out[node] = m
    return out


def place_matrix(x=0.0, y=0.0, z=0.0, rot_deg=0.0):
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    return np.array([[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1]], float)


def assemble(placements, path):
    """placements: list of (pid, 4x4 Z-up matrix). Writes one GLB (Y-up) keeping material names; returns
    {pid: count}. Used for review renders and snap checks only (UE places the pieces itself)."""
    scene = trimesh.Scene()
    cache = {}
    k = 0
    for pid, M in placements:
        if pid not in cache:
            cache[pid] = load_piece(pid)
        for node, m in cache[pid].items():
            mm = m.copy()
            mm.apply_transform(M)
            scene.add_geometry(mm, node_name=f"{node}_{k}", geom_name=f"{node}_{k}", transform=ZUP_TO_YUP)
            k += 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene.export(path)
    return path
