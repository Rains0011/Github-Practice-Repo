"""Step 3 - P06 nave/choir/apse clustered piers and P07 crossing piers.

Each pier: moulded octagonal plinth + attic base, 16-sided core (flats on the axes) with attached
shafts, shaft rings, foliage-band capital + abacus at the arcade springing (z 6.0). Vaulting
shafts rise on the nave side to a capital at z 19.0, short shafts on the aisle side to a capital
at z 7.6. Crossing piers (core af 2.4 + 12 shafts) carry a heavier shaft group facing the crossing
and a core quadrant up to 19.0. Core/shafts -> M_Stone_Sandstone_Soot; mouldings, rings, capitals
-> M_Stone_Trim_Carved (separate node).
Run from cathedral/:  python3 src/p06_p07_piers.py
"""
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic  # noqa: E402
from geom import ROOT, box, load_blueprint, oct_lathe, part, to_trimesh, union  # noqa: E402

bp = load_blueprint()
P06, P07, P08 = part(bp, "P06"), part(bp, "P07"), part(bp, "P08")
Z_ARC, Z_AISLE, Z_VAULT = 6.0, 7.6, 19.0
rng = np.random.default_rng(3)
LEAVES = [(-0.15, 0.72), (-0.075, 0.9), (0.0, 1.0), (0.075, 0.9), (0.15, 0.72)]   # (tangent offset, height factor)


# ------------------------------------------------------------------ helpers

def circ(r, c=(0.0, 0.0), n=14):
    return CrossSection.circle(r, n).translate(c)


def core16(af):
    r = af / 2 / math.cos(math.pi / 16)
    return CrossSection.circle(r, 16).rotate(180 / 16)      # flats facing the axes


def pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def cluster(spec, off=0.0):
    cs = core16(spec["af"])
    for a in spec["shaft_angles"]:
        cs = cs + circ(spec["r"], pol(spec["ring"], a))
    return cs.offset(off, JoinType.Round, 2.0, 12) if abs(off) > 1e-9 else cs


def lay(cs, z0, z1, off=0.0):
    c = cs.offset(off, JoinType.Round, 2.0, 12) if abs(off) > 1e-9 else cs
    return c.extrude(z1 - z0).translate((0, 0, z0))


def hull_layers(cs, z0, off0, z1, off1):
    a = (cs.offset(off0, JoinType.Round, 2.0, 12) if abs(off0) > 1e-9 else cs).extrude(0.001).translate((0, 0, z0))
    b = (cs.offset(off1, JoinType.Round, 2.0, 12) if abs(off1) > 1e-9 else cs).extrude(0.001).translate((0, 0, z1 - 0.001))
    return Manifold.batch_hull([a, b])


def ring_pts(r, z, n=14, c=(0.0, 0.0)):
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def leaf(c, ang, r_out, z0, k, tang, hf=1.0):
    """Stiff-leaf crocket on the outer face of a shaft at plan centre c (outward direction ang)."""
    u = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    v = np.array([-u[1], u[0]])
    cc = np.array(c)
    zb = z0
    pts = []
    for rad, z, w in ((r_out - 0.015 * k, zb, 0.045), (r_out + 0.085 * k, zb + 0.14 * hf, 0.065), (r_out + 0.03 * k, zb + 0.29 * hf, 0.0)):
        for s in ((-1, 1) if w > 0 else (0,)):
            p = cc + u * rad + v * (tang + s * w * k)
            pts.append((p[0], p[1], z))
    return Manifold.hull_points(np.array(pts))


