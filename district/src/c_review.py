"""Group C review assembly: 12 x 8 x 3-storey box + roofs -> builds/review/C_roofs.glb, plus house-frame checks."""
import json, math, os, sys
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit
from dkit import place_matrix, load_piece, DROOT, REPO, MAT, textured, ZUP_TO_YUP, S, to_trimesh, box
from c_roofs import SQ3, RIDGE_Z

Z = 11.5
pl = []
# --- front facade from group A (3 m bays)
G_ = ["Wall_Window_3m_G", "Wall_Door_3m_G", "Wall_Window_3m_G", "Wall_Window_3m_G"]
for i, p in enumerate(G_):
    pl.append((p, place_matrix(3 * i, 0, 0)))
    pl.append(("Wall_Window_3m_U", place_matrix(3 * i, 0, 4.5)))
    pl.append(("Wall_Window_3m_U", place_matrix(3 * i, 0, 8.0)))
# roofs
slopes = [("Roof_Slope_3m", 0, 3), ("Roof_Slope_3m", 3, 3), ("Roof_Slope_3m", 6, 3)] + [("Roof_Slope_1m", 9 + k, 1) for k in range(3)]
for pid, x, w in slopes:
    pl.append(("Roof_Slope_3m_GableBay" if x == 3 else pid, place_matrix(x, 0, Z)))
    pl.append((pid, place_matrix(x + w, 8, Z, 180)))
for x in (0, 3, 6, 9):
    pl.append(("Roof_Ridge_3m", place_matrix(x, 0, Z)))
pl.append(("Roof_FrontGable_3m", place_matrix(3, 0, Z)))
pl.append(("Roof_Dormer_3m", place_matrix(6, 0, Z)))
pl.append(("Roof_Dormer_Glass", place_matrix(6, 0, Z)))
pl.append(("Gable_End_8m", place_matrix(0, 8, Z, -90)))
pl.append(("Gable_End_8m", place_matrix(11.5, 8, Z, -90)))
for x in (6, 3):
    pl.append(("Chimney_Stack", place_matrix(x, 4, Z + RIDGE_Z)))

scene = trimesh.Scene()
cache = {}
k = 0
for pid, M in pl:
    cache.setdefault(pid, load_piece(pid))
    for node, m in cache[pid].items():
        mm = m.copy(); mm.apply_transform(M)
        scene.add_geometry(mm, node_name=f"{node}_{k}", geom_name=f"{node}_{k}", transform=ZUP_TO_YUP); k += 1
# plain boxes: side walls, rear wall, party wall x=6, floor
for i, (mn, mx) in enumerate([((0, 0, 0), (0.5, 8, Z)), ((11.5, 0, 0), (12, 8, Z)), ((0, 7.5, 0), (12, 8, Z)),
                              ((5.75, 0.5, 0), (6.25, 7.5, Z)), ((0.5, 0.5, -0.3), (11.5, 7.5, 0.0))]):
    m = to_trimesh(box(mn, mx))
    scene.add_geometry(textured(m, MAT[S], crease_deg=30.0), node_name=f"BOX{i}", geom_name=f"BOX{i}", transform=ZUP_TO_YUP)
out = os.path.join(DROOT, "builds", "review", "C_roofs.glb")
os.makedirs(os.path.dirname(out), exist_ok=True)
scene.export(out); print("wrote", out)

# ---- house-frame checks
def world(pid, M):
    parts = [m.copy() for m in load_piece(pid).values()]
    for m in parts: m.apply_transform(M)
    return trimesh.util.concatenate(parts)
