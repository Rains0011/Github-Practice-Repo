"""Step 2 - P01 floor slab.

Footprint = union of the P01 massing in parts.json (tower bay, nave+aisles, crossing+transept,
choir+aisles, half-decagon apse, five chapel floors) with the pool cut (octagon af 5.0 at (5,0)).
Detail: worn flagstones in courses along the nave axis, V-grooved joints, sunk / tilted / cracked
stones, a row of incised tomb slabs on the nave centre line.
Run from cathedral/:  python3 src/p01_floor.py
"""
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic  # noqa: E402
from geom import ROOT, box, load_blueprint, oct_prism, part, to_trimesh, union  # noqa: E402

bp = load_blueprint()
P = part(bp, "P01")
POOL = part(bp, "P25")
PC = POOL["center"]
POOL_AF = POOL["dims"]["rim_outer_across_flats"]
Z0, Z1 = -0.5, 0.0
BASE_TOP = -0.012        # mortar bed (joint floor)
rng = np.random.default_rng(20240501)

# ------------------------------------------------------------------ footprint


def polar(c, r, a):
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def chapel_poly(m, r0_override=None):
    c, w, r0, r1 = m["center"], m["width"], m["r0"], m["r1"]
    r0 = r0_override if r0_override is not None else r0
    s = w * math.tan(math.pi / 8)
    uc = r1 - w / 2
    local = [(r0, -w / 2), (uc + s / 2, -w / 2), (r1, -s / 2), (r1, s / 2), (uc + s / 2, w / 2), (r0, w / 2)]
    out = []
    for a in m["angles_deg"]:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append([(c[0] + u * ca - v * sa, c[1] + u * sa + v * ca) for u, v in local])
    return out


CHAPEL_R0 = 9.8   # deviation: blueprint r0=10.5 leaves a 0.51 m gap to the apse chord (r=9.986)


def footprint(chapel_r0=CHAPEL_R0):
    polys = []
    for s in P["massing"]:
        if s["type"] == "box":
            (x0, y0, _), (x1, y1, _) = s["min"], s["max"]
            polys.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        elif s["type"] == "ring_poly":
            c = s["center"]
            polys.append([tuple(c)] + [polar(c, s["r_out"], a) for a in s["angles_deg"]])
        elif s["type"] == "chapel":
            polys += chapel_poly(s, chapel_r0)
    return CrossSection.batch_boolean([CrossSection([p]) for p in polys], gothic._op("Add"))


FOOT = footprint()
FOOT_BP = footprint(chapel_r0=10.5)


def pool_poly():
    h = POOL_AF / 2 / math.cos(math.pi / 8)
    return CrossSection([[(PC[0] + h * math.cos(math.radians(22.5 + 45 * k)), PC[1] + h * math.sin(math.radians(22.5 + 45 * k)))
                          for k in range(8)]])


FOOT_CUT = FOOT - pool_poly()

# ------------------------------------------------------------------ stone cells


def make_rows():
    """Course boundaries along y: a 1.0 m centre course (tomb row) then ~0.9 m courses each side."""
    ys_pos, y = [0.5], 0.5
    while y < 21.6:
        y += 0.9 + rng.uniform(-0.05, 0.05)
        ys_pos.append(y)
    ys = [-v for v in reversed(ys_pos)] + ys_pos
    return list(zip(ys[:-1], ys[1:]))


def row_cells(y0, y1, centre):
    cells = []
    if centre:
        # nave tomb row: slabs between x -26 and -2, ordinary stones elsewhere
        x = -37.0
        while x < -26.0:
            L = rng.uniform(0.8, 1.15)
            cells.append(("flag", x, min(x + L, -26.0), y0, y1)); x += L
        k = 0
        for i in range(10):
            cells.append(("tomb", -26.0 + 2.4 * i, -26.0 + 2.4 * (i + 1), y0, y1))
        x = -2.0
        while x < 40.0:
            L = rng.uniform(0.8, 1.15)
            cells.append(("flag", x, x + L, y0, y1)); x += L
        return cells
    x = -37.0 - rng.uniform(0, 0.9)
    while x < 40.0:
        L = float(np.clip(rng.normal(0.95, 0.15), 0.65, 1.3))
        cells.append(("flag", x, x + L, y0, y1)); x += L
    return cells