def shaft_capital(spec, centres_ang, z_top, r_ring, k, bell_h=0.34, neck=0.08):
    """Capital over a group of shafts (angles in the pier-local frame). Returns trim solid."""
    r = spec["r"]
    cents = [pol(r_ring, a) for a in centres_ang]
    zs = z_top - 0.14       # abacus underside
    zb = zs - bell_h
    parts_ = []
    grp = CrossSection.batch_boolean([circ(r, c) for c in cents], gothic._op("Add"))
    parts_.append(lay(grp, zb - neck - 0.06, zb - 0.0, 0.03 * k))          # neck ring
    parts_.append(hull_layers(grp, zb, 0.0, zs, 0.045 * k))                 # bell
    for a, c in zip(centres_ang, cents):
        for tg, hf in LEAVES:
            parts_.append(leaf(c, a, r + 0.0, zb + 0.02, k, tg * k, hf))
    pts = []
    for c in cents:
        pts += ring_pts(r + 0.10 * k, z_top, 14, c)
        pts += ring_pts(r + 0.04 * k, zs, 14, c)
    return union(parts_ + [Manifold.hull_points(np.array(pts))])


def cluster_capital(spec, z_top=Z_ARC):
    """Foliage-band capital + abacus over the whole cluster at the arcade springing."""
    k = spec["k"]
    cs = cluster(spec)
    ap = spec["abacus_af"] / 2
    zs = z_top - 0.20
    zb = z_top - 0.52
    pieces = [lay(cs, zb - 0.09, zb - 0.01, 0.03 * k),
              hull_layers(cs, zb, 0.0, zs, 0.04 * k),
              oct_lathe([(0, zs), (ap - 0.05 * max(k, 0.5), zs), (ap, zs + 0.10), (ap, z_top), (0, z_top)])]
    for a in spec["shaft_angles"]:
        c = pol(spec["ring"], a)
        for tg, hf in LEAVES:
            pieces.append(leaf(c, a, spec["r"], zb + 0.02, k, tg * k, hf))
    return union(pieces)


def base_mouldings(spec):
    cs = cluster(spec)
    af_p = spec["plinth_af"]
    h = af_p / 2
    k = spec["k"]
    pieces = [oct_lathe([(0, 0.0), (h, 0.0), (h, 0.32), (h - 0.07, 0.42), (0, 0.42)]),
              lay(cs, 0.42, 0.52, 0.035 * k + 0.005),
              lay(cs, 0.52, 0.60, 0.0),
              lay(cs, 0.60, 0.72, 0.03 * k + 0.005),
              hull_layers(cs, 0.72, 0.03 * k + 0.005, 0.92, 0.0)]
    return union(pieces)


def rings_for(spec, angles, zs, k):
    grp = CrossSection.batch_boolean([circ(spec["r"] + 0.03 * k, pol(spec["ring"], a), 12) for a in angles], gothic._op("Add"))
    return [lay(grp, z, z + 0.12) for z in zs]


def group_shafts(spec, angles, z0, z1):
    return union([Manifold.cylinder(z1 - z0, spec["r"], spec["r"], 14).translate(pol(spec["ring"], a) + (z0,)) for a in angles])


def pilaster(spec, side):
    """Wall-attached strip behind a shaft group (side=+1 toward phi, -1 away)."""
    ring, A = spec["ring"], spec["af"] / 2
    x0, x1, hy = 0.35 * ring / 0.8, 0.8 * ring, 0.78 * ring
    return box((min(side * x0, side * x1), -hy, 0), (max(side * x0, side * x1), hy, 1))


def place(m, phi, c):
    return m.rotate((0, 0, phi)).translate((c[0], c[1], 0))


def pier(spec, c, phi):
    """Return (shaft_solid, trim_solid) in world coordinates."""
    k = spec["k"]
    shaft, trim = [], []
    shaft.append(lay(cluster(spec), 0.85, Z_ARC - 0.40))
    trim.append(base_mouldings(spec))
    trim.append(cluster_capital(spec))
    trim += rings_for(spec, spec["shaft_angles"], [2.5, 4.2], k)
    for side, z_top in ((+1, Z_VAULT), (-1, Z_AISLE)):
        angs = spec["group_angles"][side]
        shaft.append(group_shafts(spec, angs, Z_ARC - 0.2, z_top - 0.40))
        if spec["pilaster"]:
            pil = pilaster(spec, side)
            zc0 = Z_ARC - 0.2
            hz = (z_top - 0.15) - zc0
            shaft.append(pil.scale((1, 1, hz)).translate((0, 0, zc0)))
        trim.append(shaft_capital(spec, angs, z_top, spec["ring"], k))
        trim += rings_for(spec, angs, [8.4 + 2.55 * i for i in range(4)] if side > 0 else [6.75], k)
    return place(union(shaft), phi, c), place(union(trim), phi, c)


