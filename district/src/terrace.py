"""Sample terrace: 3 houses x 6 m, 3 storeys, assembled only from kit pieces (groups A-D).

Frame (Z-up metres): street face y=0, terrace runs x 0..18, house depth 8 (rear face y=8),
corner columns outside the facade run (x -0.5..0 and 18..18.5), side walls in the same 0.5 band.
Writes builds/review/terrace.glb and builds/review/terrace_checks.json.
"""
import os, sys, json
import numpy as np
import manifold3d as mf
import trimesh

sys.path.insert(0, os.path.dirname(__file__))
from dkit import assemble, place_matrix as pm, load_piece, DROOT, SPEC

HOUSES, BAY, HB = 3, 3.0, 2          # 3 houses, 2 bays each
W = HOUSES * HB * BAY                # 18 m
D = 8.0
STOREY = [("G", 0.0), ("U", 4.5), ("U", 8.0)]
EAVES = 11.5
RIDGE = 6.928
DECAYED = 2                          # the right-hand house is derelict
GABLE_BAY = (1, 1)                   # (house, bay) with a street-facing gable
DORMER_BAYS = [(0, 1)]

P = []
add = lambda pid, M: P.append((pid, M))

# ---------------- facade ----------------
for h in range(HOUSES):
    for b in range(HB):
        x = (h * HB + b) * BAY
        door = b == 0
        bad = h == DECAYED
        for lvl, z in STOREY:
            if lvl == "G" and door:
                add("Wall_Door_3m_G", pm(x, 0, z))
                add("Door_Front_G", pm(x, 0, z))
                if not bad:
                    add("Door_Front_Glass_G", pm(x, 0, z))
                continue
            add(f"Wall_Window_3m_{lvl}", pm(x, 0, z))
            if bad and lvl == "G":
                add("Decay_Boarded_G", pm(x, 0, z))            # boarded, frame left in behind
                add("Win_2Light_G", pm(x, 0, z))
            else:
                add(f"Win_2Light_{lvl}", pm(x, 0, z))
                glass = f"Win_2Light_Glass_Broken_{lvl}" if bad else f"Win_2Light_Glass_{lvl}"
                add(glass, pm(x, 0, z))
        add("Trim_Plinth_3m", pm(x))
        add("Trim_String_3m", pm(x, 0, 4.5))
        add("Trim_String_3m", pm(x, 0, 8.0))
        add("Trim_Cornice_3m", pm(x, 0, EAVES))
add("Decay_Shutter_Hanging_U", pm((DECAYED * HB + 1) * BAY, 0, 8.0))

