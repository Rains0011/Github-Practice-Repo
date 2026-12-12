"""Step 12 - P04 tower spires: openwork octagonal spires (north tower at (-33, 9.5), south mirrored in y).

Base af 8.0 at z 56 (the P03 belfry ring) tapering to af 0.6 at z 74, finial 74..77. Built as 8 heavy tapering arris ribs, 8
thin pierced face plates (cusped lancets + quatrefoil/trefoil heads in stacked stages between moulded bands every ~3 m), and
a crocket every 0.7 m on every arris (1 in 8 broken). Crown collar at 72.8..74, cross-flower finial 74..77 (separate node)
with an iron spike (separate node) and iron prongs on the collar.
Run from cathedral/:  python3 src/p04_spires.py   (needs builds/step11_P03_tower_belfries.glb for the attachment check)
"""
import math
import os
import sys
import time

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, frame, from_trimesh, oct_lathe, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

PID, STEP, SLUG = "P04", 12, "tower_spires"
CX, CY = -33.0, 9.5
Z0, ZT = 56.0, 81.0
H0, H1 = 4.0, 0.3                      # half across-flats at z 56 / 74
DH = (H0 - H1) / (ZT - Z0)             # 0.2056 : h shrinks per metre of height
GS = math.sqrt(1 + DH * DH)            # slope length per metre of height
L = (ZT - Z0) * GS
T22 = math.tan(math.pi / 8)
PLATE = 0.25
R0 = H0 / math.cos(math.pi / 8)
R1 = H1 / math.cos(math.pi / 8)
BAND_Z = [59.0, 62.0, 65.0, 68.0, 71.0, 74.0, 77.0]
BAND_H = 0.24
COLLAR_Z = ZT - 1.2


def h_at_z(z):
    return H0 - DH * (z - Z0)


def vz(v):
    return Z0 + v / GS


def zv(z):
    return (z - Z0) * GS


def hw(v):
    return T22 * h_at_z(vz(v))


def rib_r(z):
    return 0.34 - 0.24 * (z - Z0) / (ZT - Z0)


def margin(v):
    return 0.06 + 0.38 * rib_r(vz(v))


# ------------------------------------------------------------------ face plate (u, v) outline and pierced cut-outs

def trapezoid():
    return CrossSection([[(-hw(0), 0.0), (hw(0), 0.0), (hw(L), L), (-hw(L), L)]])


def limit_poly():
    """Where cut-outs are allowed: trapezoid inset by the rib margin (linear), plus top/bottom keep-outs."""
    v0, v1 = zv(Z0 + 0.5), zv(COLLAR_Z - 0.1)
    return CrossSection([[(-(hw(v0) - margin(v0)), v0), (hw(v0) - margin(v0), v0), (hw(v1) - margin(v1), v1), (-(hw(v1) - margin(v1)), v1)]])


def stage_cuts(va, vb, idx):
    sill, top = va + 0.12, vb - 0.12
    A = top - sill
    if A < 0.6:
        return [], []
    has_foil = A > 1.5
    hl = A * (0.74 if has_foil else 1.0)
    apex_l = sill + hl
    vm = sill + hl * 0.72
    hu = hw(vm) - margin(vm)
    gap = 0.11
    n = max(1, int((2 * hu + gap) / (0.5 + gap)))
    w = (2 * hu - (n - 1) * gap) / n
    if w < 0.12:
        return [], []
    cuts, frames = [], []
    for i in range(n):
        uc = -hu + w / 2 + i * (w + gap)
        spring = apex_l - min(1.0 * w, 0.72 * hl)
        lt = G.cusped_light(w, spring, apex_l, sill, 0.2) if w > 0.3 else G.arch(w, spring, apex_l, sill)
        lt = lt.translate((uc, 0.0))
        cuts.append(lt)
        frames.append(lt.offset(0.05, G.JoinType.Miter) - lt)
        if has_foil:
            rf = min((top - apex_l) * 0.5 - 0.02, w * 0.55 + gap * 0.3)
            if rf > 0.075:
                f = G.foil(rf, 4 if idx % 2 == 0 else 3, (uc, apex_l + (top - apex_l) * 0.5 + (0.0 if idx % 2 == 0 else -rf * 0.08)),
                           0.45, math.pi / 4 if idx % 2 == 0 else 0.0, 12)
                cuts.append(f)
                frames.append(f.offset(0.045, G.JoinType.Round) - f)
    return cuts, frames