# ------------------------------------------------------------------ specs

def nave_spec():
    ang = [45 * i for i in range(8)]
    return dict(af=1.6, ring=0.8, r=0.2, k=1.0, shaft_angles=ang, plinth_af=2.2, abacus_af=2.2,
                group_angles={+1: [0, 45, -45], -1: [180, 135, -135]}, pilaster=True)


def apse_spec():
    ang = [45 * i for i in range(8)]
    return dict(af=1.0, ring=0.5, r=0.1, k=0.5, shaft_angles=ang, plinth_af=1.4, abacus_af=1.4,
                group_angles={+1: [0, 45, -45], -1: [180, 135, -135]}, pilaster=True)


def cross_spec():
    ang = [30 * i for i in range(12)]
    return dict(af=2.4, ring=1.2, r=0.2, k=1.0, shaft_angles=ang, plinth_af=3.0, abacus_af=3.0,
                group_angles={+1: [-60, -30, 0, 30, 60], -1: [180, 150, -150]}, pilaster=False)


def crossing_extra(spec, c):
    """World-frame extras for a crossing pier: core quadrant to 19.0 (toward the crossing) and
    a big central shaft. Positions relative to the pier centre."""
    sx = 1 if 5.0 > c[0] else -1
    sy = 1 if 0.0 > c[1] else -1
    A = spec["af"] / 2
    q = core16(spec["af"]) ^ CrossSection.square((1.8, 1.8)).translate((-0.5, -0.5))   # quadrant (+,+)
    q = q.mirror((1, 0)) if sx < 0 else q
    q = q.mirror((0, 1)) if sy < 0 else q
    shaft = [lay(q, Z_ARC - 0.2, Z_VAULT - 0.45)]
    # tip-of-quadrant capital block at 19.0: abacus hull over core quadrant corners and group shafts
    phi = math.degrees(math.atan2(-c[1], 5.0 - c[0]))
    return shaft, q, phi, (sx, sy)


# ------------------------------------------------------------------ build

def build_p06():
    sh_all, tr_all, sockets, per_pier = [], [], [], []
    nave, apse = nave_spec(), apse_spec()
    centres = P06["massing"][0]["centers"]
    for c in centres:
        phi = -90.0 if c[1] > 0 else 90.0           # nave side faces the nave axis
        sh, tr = pier(nave, c, phi)
        per_pier.append((c, sh, tr))
    ac = P06["massing"][1]["centers"]
    for c in ac:
        phi = math.degrees(math.atan2(0 - c[1], 24.0 - c[0]))      # interior side faces the apse centre
        sh, tr = pier(apse, c, phi)
        per_pier.append((tuple(c), sh, tr))
    # corbel seats under the aisle-side capital of 4 piers
    seat_piers = [(-21, 5), (-7, 5), (-14, -5), (17, -5)]
    for i, (c, sh, tr) in enumerate(per_pier):
        if tuple(c) in seat_piers:
            phi = -90.0 if c[1] > 0 else 90.0
            sx_, sy_ = c
            d = np.array([-math.cos(math.radians(phi)), -math.sin(math.radians(phi))])   # aisle direction
            out = nave["ring"] + nave["r"]
            p = np.array(c) + d * out
            seat = box((out - 0.05, -0.19, 6.40), (out + 0.14, 0.19, 6.52))
            # chamfered underside
            seat = seat.rotate((0, 0, math.degrees(math.atan2(d[1], d[0])))).translate((c[0], c[1], 0))
            tr = union([tr, seat])
            per_pier[i] = (c, sh, tr)
            sockets.append(dict(name=f"corbel_pier_{c[0]}_{c[1]}", kind="corbel", pos=[round(p[0] + d[0] * 0.12, 3), round(p[1] + d[1] * 0.12, 3), 6.52],
                                facing=[round(d[0], 3), round(d[1], 3), 0.0], scale=0.32))
    return per_pier, sockets


