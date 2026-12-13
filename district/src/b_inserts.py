"""Group B: window / door inserts and glazing. Run: python3 district/src/b_inserts.py"""
import os
import random
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit  # noqa: E402
from dkit import (CrossSection, Manifold, box, MAT, W, I, T, GL, S, SPEC, arch_cs, on_face, export_piece,  # noqa: E402
                  check_bbox, load_piece, DROOT, ZUP_TO_YUP, textured, to_trimesh, from_trimesh)
from manifold3d import JoinType  # noqa: E402

XC = 1.5
GAP = 0.001          # outer edge inset from the opening outline
BAND = 0.06          # frame band
Y0, Y1 = 0.12, 0.22  # frame front / back face
GY0, GY1 = 0.165, 0.175  # glass slab
N = 7


def off(cs, d):
    return cs.offset(d, JoinType.Miter, 10.0)


def rect(u0, v0, u1, v1):
    return CrossSection([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])


def solid(cs, y0=Y0, y1=Y1):
    return on_face(cs, XC, y0, y1 - y0)


def union(cs_list):
    return dkit.G.cs_union(cs_list)


def opening_cs(op):
    return arch_cs(op["width"], op["spring"], op["apex"], op["sill"], n=N)


# ------------------------------------------------------------------ window
def window_parts(op):
    outer = off(opening_cs(op), -GAP)
    inner = off(outer, -BAND)
    ib = inner.bounds()  # (minx, miny, maxx, maxy)
    vb = ib[1]
    iw = ib[2] - ib[0]
    wl = (iw - 0.10) / 2
    spring_l = op["spring"] - 0.12
    uc = 0.05 + wl / 2
    lights = []
    for s in (-1, 1):
        lights.append(arch_cs(wl, spring_l, spring_l + 0.94 * wl, vb, n=6).translate((s * uc, 0)))
    cy, r = op["apex"] - 0.37, 0.17
    hole = CrossSection.circle(r, 12).translate((0, cy))
    stone = off(outer, -(BAND - 0.005)) - union(lights + [hole])
    h = (spring_l - vb) / 3.0
    bz = [vb + h, vb + 2 * h]
    lall = off(union(lights), 0.01)
    bars = union([rect(-0.7, z - 0.015, 0.7, z + 0.015) for z in bz]) ^ lall
    frame = outer - inner
    edges = [vb, bz[0] - 0.015, bz[0] + 0.015, bz[1] - 0.015, bz[1] + 0.015, 9.0]
    panes = []
    for li, L in enumerate(lights):
        for k in range(3):
            lo, hi = (vb, bz[0] - 0.015) if k == 0 else ((bz[0] + 0.015, bz[1] - 0.015) if k == 1 else (bz[1] + 0.015, 9.0))
            panes.append((f"L{li}C{k}", L ^ rect(-1, lo, 1, hi)))
    panes.append(("Rose", hole))
    return dict(outer=outer, inner=inner, frame=frame, stone=stone, bars=bars, panes=panes, lights=lights)


def jag(cs, rng):
    """Cut a random jagged polygon out of a pane, centred on its boundary."""
    b = cs.bounds()
    # pick a boundary-ish point: a corner of the bbox pulled inward
    cx = rng.choice([b[0], b[2]])
    cy = rng.choice([b[1], b[3]])
    cx = cx + (b[2] - b[0]) * 0.18 * (1 if cx == b[0] else -1)
    cy = cy + (b[3] - b[1]) * 0.12 * (1 if cy == b[1] else -1)
    pts = []
    k = 6
    for i in range(k):
        a = 2 * np.pi * i / k + rng.uniform(-0.2, 0.2)
        rad = rng.uniform(0.15, 0.26) if i % 2 == 0 else rng.uniform(0.05, 0.10)
        pts.append((cx + rad * np.cos(a), cy + rad * np.sin(a)))
    return cs - CrossSection([pts])