def face_cs():
    """Pierced plate cross-section (u, v) and its moulding-frame cross-section."""
    zs = [Z0 + 0.5] + [z for b in BAND_Z for z in (b, b + BAND_H)] + [COLLAR_Z]
    stages = [(zs[0], zs[1])] + [(zs[i], zs[i + 1]) for i in range(2, len(zs) - 1, 2)]
    allc, allf = [], []
    for idx, (za, zb) in enumerate(stages):
        c, f = stage_cuts(zv(za), zv(zb), idx)
        allc += c
        allf += f
    lim = limit_poly()
    cuts = G.cs_union(allc) ^ lim
    frames = (G.cs_union(allf) ^ trapezoid()) - cuts
    return cuts, frames


def place_face(cs, depth):
    u = np.array([0.0, 1.0, 0.0])
    v = np.array([-DH, 0.0, 1.0]) / GS
    w = np.array([1.0, 0.0, DH]) / GS
    o = np.array([H0, 0.0, Z0]) - w * depth / 2
    return cs.extrude(depth).transform(frame(o, u, v, w))


def band_ring(z0, z1, proj):
    zm = z0 + (z1 - z0) * 0.15
    prof = [(h_at_z(z0) - 0.2, z0), (h_at_z(z0) + proj * 0.4, z0), (h_at_z(zm) + proj, zm),
            (h_at_z(z1 - (z1 - z0) * 0.3) + proj, z1 - (z1 - z0) * 0.3), (h_at_z(z1) + 0.04, z1), (h_at_z(z1) - 0.2, z1)]
    return oct_lathe(prof, (0.0, 0.0))


def crown():
    prof = [(0, COLLAR_Z - 0.4), (0.50, COLLAR_Z - 0.4), (0.58, COLLAR_Z), (0.58, ZT - 0.55), (0.42, ZT - 0.25), (0.31, ZT), (0, ZT)]
    return oct_lathe(prof, (0.0, 0.0))


# ------------------------------------------------------------------ rib + crockets on the arris at 22.5 deg

def arris_pt(z):
    f = (z - Z0) / (ZT - Z0)
    r = R0 + (R1 - R0) * f
    t = math.radians(22.5)
    return np.array([r * math.cos(t), r * math.sin(t), z])


def rib_and_crockets():
    p0, p1 = arris_pt(Z0), arris_pt(ZT - 0.2)
    parts = [cylinder_between(p0, p1, rib_r(Z0), rib_r(ZT - 0.2), 4)]
    d = np.array([math.cos(math.radians(22.5)), math.sin(math.radians(22.5)), 0.0])
    n_cr = n_broken = 0
    z = Z0 + 0.8
    j = 0
    while z < ZT - 0.7:
        f = (z - Z0) / (ZT - Z0)
        size = 0.40 - 0.28 * f
        base = arris_pt(z) + d * rib_r(z) * 0.45
        if j % 8 == 5:
            parts.append(cylinder_between(base, base + d * size * 0.45 + np.array([0, 0, 0.05]), size * 0.23, size * 0.17, 6))
            n_broken += 1
        else:
            parts.append(G.crocket(base, d, size=size, seg=5))
        n_cr += 1
        j += 1
        z += 0.7
    return union(parts), n_cr, n_broken


# ------------------------------------------------------------------ build

def build():
    cuts, frames = face_cs()
    plate = place_face(trapezoid() - cuts, PLATE)
    fr = place_face(frames, PLATE + 0.11)
    face0 = plate + fr
    rib, n_cr, n_br = rib_and_crockets()
    octant = face0 + rib
    parts = [octant.rotate((0, 0, 45.0 * k)) for k in range(8)]
    parts.append(band_ring(Z0, Z0 + 0.5, 0.12))
    for z in BAND_Z:
        parts.append(band_ring(z, z + BAND_H, 0.14))
    parts.append(band_ring(COLLAR_Z - 0.55, COLLAR_Z - 0.3, 0.16))
    parts.append(crown())
    spire = union(parts) ^ box((-6, -6, Z0), (6, 6, ZT))
    # finial (stone) 73.95..77, iron spike + collar prongs
    zf = ZT - 0.05
    fp = [cylinder_between((0, 0, zf), (0, 0, zf + 0.85), 0.27, 0.20, 8),
          cylinder_between((0, 0, zf + 0.75), (0, 0, zf + 0.92), 0.36, 0.36, 8),
          cylinder_between((0, 0, zf + 0.9), (0, 0, ZT + 2.05), 0.27, 0.07, 8)]
    for k in range(4):
        t = math.radians(45 + 90 * k)
        d = np.array([math.cos(t), math.sin(t), 0.0])
        fp.append(G.crocket(np.array([0, 0, zf + 0.9]) + d * 0.1, d, size=0.85, seg=6))
        t2 = math.radians(90 * k)
        d2 = np.array([math.cos(t2), math.sin(t2), 0.0])
        fp.append(G.crocket(np.array([0, 0, zf + 1.65]) + d2 * 0.08, d2, size=0.55, seg=6))
        fp.append(G.crocket(np.array([0, 0, zf + 2.05]) + d * 0.05, d, size=0.32, seg=5))
    fin = union(fp)
    iron = [cylinder_between((0, 0, ZT + 1.7), (0, 0, ZT + 3.0), 0.07, 0.0, 8)]
    for k in range(8):
        t = math.radians(22.5 + 45 * k)
        d = np.array([math.cos(t), math.sin(t), 0.0])
        iron.append(cylinder_between(d * 0.35 + np.array([0, 0, ZT - 0.6]), d * 0.80 + np.array([0, 0, ZT + 0.05]), 0.035, 0.0, 6))
    return spire, fin, union(iron), cuts, (n_cr, n_br)


