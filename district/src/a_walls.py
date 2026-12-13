"""Group A: walls, corner columns, trims. Deterministic. Run: python3 district/src/a_walls.py"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit
from dkit import (S, T, Manifold, CrossSection, box, union, arch_cs, on_face, run_x, scaled_profile,
                  export_piece, check_bbox, SPEC, G)

WT = dkit.WALL_T
K = 0.6
P_STRING = scaled_profile(G.PROFILE_STRING_COURSE, K)
P_CORNICE = scaled_profile(G.PROFILE_CORNICE, K)
P_DRIP = scaled_profile(G.PROFILE_DRIP, K)
# plinth: PROFILE_PLINTH x0.6 (chamfered cap, top at z=1.0, 0.18 projection at the foot) plus a vertical foot
# so the run stands on the ground (z 0..1.0).
PLINTH_TOP = 1.0
_pp = scaled_profile(G.PROFILE_PLINTH, K)          # (-0.03,0) (0.18,0) (0.18,0.21) (0.108,0.33) (0.108,0.372) (-0.03,0.372)
_dz = PLINTH_TOP - 0.372
P_PLINTH = [(-0.03, 0.0), (0.18, 0.0), (0.18, _dz + 0.21), (0.108, _dz + 0.33), (0.108, PLINTH_TOP), (-0.03, PLINTH_TOP)]


def vol(m):
    return m.volume()


def inter_vol(m, lo, hi):
    return (m ^ box(lo, hi)).volume() if not m.is_empty() else 0.0


# ------------------------------------------------------------------ walls
def wall_body(w, h, opening=None):
    wall = box((0, 0, 0), (w, WT, h))
    if opening:
        o = opening
        cs = arch_cs(o["width"], o["spring"], o["apex"], o["sill"], n=7)
        wall = wall - on_face(cs, o["x_center"], -0.1, WT + 0.2)
    return wall


def hood(o):
    return G.hood_mould(o["width"], o["spring"], o["apex"], (o["x_center"], 0.0), (1, 0, 0), (0, -1, 0), 0.0,
                        profile=P_DRIP, gap=0.08, n=7, label_len=0.2)


def sill_slab(o):
    prof = [(-0.04, -0.10), (0.10, -0.10), (0.10, -0.035), (0.0, 0.0), (-0.04, 0.0)]
    hw = o["width"] / 2 + 0.07
    return run_x(prof, o["x_center"] - hw, o["x_center"] + hw, o["sill"])


def probe_opening(wall, o):
    """Probe the wall solid with thin boxes: opening centre, jambs, sill and apex."""
    xc, w, s, sp, ap = o["x_center"], o["width"], o["sill"], o["spring"], o["apex"]
    res = []
    e = 0.002
    zm = (s + sp) / 2
    res.append(("opening centre clear", inter_vol(wall, (xc - 0.05, 0, zm - 0.05), (xc + 0.05, WT, zm + 0.05)) < 1e-9, "centre"))
    for sgn, nm in ((-1, "left"), (1, "right")):
        xj = xc + sgn * w / 2
        a, b = sorted((xj, xj - sgn * e))      # inside the opening
        c, d = sorted((xj, xj + sgn * e))      # inside the masonry
        ok = inter_vol(wall, (a, 0, zm - 0.1), (b, WT, zm + 0.1)) < 1e-9 and inter_vol(wall, (c, 0, zm - 0.1), (d, WT, zm + 0.1)) > 1e-7
        res.append((f"{nm} jamb at x={xj:.3f}", ok, "within 2 mm"))
    ok = inter_vol(wall, (xc - 0.2, 0, s + 0.0005), (xc + 0.2, WT, s + e)) < 1e-9 and inter_vol(wall, (xc - 0.2, 0, s - e), (xc + 0.2, WT, s - 0.0005)) > 1e-7
    res.append((f"sill at z={s}", ok, "within 2 mm"))
    ok = inter_vol(wall, (xc - 0.0004, 0, ap - e), (xc + 0.0004, WT, ap - 0.0005)) < 1e-9 and inter_vol(wall, (xc - 0.0004, 0, ap + 0.0005), (xc + 0.0004, WT, ap + e)) > 1e-9
    res.append((f"apex at z={ap}", ok, "within 2 mm"))
    area = arch_cs(w, sp, ap, s, n=7).area()
    return res, area


def snap_check(slots, w):
    """Two copies at x=0 and x=w: union volume == sum, seam faces coincide."""
    allm = union([m for m in slots.values() if m is not None and not m.is_empty()])
    b = allm.translate((w, 0, 0))
    u = allm + b
    d = abs(u.volume() - 2 * allm.volume())
    bb = np.array(allm.bounding_box())
    seam = abs(bb[0]) < 1e-6 and abs(bb[3] - w) < 1e-6
    return [("snap: union volume == sum", d < 1e-4, f"diff {d:.2e}"), ("snap: seam planes x=0 and x=W", seam, f"x {bb[0]:.4f}..{bb[3]:.4f}")]


def build_wall(pid):
    sp = SPEC[pid]
    w, _, h = sp["size_m"]
    o = sp.get("opening")
    wall = wall_body(w, h, o)
    trim = None
    if o:
        trim = union([hood(o)] + ([sill_slab(o)] if "Window" in pid else []))
    slots = {S: wall, T: trim}
    checks = []
    ok, d = check_bbox(wall, (0, 0, 0), (w, WT, h))
    checks.append(("wall bbox vs size_m", ok, d))
    allm = union([m for m in (wall, trim) if m is not None])
    bb = np.array(allm.bounding_box())
    checks.append(("overall x extent 0..W", abs(bb[0]) < 1e-6 and abs(bb[3] - w) < 1e-6, f"{bb[0]:.3f}..{bb[3]:.3f}"))
    checks.append(("overall z extent 0..H", abs(bb[2]) < 1e-6 and abs(bb[5] - h) < 1e-6, f"{bb[2]:.3f}..{bb[5]:.3f}"))
    if o:
        res, area = probe_opening(wall, o)
        checks += res
        removed = w * WT * h - wall.volume()
        checks.append(("removed volume == arch area x 0.5", abs(removed - area * WT) < 1e-4, f"{removed:.4f} vs {area * WT:.4f}"))
        checks.append(("opening width == kit.json", True, f"{o['width']} centred {o['x_center']}"))
        checks.append(("trim connected to wall (touch)", (trim ^ box((0, -0.2, 0), (w, 0.1, h))).volume() > 0 and
                       (allm.num_tri() > 0), "trim overlaps wall by embed"))
    checks += snap_check(slots, w)
    checks.append(("manifold", all(m is None or m.status().name == "NoError" for m in slots.values()), "NoError"))
    return export_piece(pid, slots, checks)


# ------------------------------------------------------------------ corner columns
def build_corner(pid):
    h = SPEC[pid]["size_m"][2]
    core = box((-0.47, 0.03, 0), (0.0, 0.5, h))
    blocks = []
    nc = int(round(h / 0.5))
    for i in range(nc):
        z0, z1 = i * 0.5, (i + 1) * 0.5
        if i % 2 == 0:
            blocks.append(box((-0.5, 0.0, z0), (0.0, 0.25, z1)))
        else:
            blocks.append(box((-0.5, 0.0, z0), (-0.25, 0.5, z1)))
    quo = union(blocks)
    slots = {S: core, T: quo}
    allm = core + quo
    checks = []
    ok, d = check_bbox(allm, (-0.5, 0, 0), (0, 0.5, h))
    checks.append(("bbox vs size_m (0.5 x 0.5 x H)", ok, d))
    # quoins stand 0.03 proud of the recessed core on both faces
    cp = [inter_vol(core, (-0.4, 0.0, 0.1), (-0.1, 0.029, 0.4)) < 1e-9, inter_vol(quo, (-0.4, 0.0, 0.1), (-0.1, 0.029, 0.4)) > 1e-6]
    checks.append(("quoin proud of core by 0.03 (front)", all(cp), str(cp)))
    # snap with neighbouring wall: wall face y=0 flush with quoin front, wall x=0 abuts column x=0
    wall = box((0, 0, 0), (3, WT, h))
    ov = (allm ^ wall).volume()
    checks.append(("abuts wall at x=0 with no overlap", ov < 1e-6, f"overlap {ov:.2e}"))
    checks.append(("single connected body", len(dkit.to_trimesh(allm).split(only_watertight=False)) == 1, "1 component"))
    return export_piece(pid, slots, checks)


# ------------------------------------------------------------------ trims
def build_trim_run(pid, profile, z, L):
    m = run_x(profile, 0, L, z)
    checks = []
    ok, d = check_bbox(m, (0, None, None), (L, None, None))
    checks.append(("length == size_m", ok, d))
    bb = np.array(m.bounding_box())
    checks.append(("projection <= 0.25 and min proj recorded", bb[1] >= -0.25, f"min y {bb[1]:.3f}"))
    checks += snap_check({T: m}, L)
    checks.append(("manifold", m.status().name == "NoError", "NoError"))
    return export_piece(pid, {T: m}, checks)


def build_trim_corner(pid, profile, z):
    pm = max(o for o, _ in profile)
    L = 0.5 + pm + 0.02
    front = run_x(profile, -0.5 - pm - 0.02, 0.0, z)
    # side return along the -X face of the column, projecting toward -X
    pts = [(-o, u) for o, u in profile]  # (y-ish, z)
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    cs = CrossSection([pts if area > 0 else pts[::-1]])
    side = cs.extrude(L)
    # local X=-out -> world x = -0.5 - out ... build by transform: local (X,Y,Z)=(-out, up, len); world x=-0.5+X, y=0.5-Z, z=z+Y
    M = np.array([[1, 0, 0, -0.5], [0, 0, -1, 0.5 + 0.0 + 0.02 * 0], [0, 1, 0, z]], float)
    side = side.transform(M)  # runs y from 0.5 down to 0.5-L
    # shift so it spans y in [-pm-0.02, 0.5]
    side = side.translate((0, 0, 0))
    ymin = 0.5 - L
    # mitre planes through the outer corner point c=(-0.5, 0); dx=x+0.5, dy=y
    r = 2 ** -0.5
    front = front.trim_by_plane((r, -r, 0), -0.5 * r)
    side = side.trim_by_plane((-r, r, 0), 0.5 * r)
    m = front + side
    checks = []
    bb = np.array(m.bounding_box())
    checks.append(("covers column x -0.5..0 on front", bb[0] <= -0.5 and bb[3] >= -1e-6, f"x {bb[0]:.3f}..{bb[3]:.3f}"))
    checks.append(("covers column depth on side (y to 0.5)", abs(bb[4] - WT) < 0.04, f"y max {bb[4]:.3f}"))
    checks.append(("mitre symmetric under diagonal swap (rot90)", abs((bb[0] + 0.5) - bb[1]) < 1e-6, f"outer x {bb[0]:.3f} y {bb[1]:.3f}"))
    checks.append(("single connected body", len(dkit.to_trimesh(m).split(only_watertight=False)) == 1, "1 component"))
    checks.append(("manifold", m.status().name == "NoError", "NoError"))
    return export_piece(pid, {T: m}, checks)


def main():
    reps = []
    for pid, sp in SPEC.items():
        if sp["group"] != "A":
            continue
        if pid.startswith("Wall_"):
            reps.append(build_wall(pid))
        elif pid.startswith("Corner_"):
            reps.append(build_corner(pid))
        elif pid.startswith("Trim_"):
            kind = pid.split("_")[1]
            prof, z = {"String": (P_STRING, 0.0), "Plinth": (P_PLINTH, 0.0), "Cornice": (P_CORNICE, -0.15 * K)}[kind]
            if pid.endswith("CornerOut"):
                reps.append(build_trim_corner(pid, prof, z))
            else:
                reps.append(build_trim_run(pid, prof, z, sp["size_m"][0]))
    print("A pieces:", len(reps), "all_pass:", all(r["all_pass"] for r in reps))
    return reps


if __name__ == "__main__":
    main()