def glass_manifold(panes):
    ms = [solid(cs, GY0, GY1) for _, cs in panes if not cs.is_empty()]
    return Manifold.batch_boolean(ms, dkit.G._op("Add")) if ms else Manifold()


def broken_panes(panes, seed):
    rng = random.Random(seed)
    names = [n for n, _ in panes]
    order = names[:]
    rng.shuffle(order)
    missing = set(order[:3])      # 3 of 7 = 43%
    jagged = set(order[3:5])
    out = []
    for n, cs in panes:
        if n in missing:
            continue
        if n in jagged:
            cs = jag(cs, rng)
        out.append((n, cs))
    return out, sorted(missing), sorted(jagged)


# ------------------------------------------------------------------ wall stand-in / fit
def local_wall(pid_wall):
    sp = SPEC[pid_wall]
    op = sp["opening"]
    H = sp["size_m"][2]
    wall = box((0, 0, 0), (3, 0.5, H))
    cut = on_face(opening_cs(op), XC, -0.1, 0.7)
    return wall - cut


def wall_for(pid_wall):
    """A's GLB if present, else local stand-in. Returns (Manifold, source)."""
    p = os.path.join(DROOT, "builds", "A", f"SM_{pid_wall}.glb")
    if os.path.exists(p):
        try:
            nodes = load_piece(pid_wall)
            ms = []
            for m in nodes.values():
                m = m.copy()
                m.merge_vertices(merge_tex=True, merge_norm=True)
                m.update_faces(m.nondegenerate_faces())
                ms.append(from_trimesh(m))
            return Manifold.batch_boolean(ms, dkit.G._op("Add")), "A GLB"
        except Exception as e:  # noqa
            print("A GLB load failed, using stand-in:", e)
    return local_wall(pid_wall), "local stand-in (box minus arch cutter, kit.json numbers)"


def fit_checks(op, geo_all, wall_id, tag):
    chk = []
    wall, src = wall_for(wall_id)
    inter = (geo_all ^ wall) if False else (geo_all ^ wall)
    vol = inter.volume() if not inter.is_empty() else 0.0
    chk.append((f"no wall intersection ({tag})", vol < 1e-4, f"{vol:.2e} m3 vs {src}"))
    # gap: opening outline minus insert outline grown by 5 mm must be empty
    outer = off(opening_cs(op), -GAP)
    resid = opening_cs(op) - off(outer, 0.005)
    chk.append(("gap <= 5 mm to opening outline", resid.area() < 1e-6, f"residual area {resid.area():.2e}"))
    # outer within opening
    outside = outer - opening_cs(op)
    chk.append(("insert outline inside opening", outside.area() < 1e-6, f"outside area {outside.area():.2e}"))
    return chk, src


def bbox_xz(op):
    return [XC - op["width"] / 2 + GAP, None, op["sill"] + GAP], [XC + op["width"] / 2 - GAP, None, op["apex"] - GAP]


def snap_check(m, width=3.0):
    """Two copies at x and x+width: insert is narrower than the wall, so they must not overlap and must stay inside own bay."""
    b = np.array(m.bounding_box())
    ok = b[0] >= 0 and b[3] <= width
    return ("snap: insert inside its 3 m bay (neighbours meet wall-to-wall)", ok, f"x {b[0]:.3f}..{b[3]:.3f}")