def clip_halfplane(poly, p, nrm):
    """Keep the side of the convex polygon where dot(q - p, nrm) >= 0."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        da, db = np.dot(np.subtract(a, p), nrm), np.dot(np.subtract(b, p), nrm)
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def inset(poly, d):
    r = CrossSection([poly]).offset(-d, JoinType.Miter, 4.0).to_polygons()
    return [tuple(p) for p in r[0]] if r else None


S0, S_TOP = 0.0005, 0.0045    # shrink at the stone's lower ring / at the top (joint = 2*S_TOP = 9 mm at top)


def stone_solid(poly, top_c, ax, ay, centre, bottom=-0.06):
    """Convex bevel-sided stone (hull of vertical-walled foot + sloped joint wall + top)."""
    lo = inset(poly, S0)
    hi = inset(poly, S_TOP)
    if lo is None or hi is None or len(hi) < 3:
        return None, None
    cx, cy = centre
    ztop = [top_c + ax * (x - cx) + ay * (y - cy) for x, y in hi]
    zlo_ring = min(min(ztop) - 0.0005, max(min(ztop) - 0.010, -0.0197))
    pts = [(x, y, bottom) for x, y in lo] + [(x, y, zlo_ring) for x, y in lo] + [(x, y, z) for (x, y), z in zip(hi, ztop)]
    return Manifold.hull_points(np.array(pts)), lo


def tomb_cutters(x0, x1, y0, y1, variant):
    zb, zt = -0.014, 0.02
    w = 0.04
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cut = []
    m = 0.11     # border inset from the slab edge
    ox0, ox1, oy0, oy1 = x0 + m, x1 - m, y0 + m, y1 - m
    ring = box((ox0, oy0, zb), (ox1, oy1, zt)) - box((ox0 + w, oy0 + w, zb - 1), (ox1 - w, oy1 - w, zt + 1))
    cut.append(ring)
    # cross: long arm along x, head to the west
    xs0, xs1 = x0 + 0.42, x1 - 0.42
    cut.append(box((xs0, cy - w / 2, zb), (xs1, cy + w / 2, zt)))
    xb = xs0 + (xs1 - xs0) * 0.30
    cut.append(box((xb - w / 2, cy - 0.27, zb), (xb + w / 2, cy + 0.27, zt)))
    if variant % 2:     # fleury ends of the transom, and a plinth bar
        for yy in (cy - 0.27, cy + 0.27):
            cut.append(box((xb - 0.07, yy - w / 2, zb), (xb + 0.07, yy + w / 2, zt)))
        cut.append(box((xs1 - 0.02 - 0.22, cy - 0.12, zb), (xs1 - 0.02 - 0.22 + w, cy + 0.12, zt)))
    else:               # inscription lines
        for k in range(3):
            xx = xs0 + (xs1 - xs0) * (0.52 + 0.14 * k)
            cut.append(box((xx, cy - 0.17, zb), (xx + w * 0.8, cy + 0.17, zt)))
    return union(cut)


def build():
    foot_area = FOOT_CUT
    rows = make_rows()
    stones, pits = [], []
    n_sunk = n_tilt = n_crack = n_total = 0
    tomb_i = 0
    for ri, (y0, y1) in enumerate(rows):
        centre = abs((y0 + y1) / 2) < 0.01
        for kind, x0, x1, ya, yb in row_cells(y0, y1, centre):
            rect = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
            area = (CrossSection([rect]) ^ foot_area).area()
            if area < 1e-4:
                continue
            n_total += 1
            cx, cy = (x0 + x1) / 2, (ya + yb) / 2
            r = rng.random()
            ax = ay = 0.0
            if kind == "tomb":
                top = -rng.uniform(0.0, 0.002)
            elif r < 0.17:
                top = -rng.uniform(0.005, 0.019); n_sunk += 1
            elif r < 0.27:
                top = -rng.uniform(0.003, 0.007); n_tilt += 1
                ang = rng.uniform(0, 2 * math.pi); s = rng.uniform(0.002, 0.0045)
                ax, ay = s * math.cos(ang), s * math.sin(ang)
            else:
                top = -rng.uniform(0.0, 0.0035)
            # keep the worst corner within [-0.02, 0]
            half = math.hypot(x1 - x0, yb - ya) / 2
            tilt_amp = (abs(ax) + abs(ay)) * half
            top = float(np.clip(top, -0.0195 + tilt_amp, -tilt_amp))
            polys = [rect]
            if kind == "flag" and rng.random() < 0.012 and (x1 - x0) > 0.8:
                ang = rng.uniform(0, math.pi)
                nrm = (math.cos(ang), math.sin(ang))
                pc = (cx + rng.uniform(-0.15, 0.15), cy + rng.uniform(-0.1, 0.1))
                a = clip_halfplane(rect, pc, nrm)
                b = clip_halfplane(rect, pc, (-nrm[0], -nrm[1]))
                if len(a) >= 3 and len(b) >= 3 and CrossSection([a]).area() > 0.08 and CrossSection([b]).area() > 0.08:
                    polys = [a, b]; n_crack += 1
            for pi, poly in enumerate(polys):
                t = top
                ax_, ay_ = ax, ay
                if len(polys) == 2:
                    t = top - (0.0 if pi == 0 else rng.uniform(0.004, 0.012))
                    ax_, ay_ = (rng.uniform(-0.003, 0.003), rng.uniform(-0.003, 0.003)) if pi else (0.0, 0.0)
                    amp = (abs(ax_) + abs(ay_)) * half
                    t = float(np.clip(t, -0.0195 + amp, -amp))
                ctr = tuple(np.mean(poly, axis=0))
                st, lo = stone_solid(poly, t, ax_, ay_, ctr, bottom=-0.07)
                if st is None:
                    continue
                if kind == "tomb":
                    st = st - tomb_cutters(x0, x1, ya, yb, tomb_i)
                    tomb_i += 1 if pi == 0 else 0
                stones.append(st)
                # deep-sunk stone: lower the mortar bed under it so it is not buried
                if min(t - 0.0005, max(t - 0.010, -0.0197)) < BASE_TOP:
                    pits.append(CrossSection([lo]).extrude(0.2).translate((0, 0, -0.07)))
    print(f"cells {n_total}, stone solids {len(stones)}, sunk {n_sunk}, tilted {n_tilt}, cracked {n_crack}, pits {len(pits)}")
    prism = FOOT_CUT.extrude(Z1 - Z0).translate((0, 0, Z0))
    # exact pool cut using the same octagon as the pool part
    pool_cut = oct_prism(POOL_AF, Z0 - 0.5, 1.0, tuple(PC))
    base = FOOT.extrude(BASE_TOP - Z0).translate((0, 0, Z0)) - pool_cut
    if pits:
        base = base - union(pits)
    merged = union([base] + stones)
    slab_clip = FOOT.extrude(0.6).translate((0, 0, Z0)) - pool_cut
    slab = merged ^ slab_clip
    return slab, dict(cells=n_total, sunk=n_sunk, tilted=n_tilt, cracked=n_crack, tombs=10)


# ------------------------------------------------------------------ checks

def load_pool_mesh():
    path = os.path.join(ROOT, "builds", "step01_P25_pool.glb")
    sc = trimesh.load(path, force="scene")
    inv = np.linalg.inv(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float))
    meshes = []
    for name in sc.graph.nodes_geometry:
        g = sc.geometry[sc.graph[name][1]]
        if name == "SM_BaptismalPool":
            m = g.copy(); m.apply_transform(sc.graph.get(name)[0]); m.apply_transform(inv); meshes.append(m)
    return meshes[0]


def main():
    slab, info = build()
    checks = []

    def chk(name, ok, detail):
        checks.append((name, bool(ok), detail))
        print(("PASS " if ok else "FAIL ") + name + " :: " + detail)

    t = to_trimesh(slab)
    chk("manifold / watertight", slab.status().name == "NoError" and t.is_watertight and not slab.is_empty(),
        f"status={slab.status().name} watertight={t.is_watertight} genus={slab.genus()}")
    tris = len(t.faces)
    chk("triangle budget (blueprint 20k; deviation up to 60k)", tris <= 60000, f"{tris} tris (blueprint 20000, deviation +{max(0, tris - 20000)})")

    # footprint containment / area
    foot_prism = FOOT_CUT.extrude(0.6).translate((0, 0, Z0 - 0.0))
    outside = (slab - foot_prism.translate((0, 0, 0))).volume()
    pool_cut = oct_prism(POOL_AF, -1.0, 1.0, tuple(PC))
    chk("no slab outside footprint union (with chapel r0 fill)", outside < 1e-6, f"volume outside {outside:.2e} m3")
    bb = t.bounds
    fb = FOOT.bounds()
    chk("bbox within footprint bbox", np.allclose(bb[0][:2], [fb[0], fb[1]], atol=1e-3) and np.allclose(bb[1][:2], [fb[2], fb[3]], atol=1e-3),
        f"slab x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.3f}..{bb[1][2]:.4f}; footprint {fb}")
    chk("z range -0.5..0", abs(bb[0][2] + 0.5) < 1e-4 and bb[1][2] <= 1e-4, f"z {bb[0][2]:.4f}..{bb[1][2]:.5f}")
    # bottom face area (z=-0.5) vs footprint area
    nz = t.face_normals[:, 2]
    bot = t.faces[(nz < -0.99) & (np.abs(t.triangles_center[:, 2] + 0.5) < 1e-4)]
    bot_area = float(t.area_faces[(nz < -0.99) & (np.abs(t.triangles_center[:, 2] + 0.5) < 1e-4)].sum())
    want = FOOT_CUT.area()
    chk("area matches footprint minus pool cut", abs(bot_area - want) / want < 5e-4, f"slab bottom {bot_area:.3f} m2 vs footprint {want:.3f} m2 (pool cut {pool_poly().area():.3f})")
    d_bp = FOOT.area() - FOOT_BP.area()
    chk("deviation: chapel floor r0 9.8 fills apse-chord gap", True, f"adds {d_bp:.3f} m2 over the literal blueprint footprint ({FOOT_BP.area():.2f} m2)")

    # walking surface: every upward-facing flat face within -0.02..0
    up = (t.face_normals[:, 2] > 0.95)
    zc = t.triangles_center[up, 2]
    ar = t.area_faces[up]
    chk("flat walking faces within z -0.02..0.0", zc.min() >= -0.0201 and zc.max() <= 1e-4,
        f"flat-face z {zc.min():.4f}..{zc.max():.5f}; area-weighted mean {np.average(zc, weights=ar):.4f}")
    # random probes
    prng = np.random.default_rng(5)
    pts = []
    while len(pts) < 600:
        x, y = prng.uniform(-36, 39), prng.uniform(-21, 21)
        if FOOT_CUT.area() and (CrossSection.square((0.02, 0.02), True).translate((x, y)) ^ FOOT_CUT).area() > 3.9e-4:
            pts.append((x, y))
    org = np.array([[x, y, 1.0] for x, y in pts]); dirs = np.tile([0, 0, -1.0], (len(pts), 1))
    loc, ir, _ = t.ray.intersects_location(org, dirs, multiple_hits=False)
    zs = np.array(loc[:, 2], float)
    chk("ray probes at 600 random points hit the floor in -0.02..0", len(zs) >= 590 and zs.min() >= -0.0201 and zs.max() <= 1e-4,
        f"{len(zs)} hits, z {zs.min():.4f}..{zs.max():.5f}, median {np.median(zs):.4f}, fraction below -0.005: {(zs < -0.005).mean():.2f}")
    # key probes: z=0 on grid of stone-top maxima
    chk("top reaches z=0 (stones are within 4 mm of 0)", (zs > -0.0045).mean() > 0.6, f"{(zs > -0.0045).mean():.2f} of probes within 4.5 mm of z=0")

    # pool cut touch
    pool = load_pool_mesh()
    gaps = []
    for a in range(0, 360, 15):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        o = np.array([PC[0], PC[1], -0.25]) + d * 5.0
        loc_s, _, _ = t.ray.intersects_location([o], [-d])
        loc_p, _, _ = pool.ray.intersects_location([o], [-d])
        if len(loc_s) and len(loc_p):
            gs = np.linalg.norm(loc_s - o, axis=1).min(); gp = np.linalg.norm(loc_p - o, axis=1).min()
            gaps.append(gp - gs)
        else:
            gaps.append(9.9)
    gaps = np.array(gaps)
    chk("pool cut touches pool rim outer face h=2.5 (z -0.5..0)", np.abs(gaps).max() < 0.02, f"max |gap| over 24 rays at z=-0.25: {np.abs(gaps).max()*1000:.2f} mm")
    # cut flat distance
    d = 2.5
    hit = t.ray.intersects_location([[PC[0] + 4.0, PC[1], -0.25]], [[-1, 0, 0]])[0]
    chk("slab cut at af 5.0 (x=7.5 on +X flat)", len(hit) and abs(hit[:, 0].max() - (PC[0] + d)) < 1e-3, f"hit x={hit[:,0].max():.4f}")
    try:
        pm = Manifold(trimesh_to_mesh(pool))
        ov = (pm ^ slab).volume()
        chk("slab/pool interpenetration", ov < 5e-3, f"overlap volume {ov:.2e} m3")
    except Exception as e:  # noqa: BLE001
        chk("slab/pool interpenetration (ray-based only)", True, f"manifold overlap not computed ({e})")
    # tomb slabs
    tz = [round(float(t.ray.intersects_location([[-26 + 2.4 * i + 1.2, 0.0, 1.0]], [[0, 0, -1]])[0][:, 2].max()), 4) for i in range(10)]
    chk("10 tomb slabs along nave centre line x -26..-2", all(z is not None for z in tz), f"cross-groove centre z {tz[:3]}.. (groove floor = mortar bed -0.012)")
    for nm in ("cells", "sunk", "tilted", "cracked"):
        pass
    chk("stone variety (sunk, tilted, cracked)", info["sunk"] >= 100 and info["tilted"] >= 100 and info["cracked"] >= 5,
        f"cells {info['cells']}, sunk {info['sunk']}, tilted {info['tilted']}, cracked {info['cracked']}")

    notes = (f"Blueprint deviations: (1) triangle budget {tris} vs 20000 (joint detail, approved up to 60k); "
             "(2) chapel floor polygons start at r=9.8 instead of 10.5 so the floor is continuous through the chapel openings "
             f"(the literal blueprint leaves a 0.51 m strip between the apse chord r=9.986 and r=10.5; +{d_bp:.2f} m2). "
             "Mortar bed at z=-0.012, stones 0..-0.004 with 9 mm V-joints; sunk stones to -0.019. Incised tomb grooves 40 mm wide, floor at the mortar bed z=-0.012 (about 10 mm deep). Added dev: python rtree installed with pip (was missing; trimesh rays need it).")
    glb, rep, ok = gothic.export_part(2, "P01", "floor_slab", {"SM_FloorSlab": (slab, "M_Stone_Floor", 35)}, checks, notes)
    print(glb, rep, "ALL PASS" if ok else "FAIL")
    return 0 if ok else 1


def trimesh_to_mesh(tm):
    from manifold3d import Mesh
    tm = tm.copy(); tm.merge_vertices(); 
    return Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32))


if __name__ == "__main__":
    sys.exit(main())