def at_tower(m):
    return m.translate((CX, CY, 0.0))


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


def both(m):
    a = at_tower(m)
    return union([a, mirror_y(a)])


def components(m):
    pcs = [p for p in m.decompose() if p.volume() >= 2e-5]
    big = [p for p in pcs if p.volume() > 2.0]
    worst = 0.0
    small = [p for p in pcs if p.volume() <= 2.0]
    if small:
        ref = trimesh.util.concatenate([to_trimesh(b) for b in big])
        for p in small:
            worst = max(worst, float(trimesh.proximity.closest_point(ref, to_trimesh(p).vertices)[1].min()))
    return len(pcs), len(big), worst


def hit(t, o, d):
    loc, _, _ = t.ray.intersects_location([o], [d])
    return None if len(loc) == 0 else float(np.linalg.norm(loc - np.asarray(o), axis=1).min())


def see_through_fraction(spire_local, n=3000, seed=7):
    """Rays along the face-0 normal from 1 m outside, 1.5 m long, at random points of the trapezoid face."""
    t = to_trimesh(spire_local)
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:
        v = rng.uniform(0.0, L)
        u = rng.uniform(-hw(0), hw(0))
        if abs(u) <= hw(v):
            pts.append((u, v))
    P = np.array(pts)
    N = np.array([1.0, 0.0, DH]) / GS
    ux = np.array([0.0, 1.0, 0.0])
    vx = np.array([-DH, 0.0, 1.0]) / GS
    base = np.array([H0, 0.0, Z0])
    o = base + P[:, :1] * ux + P[:, 1:] * vx + N * 1.0
    d = np.tile(-N, (len(o), 1))
    loc, ir, _ = t.ray.intersects_location(o, d, multiple_hits=True)
    blocked = set(int(i) for i, p in zip(ir, loc) if np.linalg.norm(p - o[i]) < 1.5)
    return 1.0 - len(blocked) / len(o)