def build_window(suffix, wall_id):
    pid = f"Win_2Light_{suffix}"
    op = SPEC[pid]["opening"]
    P = window_parts(op)
    wood = solid(P["frame"]) + solid(P["bars"], Y0 + 0.01, Y1 - 0.01)
    stone = solid(P["stone"])
    ok_lo, ok_hi = bbox_xz(op)
    allg = wood + stone
    checks = [("bbox vs opening", *check_bbox(allg, ok_lo, ok_hi, 0.0025)),
              ("one connected unit (wood)", wood.decompose().__len__() == 1, f"{len(wood.decompose())} bodies"),
              ("one connected unit (stone)", len(stone.decompose()) == 1, f"{len(stone.decompose())} bodies"),
              ("frame front face y=0.12", abs(np.array(allg.bounding_box())[1] - Y0) < 1e-4, "min y"),
              snap_check(allg)]
    wood_m = wood
    fc, src = fit_checks(op, allg, wall_id, pid)
    checks += fc
    # mullion width
    mb = (P["stone"] ^ rect(-0.2, op["sill"] + 0.3, 0.2, op["sill"] + 0.5)).bounds()
    checks.append(("mullion width 0.10 (+-1cm incl overlap)", abs((mb[2] - mb[0]) - 0.10) < 0.011, f"{mb[2]-mb[0]:.3f}"))
    rep = export_piece(pid, {W: wood_m, T: stone}, checks, notes=f"fit vs {src}")
    # glass
    gid = f"Win_2Light_Glass_{suffix}"
    gm = glass_manifold(P["panes"])
    inner_ok = all((cs - off(P["outer"], -BAND + 0.001)).area() < 1e-6 for _, cs in P["panes"])
    gb = np.array(gm.bounding_box())
    gchecks = [("glass inside frame plane (y in frame depth)", gb[1] >= Y0 and gb[4] <= Y1, f"y {gb[1]:.3f}..{gb[4]:.3f}"),
               ("glass inside inner opening", inner_ok, ""),
               ("glass thickness 0.01", abs(gb[4] - gb[1] - 0.01) < 1e-4, f"{gb[4]-gb[1]:.4f}"),
               ("glass vs wall intersection", (gm ^ wall_for(wall_id)[0]).volume() < 1e-4 if not (gm ^ wall_for(wall_id)[0]).is_empty() else True, "")]
    export_piece(gid, {GL: gm}, gchecks, notes="7 panes: 2x3 lights + rose")
    bid = f"Win_2Light_Glass_Broken_{suffix}"
    bp, missing, jagged = broken_panes(P["panes"], 7 if suffix == "G" else 11)
    bm = glass_manifold(bp)
    bb = np.array(bm.bounding_box())
    bchecks = [("glass inside frame plane (y in frame depth)", bb[1] >= Y0 and bb[4] <= Y1, f"y {bb[1]:.3f}..{bb[4]:.3f}"),
               ("panes missing ~40%", 0.35 <= len(missing) / 7 <= 0.5, f"missing {missing}, jagged {jagged}"),
               ("glass area < intact", bm.volume() < gm.volume(), f"{bm.volume():.4f} < {gm.volume():.4f}")]
    export_piece(bid, {GL: bm}, bchecks, notes=f"missing {missing}; jagged {jagged}")
    return rep