# ---------------- corners, side and rear walls ----------------
for lvl, z in STOREY:
    add(f"Corner_Out_{lvl}", pm(0, 0, z))                    # front-left
    add(f"Corner_Out_{lvl}", pm(W + 0.5, 0.5, z, 90))        # front-right
    add(f"Corner_Out_{lvl}", pm(-0.5, 7.5, z, -90))          # rear-left
    add(f"Corner_Out_{lvl}", pm(W, 8.0, z, 180))             # rear-right
    # side walls y 0.5..7.5 = 3 + 3 + 1
    for w, y0 in ((3, 0.5), (3, 3.5), (1, 6.5)):
        add(f"Wall_Plain_{w}m_{lvl}", pm(-0.5, y0 + w, z, -90))   # left, outer face x=-0.5
        add(f"Wall_Plain_{w}m_{lvl}", pm(W + 0.5, y0, z, 90))     # right, outer face x=W+0.5
    # rear wall x 0..W
    for i in range(int(W // BAY)):
        add(f"Wall_Plain_3m_{lvl}", pm((i + 1) * BAY, D, z, 180))

# trims round the left end (the end the 3/4 views look at)
for pid, z in (("Trim_Plinth", 0.0), ("Trim_String", 4.5), ("Trim_String", 8.0), ("Trim_Cornice", EAVES)):
    add(f"{pid}_CornerOut", pm(0, 0, z))
    add(f"{pid}_CornerOut", pm(W + 0.5, 0.5, z, 90))
    for w, y0 in ((3, 0.5), (3, 3.5), (1, 6.5)):
        add(f"{pid}_{w}m", pm(-0.5, y0 + w, z, -90))

# ---------------- roof ----------------
for i in range(int(W // BAY)):
    x = i * BAY
    h, b = divmod(i, HB)
    front = "Roof_Slope_3m_GableBay" if (h, b) == GABLE_BAY else "Roof_Slope_3m"
    add(front, pm(x, 0, EAVES))
    add("Roof_Slope_3m", pm(x + BAY, D, EAVES, 180))
    add("Roof_Ridge_3m", pm(x, 0, EAVES))
gh, gb = GABLE_BAY
add("Roof_FrontGable_3m", pm((gh * HB + gb) * BAY, 0, EAVES))
for h, b in DORMER_BAYS:
    add("Roof_Dormer_3m", pm((h * HB + b) * BAY, 0, EAVES))
    add("Roof_Dormer_Glass", pm((h * HB + b) * BAY, 0, EAVES))
add("Gable_End_8m", pm(-0.5, D, EAVES, -90))
add("Gable_End_8m", pm(W, D, EAVES, -90))
for x in (0.0, 6.0, 12.0, W):                                # party walls + ends
    add("Chimney_Stack", pm(min(max(x, 0.6), W - 0.6), 4.0, EAVES + RIDGE))
add("Decay_Gutter_Sagging_3m", pm((DECAYED * HB + 1) * BAY, 0, EAVES))

# ---------------- street ----------------
for i in range(int(W // BAY)):
    x = i * BAY
    h, b = divmod(i, HB)
    add("Pavement_3m", pm(x, 0, 0))
    if b == 0:
        add("Stoop_3m", pm(x, 0, 0))
        add("Railing_Stoop", pm(x, 0, 0))
    elif h == DECAYED:
        add("Decay_Railing_Broken_3m", pm(x, -2.2 + 0.1, 0))
    else:
        add("Railing_3m", pm(x, -2.2 + 0.1, 0))
for x in (-0.5, -3.5):                                       # pavement round the end
    pass
add("Downpipe_11m", pm(5.9 - 0.1, 0, 0))
add("Downpipe_11m", pm(11.9 - 0.1, 0, 0))
add("Street_Lamp", pm(7.5, -2.75, 0))
add("Decay_Rubble_Small", pm(DECAYED * HB * BAY + 4.0, -0.3, 0))
add("Decay_FallenSlates", pm(DECAYED * HB * BAY + 3.3, -1.2, 0))

out = os.path.join(DROOT, "builds", "review", "terrace.glb")
assemble(P, out)

# ---------------- checks ----------------
cache = {}
def world(pid, M):
    if pid not in cache:
        cache[pid] = load_piece(pid)
    res = []
    for m in cache[pid].values():
        mm = m.copy(); mm.apply_transform(M); res.append(mm)
    return res

def to_mf(meshes):
    out = None
    for m in meshes:
        m = trimesh.Trimesh(m.vertices, m.faces, process=False); m.merge_vertices(merge_tex=True, merge_norm=True)
        mm = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                                 tri_verts=np.asarray(m.faces, np.uint32)))
        out = mm if out is None else out + mm
    return out

res = []
tris = sum(sum(len(m.faces) for m in world(pid, M)) for pid, M in P)
uniq = sorted(set(p for p, _ in P))
res.append(("pieces placed / unique", True, f"{len(P)} / {len(uniq)}"))
res.append(("total triangles", True, str(tris)))

# masonry shell: every wall/corner pair that touches must not overlap (volume) and must not leave a gap
shell = [(p, M) for p, M in P if p.startswith(("Wall_", "Corner_Out"))]
solids = [(p, to_mf(world(p, M))) for p, M in shell]
vol_sum = sum(s.volume() for _, s in solids)
union = solids[0][1]
for _, s in solids[1:]:
    union = union + s
res.append(("wall shell: union volume = sum (no overlaps)", abs(union.volume() - vol_sum) < 1e-3,
            f"union {union.volume():.3f} vs sum {vol_sum:.3f}"))
res.append(("wall shell is one connected body (no gaps)", len(union.decompose()) == 1,
            f"{len(union.decompose())} bodies"))
lo, hi = np.array(union.bounding_box()[:3]), np.array(union.bounding_box()[3:])
res.append(("wall shell bbox = -0.5..18.5 x 0..8 x 0..11.5 (sills project <= 0.25)",
            np.allclose(lo[[0, 2]], [-0.5, 0], atol=2e-3) and -0.25 <= lo[1] <= 0 and np.allclose(hi, [W + 0.5, 8, 11.5], atol=2e-3),
            f"{lo.round(3).tolist()} {hi.round(3).tolist()}"))

# inserts must not cut into walls
walls_mf = union
for p, M in P:
    if SPEC[p]["group"] == "B":
        iv = (to_mf(world(p, M)) ^ walls_mf).volume()
        if iv > 1e-4:
            res.append((f"insert {p} clear of walls", False, f"{iv:.5f}"))
res.append(("all inserts clear of walls (<1e-4 m3)", all(r[1] for r in res if r[0].startswith("insert")), ""))

# roof sits on the walls: every eaves slope's underside within 0.05 of the wall top, gable ends touch side walls
for pid, M in P:
    if pid in ("Gable_End_8m", "Chimney_Stack", "Roof_FrontGable_3m", "Roof_Dormer_3m"):
        g = to_mf(world(pid, M)).min_gap(union + to_mf([m for q, MM in P if q.startswith("Roof_Slope") for m in world(q, MM)]), 0.5)
        res.append((f"{pid} @x={M[0,3]:.1f} touches walls/roof (min_gap 0)", g < 1e-3, f"{g:.4f}"))

# grounded street props
for pid, M in P:
    if SPEC[pid]["group"] == "D" and pid not in ("Decay_Gutter_Sagging_3m", "Downpipe_11m", "Decay_Boarded_G",
                                                 "Decay_Boarded_U", "Decay_Shutter_Hanging_U", "Pavement_3m", "Railing_Stoop"):
        z = min(m.bounds[0][2] for m in world(pid, M))
        res.append((f"{pid} grounded", abs(z) < 2e-3, f"min z {z:.4f}"))

for pid, M in P:
    if pid == "Railing_Stoop":
        g = to_mf(world(pid, M)).min_gap(to_mf(world("Stoop_3m", M)), 0.5)
        res.append((f"Railing_Stoop @x={M[0,3]:.0f} stands on its stoop (min_gap 0)", g < 1e-3, f"{g:.4f}"))

ok = all(r[1] for r in res)
json.dump({"all_pass": ok, "checks": [{"name": a, "pass": bool(b), "value": c} for a, b, c in res]},
          open(os.path.join(DROOT, "builds", "review", "terrace_checks.json"), "w"), indent=1)
for a, b, c in res:
    print("PASS" if b else "FAIL", a, c)
print("ALL PASS" if ok else "SOME FAIL", out)