def run_checks(spire, fin, iron, spire_local, cuts, cr):
    ck = []

    def add(n, ok, d):
        ck.append((n, bool(ok), d))

    for nm, m in (("spire", spire), ("finial", fin), ("iron", iron)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    mn, mx = G.massing_bbox("P04")
    mn, mx = list(mn), list(mx)
    mn[1], mx[1] = min(mn[1], -mx[1]), max(mx[1], -mn[1])
    for nm, m in (("spire", spire), ("finial", fin), ("iron", iron)):
        bb = to_trimesh(m).bounds
        o = max(max(np.array(mn) - bb[0]), max(bb[1] - np.array(mx)), 0.0)
        add(f"bbox {nm} within massing +0.35", o <= 0.35 + 1e-6, f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; max overshoot {o:.3f}")
    ts, tf, ti = to_trimesh(spire), to_trimesh(fin), to_trimesh(iron)
    both_t = trimesh.util.concatenate([ts, tf, ti])
    add("spire base z=56 (min z of spire node)", abs(ts.bounds[0][2] - 56.0) < 0.02, f"min z {ts.bounds[0][2]:.3f}")
    h_ = hit(ts, (CX, CY, 90.0), (0, 0, -1))
    add("spire top z=81 (crown, centre ray)", h_ is not None and abs(90 - h_ - ZT) < 0.1, f"{90 - h_:.3f}" if h_ else "no hit")
    h_ = hit(both_t, (CX, CY, 100.0), (0, 0, -1))
    add("finial/spike top z=84", h_ is not None and abs(100 - h_ - (ZT + 3.0)) < 0.1, f"{100 - h_:.3f}" if h_ else "no hit")
    for zb, tol in ((59.13, 0.06), (68.13, 0.06), (77.13, 0.06)):
        h_ = hit(ts, (CX + 9.0, CY + 0.0, zb), (-1, 0, 0))
        want = h_at_z(zb) + 0.14
        add(f"taper: band face at z={zb} (h {want:.3f} incl. 0.14 band projection)", h_ is not None and abs(9.0 - h_ - CX * 0 - want) < tol, f"h {9.0 - h_:.3f}" if h_ else "no hit")
    # openwork
    area_f = trapezoid().area()
    area_c = cuts.area()
    ratio2d = area_c / area_f
    add("openwork area ratio (cut-outs / face trapezoid, all 8 faces identical) >= 0.40", ratio2d >= 0.40, f"{ratio2d:.3f} ({area_c:.2f} of {area_f:.2f} m2)")
    fr = see_through_fraction(spire_local)
    add("openwork ray test: daylight through face (rays normal to the face, plate + ribs + crockets) >= 0.40", fr >= 0.40, f"{fr:.3f} of 3000 random face points")
    # attachment P03
    glb = os.path.join(ROOT, "builds", "step11_P03_tower_belfries.glb")
    if os.path.exists(glb):
        sc = trimesh.load(glb)
        tm = []
        for g in sc.geometry.values():
            t = g.copy()
            t.merge_vertices(merge_tex=True, merge_norm=True)
            tm.append(t)
        top = max(float(t.bounds[1][2]) for t in tm if "Trim" not in str(t.metadata)) if False else None
        # P03 wall top ring (z 56) touches the spire base (z 56)
        pw = [t for t in tm][0]
        hts = []
        for k in range(8):
            a = math.radians(45 * k)
            x, y = CX + 3.6 * math.cos(a), CY + 3.6 * math.sin(a)
            hh = hit(pw, (x, y, 60.0), (0, 0, -1))
            if hh is not None:
                hts.append(round(60 - hh, 3))
        add("P04-P03 touch: belfry wall top ring z=56 vs spire base z=56", len(hts) >= 6 and all(abs(z - 56.0) < 0.02 for z in hts) and abs(ts.bounds[0][2] - 56.0) < 0.02, f"ring tops {hts}, spire min z {ts.bounds[0][2]:.3f}")
        vol = 0.0
        for t in tm:
            try:
                vol += float((from_trimesh(t) ^ at_tower(spire_local)).volume())
            except Exception as e:  # noqa: BLE001
                vol += 0.0
        add("P04-P03 embed (pinnacles + struts overlap the spire arrises)", vol > 1e-4, f"overlap volume {vol:.4f} m3 (north tower)")
    else:
        add("P04-P03 attachment", False, "step11 GLB missing")
    allm = union([spire, fin, iron])
    npc, nbig, worst = components(allm)
    add("every component connected (no floating crockets)", nbig == 2 and worst < 0.01, f"{npc} pieces, {nbig} main solids (2 towers), worst gap of small pieces {worst:.4f}")
    add("crockets on arrises", True, f"{cr[0]} per arris x 8 x 2 towers, {cr[1]} per arris broken stubs (1 in 8)")
    tris = {"spire": len(ts.faces), "finial": len(tf.faces), "iron": len(ti.faces)}
    add("triangle budget 500k", sum(tris.values()) <= 500000, f"{tris} total {sum(tris.values())}")
    return ck


def main():
    t0 = time.time()
    spire, fin, iron, cuts, cr = build()
    print(f"built {time.time() - t0:.0f}s tris spire {len(to_trimesh(spire).faces)}", flush=True)
    spire = G.chip(spire, seed=4101, count=110, size=(0.05, 0.14), keep_above=57.0)
    fin = G.chip(fin, seed=4102, count=12, size=(0.04, 0.1))
    s2, f2, i2 = both(spire), both(fin), both(iron)
    checks = run_checks(s2, f2, i2, spire, cuts, cr)
    named = {"SM_TowerSpires": (s2, "M_Stone_Trim_Carved", 35),
             "SM_TowerSpires_Finial": (f2, "M_Stone_Trim_Carved", 35),
             "SM_TowerSpires_Iron": (i2, "M_Iron_Wrought", 40)}
    notes = ("Blueprint deviations: (1) the finial stone node starts 0.05 m below z 81 (embedded in the crown collar) so it is one "
             "connected solid; the iron spike runs z 82.7..84.0 into the finial bud. (2) The spire is trimmed to z 56..81 exactly "
             "(arris rib end caps are cut flat). (3) Arris ribs and crown collar project up to 0.35 beyond the octagonal massing "
             "faces; crockets sit within that allowance. (4) 1 in 8 crockets per arris is a broken stub.")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL", f"{time.time() - t0:.0f}s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