# ------------------------------------------------------------------ door
def build_door():
    pid = "Door_Front_G"
    op = SPEC[pid]["opening"]
    sill, spring = op["sill"], op["spring"]
    outer = off(opening_cs(op), -GAP)
    inner = off(outer, -BAND)
    frame = outer - inner
    ib = inner.bounds()
    uw = ib[2]
    tz0, tz1 = spring - 0.04, spring + 0.04
    transom_bar = rect(-uw - 0.01, tz0, uw + 0.01, tz1) ^ off(outer, -0.01)
    lb = sill + BAND
    leaf_cs = rect(-uw - 0.01, lb - 0.01, uw + 0.01, tz0 + 0.01)
    wood = solid(frame) + solid(transom_bar) + solid(leaf_cs, 0.14, 0.20)
    # raised panels, 0.02 proud of the leaf (y 0.12..0.14)
    panels = []
    for s in (-1, 1):
        c = s * 0.26
        panels.append(rect(c - 0.2, 1.22, c + 0.2, 2.02))
        panels.append(arch_cs(0.40, 2.60, 2.60 + 0.94 * 0.4, 2.14, n=6).translate((c, 0)))
    wood = wood + solid(union(panels), 0.12, 0.145)
    # iron: 2 straps on hinge side, ring knocker, pull handle
    straps = union([rect(-uw, z - 0.03, -0.02, z + 0.03) for z in (1.45, 2.55)])
    iron = solid(straps, 0.105, 0.145)
    iron = iron + solid(CrossSection.circle(0.022, 8).translate((0, 2.38)), 0.10, 0.145)
    ring = (CrossSection.circle(0.065, 8) - CrossSection.circle(0.045, 8)).translate((0, 2.31))
    iron = iron + solid(ring, 0.10, 0.118)
    iron = iron + solid(rect(0.47, 1.85, 0.50, 2.2), 0.10, 0.145)
    allg = wood + iron
    lo, hi = bbox_xz(op)
    checks = [("bbox vs opening", *check_bbox(allg, lo, hi, 0.0025)),
              ("one connected unit (wood)", len(wood.decompose()) == 1, f"{len(wood.decompose())} bodies"),
              ("each iron body fixed to the leaf (overlaps wood)", all(not (b ^ wood).is_empty() for b in iron.decompose()), f"{len(iron.decompose())} bodies"),
              ("threshold at z=1.0", abs(np.array(allg.bounding_box())[2] - (sill + GAP)) < 2e-3, "min z"),
              ("transom bar at z=spring", abs((tz0 + tz1) / 2 - spring) < 1e-6, ""),
              ("min y >= 0.10 (recessed)", np.array(allg.bounding_box())[1] >= 0.10 - 1e-6, ""),
              snap_check(allg)]
    fc, src = fit_checks(op, allg, "Wall_Door_3m_G", pid)
    checks += fc
    rep = export_piece(pid, {W: wood, I: iron}, checks, notes=f"fit vs {src}")
    tg = (inner ^ rect(-1, tz1 - 0.02, 1, 9.0))
    gm = solid(tg, GY0, GY1)
    gb = np.array(gm.bounding_box())
    export_piece("Door_Front_Glass_G", {GL: gm},
                 [("glass inside frame plane", gb[1] >= Y0 and gb[4] <= Y1, f"y {gb[1]:.3f}..{gb[4]:.3f}"),
                  ("glass above transom bar", gb[2] >= tz1 - 0.021, f"min z {gb[2]:.3f}")],
                 notes="pointed transom light")
    return rep


# ------------------------------------------------------------------ review assembly
def wall_mesh(pid_wall):
    w, _ = wall_for(pid_wall)
    return textured(to_trimesh(w), MAT[S], crease_deg=30.0)


def review():
    sc = trimesh.Scene()
    k = [0]

    def add(mesh, M):
        mm = mesh.copy()
        mm.apply_transform(M)
        sc.add_geometry(mm, node_name=f"n{k[0]}", geom_name=f"n{k[0]}", transform=ZUP_TO_YUP)
        k[0] += 1

    def put(pid, M):
        for n, m in load_piece(pid).items():
            add(m, M)

    TM = dkit.place_matrix
    layout = [  # (x, z, wall, [inserts])
        (0, 0, "Wall_Window_3m_G", ["Win_2Light_G", "Win_2Light_Glass_G"]),
        (3, 0, "Wall_Door_3m_G", ["Door_Front_G", "Door_Front_Glass_G"]),
        (6, 0, "Wall_Window_3m_G", ["Win_2Light_G", "Win_2Light_Glass_Broken_G"]),
        (0, 4.5, "Wall_Window_3m_U", ["Win_2Light_U", "Win_2Light_Glass_U"]),
        (3, 4.5, "Wall_Window_3m_U", ["Win_2Light_U", "Win_2Light_Glass_Broken_U"]),
    ]
    for x, z, w, ins in layout:
        add(wall_mesh(w), TM(x, 0, z))
        for p in ins:
            put(p, TM(x, 0, z))
    path = os.path.join(DROOT, "builds", "review", "B_assembly.glb")
    sc.export(path)
    print("review ->", path)


if __name__ == "__main__":
    for s, w in (("G", "Wall_Window_3m_G"), ("U", "Wall_Window_3m_U")):
        build_window(s, w)
    build_door()
    review()