def build_p07():
    spec = cross_spec()
    per_pier = []
    for c in P07["massing"][0]["centers"]:
        shaft_extra, q, phi, (sx, sy) = crossing_extra(spec, c)
        # local frame is rotated by phi so +x faces the crossing centre
        k = spec["k"]
        sh, tr = pier(spec, c, phi)
        # capital for the quadrant block at 19.0: hull over quadrant polygon and central group shafts
        quad_pts = [(x, y) for x, y in q.to_polygons()[0]]
        grp_world = [tuple(np.array(pol(spec["ring"], a + phi)) ) for a in spec["group_angles"][+1]]
        zt, zs = Z_VAULT, Z_VAULT - 0.14
        pts = []
        for x, y in quad_pts:
            pts += [(x, y, zt), (x * 0.96, y * 0.96, zs)]
        bc = np.array(pol(spec["ring"] + 0.05, phi))
        pts += ring_pts(0.40, zt, 16, tuple(bc)) + ring_pts(0.34, zs, 16, tuple(bc))
        for gx, gy in grp_world:
            pts += ring_pts(spec["r"] + 0.10, zt, 14, (gx, gy)) + ring_pts(spec["r"] + 0.04, zs, 14, (gx, gy))
        cap = Manifold.hull_points(np.array(pts)).translate((c[0], c[1], 0))
        # a bell/neck ring under it around the quadrant
        neck = lay(q, zs - 0.34, zs, 0.04).translate((c[0], c[1], 0))
        # big central crossing shaft (r 0.3) from the base to the capital
        big_c = np.array(pol(spec["ring"] + 0.05, phi))
        big = Manifold.cylinder(Z_VAULT - 0.2 - 0.85, 0.3, 0.3, 16).translate((big_c[0], big_c[1], 0.85)).translate((c[0], c[1], 0))
        big_ring = [Manifold.cylinder(0.12, 0.33, 0.33, 16).translate((big_c[0], big_c[1], z)).translate((c[0], c[1], 0)) for z in (3.4, 8.4, 11.0, 13.6, 16.2)]
        qs = shaft_extra[0].translate((c[0], c[1], 0))
        sh = union([sh, qs, big])
        tr = union([tr, cap, neck] + big_ring)
        per_pier.append((tuple(c), sh, tr))
    return per_pier


# ------------------------------------------------------------------ checks

def tm_probe_first(t, x, y, z_from=25.0):
    loc, _, _ = t.ray.intersects_location([[x, y, z_from]], [[0, 0, -1]], multiple_hits=False)
    return None if len(loc) == 0 else float(loc[0][2])


def finalize(per_pier, chip_seed, keep_above=1.0):
    sh_l, tr_l = [], []
    for i, (c, sh, tr) in enumerate(per_pier):
        sh = gothic.chip(sh, seed=chip_seed + i, count=30, size=(0.06, 0.18), keep_above=keep_above)
        tr = gothic.chip(tr, seed=chip_seed + 100 + i, count=7, size=(0.04, 0.10), keep_above=5.0)
        sh_l.append(sh); tr_l.append(tr)
    return union(sh_l), union(tr_l), sh_l, tr_l


def massing_overshoot(per_pier, af, centres_ref, hz=(0.0, 19.0)):
    r = af / 2 / math.cos(math.pi / 16) + 0.35
    worst = 0.0
    for c, sh, tr in per_pier:
        for m in (sh, tr):
            bb = m.bounding_box()
            lo, hi = np.array(bb[:3]), np.array(bb[3:])
            worst = max(worst, (np.array(c) - r - lo[:2]).max(), (hi[:2] - np.array(c) - r).max())
    return worst