res = []
# gable end closes profile: rays along +x... cast rays along house X from x=-1 through profile points
for name, M, xwall in (("left", place_matrix(0, 8, Z, -90), 0.0), ("right", place_matrix(11.5, 8, Z, -90), 12.0)):
    ge = world("Gable_End_8m", M)
    ray = trimesh.ray.ray_triangle.RayMeshIntersector(ge)
    ys, zs = np.meshgrid(np.linspace(0.05, 7.95, 60), np.linspace(0.02, 6.9, 60))
    surf = np.minimum(SQ3 * ys, SQ3 * (8 - ys))
    inside = zs < surf - 0.02
    o = np.c_[np.full(inside.sum(), -1.0 if name == "left" else 13.0), ys[inside], Z + zs[inside]]
    d = np.tile([1.0 if name == "left" else -1.0, 0, 0], (len(o), 1))
    hits = ray.intersects_any(o, d)
    res.append((f"gable end {name}: rays through roof profile all blocked", bool(hits.all()), f"{hits.sum()}/{len(hits)} rays"))
    # rays down along roof surface: gable top vs slopes
    top = []
    for y in np.linspace(0.1, 7.9, 40):
        h, _, _ = ray.intersects_location([(xwall + (0.25 if name == "left" else -0.25), y, 30)], [(0, 0, -1)])
        top.append(h[:, 2].max() - Z - min(SQ3 * y, SQ3 * (8 - y)))
    top = np.array(top)
    res.append((f"gable end {name}: top >= roof surface", bool((top > -2e-3).all()), f"min {top.min():.4f}"))
# roof surface continuity: slopes+ridge rays down along y at several x
roof = trimesh.util.concatenate([world(p, M) for p, M in pl if p.startswith("Roof_Slope") or p == "Roof_Ridge_3m"])
ray = trimesh.ray.ray_triangle.RayMeshIntersector(roof)
bad = 0
for x in (0.3, 1.5, 4.2, 7.7, 9.5, 10.5, 11.7):
    for y in np.linspace(0.3, 7.7, 75):
        h, _, _ = ray.intersects_location([(x, y, 30)], [(0, 0, -1)])
        want = Z + min(SQ3 * y, SQ3 * (8 - y))
        if not len(h) or h[:, 2].max() < want - 2e-3: bad += 1
res.append(("whole roof (3m+1m slopes, front+rear, ridge) covers profile, no holes", bad == 0, f"{bad} bad rays"))
# 1 m + 3 m snap
a = dkit.Manifold  # noqa
sl1 = load_piece("Roof_Slope_1m"); sl3 = load_piece("Roof_Slope_3m")
from dkit import from_trimesh as _ft
def from_trimesh(m):
    t = trimesh.Trimesh(np.asarray(m.vertices), np.asarray(m.faces), process=False); t.merge_vertices(digits_vertex=5)
    return _ft(t)
m1 = from_trimesh(sl1["SM_Roof_Slope_1m__M_Roof_Lead"]); m3 = from_trimesh(sl3["SM_Roof_Slope_3m__M_Roof_Lead"])
u = m3 + m1.translate((3, 0, 0))
res.append(("1 m + 3 m slopes snap: union volume = sum", abs(u.volume() - m1.volume() - m3.volume()) < 1e-4, f"{u.volume():.5f}"))
# gable + dormer vs slope
slope = world("Roof_Slope_3m", place_matrix(3, 0, Z))
for pid, x in (("Roof_FrontGable_3m", 3), ("Roof_Dormer_3m", 6)):
    sl = from_trimesh(world("Roof_Slope_3m", place_matrix(x, 0, Z)))
    pc = trimesh.util.concatenate([m for n, m in load_piece(pid).items() if "Lead" in n or "Trim" in n])
    pcm = from_trimesh(pc.copy())
    iv = (pcm ^ from_trimesh(load_piece("Roof_Slope_3m")["SM_Roof_Slope_3m__M_Roof_Lead"])).volume()
    res.append((f"{pid} embeds in slope (intersection vol>0 => min_gap=0)", iv > 1e-4, f"{iv:.4f}"))
for n, o, d in res: print("PASS" if o else "FAIL", n, "-", d)
json.dump([dict(name=n, ok=bool(o), detail=d) for n, o, d in res], open(os.path.join(DROOT, "builds", "review", "C_roofs_checks.json"), "w"), indent=1)