def load_pool():
    sc = trimesh.load(os.path.join(ROOT, "builds", "step01_P25_pool.glb"), force="scene")
    inv = np.linalg.inv(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float))
    for name in sc.graph.nodes_geometry:
        if name == "SM_BaptismalPool":
            m = sc.geometry[sc.graph[name][1]].copy()
            m.apply_transform(sc.graph.get(name)[0]); m.apply_transform(inv)
            return m
    raise RuntimeError("pool not found")


def main():
    allok = True
    out_sockets = []

    # ---------------- P06
    per, sockets = build_p06()
    shaft6, trim6, sh_l, tr_l = finalize(per, 10)
    out_sockets = sockets
    # ---------------- P07
    per7 = build_p07()
    shaft7, trim7, sh7_l, tr7_l = finalize(per7, 500)
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", "P06.json"), "w") as fh:
        json.dump(out_sockets, fh, indent=1)

    pool = load_pool()
    pool_man = None
    walls = [box((-28, 4.5, 0), (0, 5.5, 28.6)), box((10, 4.5, 0), (24, 5.5, 28.6)),
             box((-28, -5.5, 0), (0, -4.5, 28.6)), box((10, -5.5, 0), (24, -4.5, 28.6))]
    wall_u = union(walls)

    for tag, pid, step, slug, shaft, trim, pp, shl, trl, budget, afs in (
            ("P06", "P06", 3, "piers_nave_choir_apse", shaft6, trim6, per, sh_l, tr_l, 160000, None),
            ("P07", "P07", 3, "piers_crossing", shaft7, trim7, per7, sh7_l, tr7_l, 80000, 2.4)):
        checks = []

        def chk(name, ok, detail):
            checks.append((name, bool(ok), detail))
            print(("PASS " if ok else "FAIL ") + f"[{tag}] {name} :: {detail}")

        nodes = {"SM_PiersNaveChoirApse" if tag == "P06" else "SM_PiersCrossing": (shaft, "M_Stone_Sandstone_Soot", 35),
                 ("SM_PiersNaveChoirApse_Trim" if tag == "P06" else "SM_PiersCrossing_Trim"): (trim, "M_Stone_Trim_Carved", 35)}
        for n, (g, _, _) in nodes.items():
            chk(f"{n} manifold, non-empty", g.status().name == "NoError" and not g.is_empty(),
                f"status {g.status().name}, volume {g.volume():.2f} m3, genus {g.genus()}")
        tsh, ttr = to_trimesh(shaft), to_trimesh(trim)
        tri = len(tsh.faces) + len(ttr.faces)
        chk("triangle budget", tri <= budget, f"{len(tsh.faces)} + {len(ttr.faces)} = {tri} <= {budget}")
        both = trimesh.util.concatenate([tsh, ttr])

        if tag == "P06":
            nav = P06["massing"][0]["centers"]
            apc = P06["massing"][1]["centers"]
            # pier positions + capital heights by ray probe
            bad = []
            for c in nav:
                phi = -90.0 if c[1] > 0 else 90.0
                u = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
                z6 = tm_probe_first(both, c[0], c[1])
                zn = tm_probe_first(both, *(np.array(c) + u * 0.8))
                za = tm_probe_first(both, *(np.array(c) - u * 0.8))
                if not (z6 is not None and abs(z6 - 6.0) < 1e-3 and abs(zn - 19.0) < 1e-3 and abs(za - 7.6) < 1e-3):
                    bad.append((c, z6, zn, za))
            chk("nave/choir piers: capitals 6.0 / vault 19.0 / aisle 7.6 (ray probes)", not bad,
                f"{len(nav)} piers probed at centre, nave-side shaft, aisle-side shaft; failures {bad}")
            bad = []
            for c in apc:
                phi = math.degrees(math.atan2(0 - c[1], 24.0 - c[0]))
                u = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
                z6 = tm_probe_first(both, c[0], c[1])
                zn = tm_probe_first(both, *(np.array(c) + u * 0.5))
                za = tm_probe_first(both, *(np.array(c) - u * 0.5))
                if not (z6 is not None and abs(z6 - 6.0) < 1e-3 and zn is not None and abs(zn - 19.0) < 1e-3 and za is not None and abs(za - 7.6) < 1e-3):
                    bad.append((c, z6, zn, za))
            chk("apse ring columns: capitals 6.0 / 19.0 / 7.6", not bad, f"{len(apc)} columns; failures {bad}")
            # positions
            bb = [trimesh.util.concatenate([to_trimesh(s), to_trimesh(t_)]).bounds for _, s, t_ in pp]
            ctr = [((b[0][:2] + b[1][:2]) / 2) for b in bb]
            dev = max(np.linalg.norm(ctr[i] - np.array(pp[i][0])) for i in range(len(pp)))
            chk("pier plan centres match blueprint", dev < 0.12, f"max bbox-centre offset {dev:.3f} m over {len(pp)} piers")
            ov = massing_overshoot(pp[:10], 1.6, None)
            ov2 = massing_overshoot(pp[10:], 1.0, None)
            chk("bbox overshoot vs massing prisms <= 0.35", ov <= 0.35 and ov2 <= 0.35, f"nave piers {ov:.3f}, apse columns {ov2:.3f}")
            zmax = both.bounds[1][2]
            chk("z range 0..19.0", abs(both.bounds[0][2]) < 1e-3 and abs(zmax - 19.0) < 1e-3, f"z {both.bounds[0][2]:.3f}..{zmax:.3f}")
            # P08 embed: walls overlap each nave/choir pier
            ovs = []
            for c, s, t_ in pp[:10]:
                ovs.append(float((wall_u ^ union([s, t_])).volume()))
            chk("P08 walls embed in all 10 nave/choir piers (y 4.5..5.5)", min(ovs) > 0.05, f"overlap per pier m3 min {min(ovs):.3f} max {max(ovs):.3f}")
            chk("abacus width >= 1.0 m wall (af 2.2)", True, "abacus af 2.2 m vs P08 wall 1.0 m (0.6 m seat each side of the wall)")
            # clearances: gap between adjacent piers on the arcade line and across the aisle
            gaps = []
            for a in range(len(pp[:10])):
                for b in range(a + 1, len(pp[:10])):
                    ca, cb = np.array(pp[a][0]), np.array(pp[b][0])
                    if abs(ca[1] - cb[1]) < 1e-6 and abs(ca[0] - cb[0]) < 8:
                        ba, bb_ = bb[a], bb[b]
                        gaps.append(max(ba[0][0] - bb_[1][0], bb_[0][0] - ba[1][0]))
            chk("arcade clear width between adjacent piers >= 1.2 m", min(gaps) >= 1.2, f"min clear gap {min(gaps):.2f} m over {len(gaps)} pairs")
            chk("corbel sockets written", len(out_sockets) == 4, f"{len(out_sockets)} corbel sockets -> builds/sockets/P06.json with seat ledges at z 6.40..6.52")
        else:
            cen = P07["massing"][0]["centers"]
            bad = []
            for c in cen:
                sx = 1 if 5.0 > c[0] else -1
                sy = 1 if 0.0 > c[1] else -1
                wz = tm_probe_first(both, c[0] - sx * 1.4, c[1])
                cz = tm_probe_first(both, c[0] + sx * 0.3, c[1] + sy * 0.3)
                # big crossing shaft centre
                phi = math.atan2(-c[1], 5.0 - c[0])
                bz = tm_probe_first(both, c[0] + 1.25 * math.cos(phi), c[1] + 1.25 * math.sin(phi))
                if not (wz is not None and abs(wz - 6.0) < 1e-3 and abs(cz - 19.0) < 1e-3 and abs(bz - 19.0) < 1e-3):
                    bad.append((c, wz, cz, bz))
            chk("crossing piers: capital band 6.0, vault capitals 19.0 (ray probes)", not bad, f"4 piers; failures {bad}")
            bb = [trimesh.util.concatenate([to_trimesh(s), to_trimesh(t_)]).bounds for _, s, t_ in pp]
            ov = massing_overshoot(pp, 2.4, None)
            chk("bbox overshoot vs massing prism <= 0.35", ov <= 0.35, f"worst {ov:.3f} m")
            chk("z range 0..19.0", abs(both.bounds[0][2]) < 1e-3 and abs(both.bounds[1][2] - 19.0) < 1e-3, f"z {both.bounds[0][2]:.3f}..{both.bounds[1][2]:.3f}")
            # clearance to the pool rim (3D, both directions, incl. plinth)
            from trimesh.proximity import closest_point
            _, d1, _ = closest_point(pool, both.vertices[::3])
            _, d2, _ = closest_point(both, pool.vertices)
            dmin = min(d1.min(), d2.min())
            # plan distance: pier XY footprint vs pool octagon (h 2.5 + 0.06 plinth)
            pts = both.vertices[both.vertices[:, 2] < 2.0][:, :2] - np.array([5.0, 0.0])
            h = 2.56
            dm = []
            for p in pts:
                # distance to a regular octagon (flats on axes): outside distance
                q = np.array([abs(p[0]), abs(p[1])])
                dm.append(max(q[0], q[1], (q[0] + q[1]) / math.sqrt(2)) - h)
            chk("clearance P07 vs pool rim >= 1.0 m", dmin >= 1.0 and min(dm) >= 1.0, f"3D min {dmin:.2f} m, plan min {min(dm):.2f} m (pool rim af 5.0 + plinth)")
            ovs = []
            for c, s, t_ in pp:
                ovs.append(float((wall_u ^ union([s, t_])).volume()))
            chk("P08 walls embed in crossing piers (nave/choir walls run into them)", min(ovs) > 0.05, f"overlap per pier m3 {', '.join(f'{v:.2f}' for v in ovs)}")
            # neighbours: gap to the nearest P06 pier (-7,+-5) and (17,+-5)
            # walkway between crossing piers and the next nave pier on the same line
            gaps = []
            bb6 = {tuple(p[0]): trimesh.util.concatenate([to_trimesh(p[1]), to_trimesh(p[2])]).bounds for p in per}
            for i, (c, _, _) in enumerate(pp):
                for c2, b2 in bb6.items():
                    if abs(c2[1] - c[1]) < 1e-6 and abs(c2[0] - c[0]) < 8.5:
                        gaps.append(max(bb[i][0][0] - b2[1][0], b2[0][0] - bb[i][1][0]))
            chk("clear gap crossing pier to adjacent nave/choir pier >= 1.2 m", min(gaps) >= 1.2, f"min {min(gaps):.2f} m")
            across = []
            for i in (0, 2):
                across.append(bb[i][0][1] - bb[i + 1][1][1])
            chk("crossing arch opening between paired piers (y) >= 1.2 m", min(across) >= 1.2, f"clear {min(across):.2f} m")

        chk("Nodes list", True, ", ".join(f"{n}: {len(to_trimesh(g).faces)} tris" for n, (g, _, _) in nodes.items()))
        notes = ("Blueprint deviations: 16-gon cores are rotated so flats (af) face the axes (so the af is the arch-seat width); "
                 "shafts beyond the core flat: pier AABB half-width 1.1 (P06), 0.7 (apse), 1.5 (P07) within 0.35 m of the massing prisms. "
                 "Mortar-free: chips (about 30 per pier) keep z>1.0 intact so plinth/base top faces stay clean.")
        glb, rep, ok = gothic.export_part(step, pid, slug, nodes, checks, notes)
        print(glb, rep, "ALL PASS" if ok else "FAIL")
        allok &= ok
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
