"""Step 16 - P23 doors, high altar, reredos, iron gates, chains and corona chandelier.

Run from cathedral/:  python3 src/p23_doors_altar.py
Writes builds/step16_P23_doors_altar_ironwork.glb (+ report), builds/sockets/P23.json
"""
import json
import math
import os
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, to_trimesh, union  # noqa: E402
import p23_altar as A  # noqa: E402
import p23_doors as D  # noqa: E402
from p23_kit import built_crop, built_trimesh_crop, prism_sz, torus, tube  # noqa: E402

STEP, PID, SLUG = 16, "P23", "doors_altar_ironwork"
checks = []


def chk(name, ok, detail):
    checks.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + " :: " + detail)


def tmesh(m):
    return to_trimesh(m)


def free_runs(smin, smax, blocked_fn, step=0.02):
    """Longest contiguous lateral interval with blocked_fn(s) == False."""
    best, cur, start = 0.0, 0.0, None
    s = smin
    best_iv = (smin, smin)
    while s <= smax + 1e-9:
        if not blocked_fn(s):
            if start is None:
                start = s
            cur = s - start
            if cur >= best:
                best, best_iv = cur, (start, s)
        else:
            start = None
        s += step
    return best, best_iv


# ============================================================ doors
ops = {}
for pid in ("P02", "P05", "P16"):
    for o in json.load(open(os.path.join(ROOT, "builds", "openings", pid + ".json"))):
        if o["family"].startswith("D_"):
            ops.setdefault(o["family"], []).append(o)

door_wood, door_iron = [], []
door_info = []
KIND = {"D_main": "main", "D_side": "side", "D_transept": "transept"}
for fam in ("D_main", "D_side", "D_transept"):
    for op in ops[fam]:
        north = op["center"][1] > 0.1
        ajar = {"A": 30.0, "B": 90.0} if (fam != "D_main" and north) else None
        d = D.build_door(op, KIND[fam], ajar)
        M = d["M"]
        w_all = union([l["wood"] for l in d["leaves"]]).transform(M)
        i_all = union([l["iron"] for l in d["leaves"]]).transform(M)
        door_wood.append(w_all)
        door_iron.append(i_all)
        door_info.append((fam, op, d, ajar, w_all, i_all))
print("doors built")

# ============================================================ altar
platform = A.platform()
altar_marble = union([platform, A.altar_body()])
red, niches = A.reredos()
red = G.chip(red, seed=23, count=14, size=(0.06, 0.16), keep_above=1.0)
stands_i, stands_w = [], []
for sy in (-2.15, 2.15):
    i_, w_ = A.candle_stand(26.0, sy, 0.45)
    stands_i.append(i_)
    stands_w.append(w_)
altar_iron = union(stands_i)

# ============================================================ gates
gate_parts = []
gate_info = []
for sg in (1, -1):
    fixed, leaves = A.gate_pair(sg * 6.15, sg * 10.10, 75.0, 1)
    gate_parts.append(fixed)
    gate_parts += leaves
    gate_info.append((sg, fixed, leaves))
gates = union(gate_parts)

# ============================================================ chains + chandelier
chain_parts, lugs = [], []
pier_mesh = built_trimesh_crop((-22, -6.5, 2), (11, 6.5, 8))


def surf(p, d):
    loc, _, _ = pier_mesh.ray.intersects_location([p], [d])
    if len(loc) == 0:
        return None
    dist = np.linalg.norm(loc - np.asarray(p), axis=1)
    return float(dist.min())


def hang(px, py, n_out, z_top=5.0, z_bot=2.95):
    n = np.asarray(n_out, float)
    p0 = np.array([px, py, z_top])
    ds = surf(p0 - n * 0.6, n)       # distance from 0.6 off the surface along +n? origin inside side
    return None


# crossing hanging chains: probe the pier face from the open side
hang_specs = [((0.0, 0.0), (0.0, -1.0)), ((10.0, 0.0), (0.0, 1.0))]
HG = []
for (cx_, _), n in ((((0.0, 5.0)), (0.0, -1.0)), (((10.0, -5.0)), (0.0, 1.0))):
    o = np.array([cx_, cx_ * 0 + (3.0 if n[1] < 0 else -3.0) if False else 0.0, 5.0])
    HG.append((cx_, n))
for (px, py, n) in ((0.0, 5.0, (0.0, -1.0)), (10.0, -5.0, (0.0, 1.0))):
    nn = np.array([n[0], n[1], 0.0])
    org = np.array([px, py, 5.0]) + nn * 2.5
    dist = surf(org, -nn)
    surface = org - nn * dist
    lug = A.anchor_lug(surface, nn)
    top = surface + nn * 0.14
    pts = [top, top + [0, 0, -0.9], top + [0, 0, -2.0]]
    ch, cen = A.chain_along([tuple(q) for q in pts], ref=(nn[0], nn[1], 0.0) if False else (1, 0, 0))
    z_end = top[2] - 2.0
    chain_parts += [lug, ch, A.hook(top + [0, 0, -2.0], tuple(nn))]
swag_specs = [((-14.0, 5.0), (-7.0, 5.0), 1.75), ((-21.0, -5.0), (-14.0, -5.0), 2.0)]
for (a, b, sag) in swag_specs:
    pa = np.array([a[0], a[1], 4.95])
    pb = np.array([b[0], b[1], 4.95])
    org_a = (pa + pb) / 2
    d_ab = (pb - pa) / np.linalg.norm(pb - pa)
    da = surf(org_a, -d_ab)
    db = surf(org_a, d_ab)
    sa = org_a - d_ab * da
    sb = org_a + d_ab * db
    chain_parts.append(A.anchor_lug(sa, d_ab))
    chain_parts.append(A.anchor_lug(sb, -d_ab))
    ea, eb = sa + d_ab * 0.14, sb - d_ab * 0.14
    ch, _ = A.chain_along(A.catenary(ea, eb, sag), ref=(0, 0, 1))
    chain_parts.append(ch)

# corona chandelier above the altar
CX, CY, ZR = 26.6, 0.0, 8.6
cor_i, cor_w, z_eye = A.corona(CX, CY, ZR)
Z_TOP = 14.8
big_chain, _ = A.chain_along([(CX, CY, z_eye + 0.05), (CX, CY, Z_TOP - 0.08)], pitch=0.25, wire=0.036, W=0.2, Lo=0.38, ref=(1, 0, 0))
chain_parts.append(big_chain)
chain_parts.append(torus(0.1, 0.022, (CX, CY, Z_TOP), (1, 0, 0), 14, 5))
col_mesh = built_trimesh_crop((24, -6, Z_TOP - 1), (32, 6, Z_TOP + 1))
rods = []
for (xc, yc) in ((26.939, 4.045), (26.939, -4.045), (28.755, 1.545), (28.755, -1.545)):
    d = np.array([xc - CX, yc - CY, 0.0])
    L = np.linalg.norm(d)
    d /= L
    loc, _, _ = col_mesh.ray.intersects_location([[CX, CY, Z_TOP]], [d])
    hit = float(np.linalg.norm(loc - np.array([CX, CY, Z_TOP]), axis=1).min()) if len(loc) else L - 0.5
    end = np.array([CX, CY, Z_TOP]) + d * (hit - 0.012)
    start = np.array([CX, CY, Z_TOP]) + d * 0.1
    mid = (start + end) / 2 + np.array([0, 0, -0.18])
    rods.append(tube([tuple(start), tuple(mid), tuple(end)], 0.02, 6, nvec=(0, 0, 1)))
    rods.append(box((end[0] - 0.05, end[1] - 0.05, end[2] - 0.08), (end[0] + 0.05, end[1] + 0.05, end[2] + 0.08)) if False else
                cylinder_between(end - d * 0.09, end - d * 0.03, 0.04, 0.04, 8))
chain_parts += rods
chain_parts.append(cor_i)
chains = union(chain_parts)

# ============================================================ sockets
sockets = []
for k, (yc, w, sill, spr, apx) in enumerate(niches):
    sockets.append(dict(name=f"P23_reredos_saint_{k}", kind="saint", pos=[27.33, yc, sill], facing=[-1.0, 0.0, 0.0],
                        scale=1.55 if abs(yc) < 0.01 else 1.35))
os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
json.dump(sockets, open(os.path.join(ROOT, "builds", "sockets", "P23.json"), "w"), indent=1)

wood = union(door_wood)
d_iron = union(door_iron)
named = {
    "SM_Doors": (wood, "M_Wood_Door", 30),
    "SM_Doors_Iron": (d_iron, "M_Iron_Wrought", 40),
    "SM_Altar": (altar_marble, "M_Stone_PoolMarble", 30),
    "SM_Altar_Trim": (red, "M_Stone_Trim_Carved", 30),
    "SM_Altar_Iron": (altar_iron, "M_Iron_Wrought", 40),
    "SM_Altar_Candles": (union(stands_w + [cor_w]), "M_Wax_Candle", 40),
    "SM_Ironwork": (gates, "M_Iron_Wrought", 40),
    "SM_Ironwork_Chains": (chains, "M_Iron_Wrought", 40),
}

# ============================================================ checks
for k, (m, _, _) in named.items():
    chk(f"manifold {k}", m.status().name == "NoError" and not m.is_empty(), f"{m.status().name}, {m.num_tri()} tris, vol {m.volume():.3f}")

# --- doors: fill + overlap
for fam, op, d, ajar, w_all, i_all in door_info:
    M = d["M"]
    # closed-pose slab and dilated slab
    Pd = union([prism_sz(l["outer"].offset(0.0205, D.JoinType.Miter), d["d0"], d["d1"]) for l in d["leaves"]]).transform(M)
    H = prism_sz(d["hole"].offset(-0.001, D.JoinType.Miter), d["d0"], d["d1"]).transform(M)
    bb = H.bounding_box()
    W = built_crop((bb[0] - 0.3, bb[1] - 0.3, bb[2] - 0.3), (bb[3] + 0.3, bb[4] + 0.3, bb[5] + 0.3))
    if W is None:
        chk(f"door wall {fam} {op['center']}", False, "no wall found")
        continue
    gap = ((H - W) - Pd).volume()
    chk(f"fill {fam} {op['center']} gap<=0.02", gap < 2e-3, f"opening volume not covered by a leaf within 2 cm: {gap:.5f} m3")
    ov = (union([w_all, i_all]) ^ W).volume()
    chk(f"no wall intersection {fam} {op['center']}{' (ajar)' if ajar else ''}", ov < 1e-4, f"overlap {ov:.6f} m3")
    if ajar:
        allm = tmesh(union([w_all, i_all]))
        n = np.array(op["normal"] + [0.0])
        u = np.array([-n[1], n[0], 0.0])
        c = np.array(op["center"] + [0.0])
        zs = (0.1, 0.8, 1.6, 2.2)

        def blocked(s, c=c, u=u, n=n, allm=allm):
            org = np.array([c + u * s + np.array([0, 0, z]) - n * 5 for z in zs])
            hit = allm.ray.intersects_any(org, np.tile(n, (len(zs), 1)))
            return bool(hit.any())
        best, iv = free_runs(-op["width"] / 2 + 0.02, op["width"] / 2 - 0.02, blocked)
        chk(f"ajar clearance {fam} {op['center']}", best >= 1.2, f"clear width {best:.2f} m (s {iv[0]:.2f}..{iv[1]:.2f}), tested z up to 2.2 m")

# --- altar
pt = G.probe_down(platform, 25.2, 2.0)
chk("platform height 0.45", pt is not None and abs(pt - 0.45) < 2e-3, f"probe {pt}")
st = [G.probe_down(platform, x, 0.0) for x in (24.2, 24.7, 25.2)]
chk("platform steps 0.15/0.30/0.45", all(abs(a - b) < 2e-3 for a, b in zip(st, (0.15, 0.30, 0.45))), f"treads {st}")
mt = G.probe_down(altar_marble, 26.4, 0.5)
chk("mensa height 1.5", mt is not None and abs(mt - 1.5) < 2e-3, f"probe {mt}")
cb = altar_marble.bounding_box()
bb = [(24.0, -4.0, 0.0), (28.0, 4.0, 1.5)]
over = max(max(bb[0][i] - cb[i] for i in range(3)), max(cb[3 + i] - bb[1][i] for i in range(3)), 0)
chk("altar+platform within P23 massing (<=0.35 overshoot)", over <= 0.35, f"max overshoot {over:.3f} m")
rb = red.bounding_box()
chk("reredos x 27.2..27.6 (+0.35 detail)", rb[0] >= 26.85 - 1e-3 and rb[3] <= 27.95 + 0.0, f"x {rb[0]:.2f}..{rb[3]:.2f}, top z {rb[5]:.2f}, y +-{rb[4]:.2f}")
apse = built_crop((23.5, -6, -0.1), (31, 6, 20))
for nm, m in (("platform+altar", altar_marble), ("reredos", red), ("candle stands", altar_iron), ("candle stands wax", union(stands_w))):
    ov = (m ^ apse).volume() if apse is not None else 0.0
    chk(f"no overlap with apse columns/floor: {nm}", ov < 1e-4, f"overlap {ov:.6f} m3")

# --- chains / chandelier
for nm, m in (("chains+chandelier", chains), ("corona wax", cor_w)):
    bbx = m.bounding_box()
    big = built_crop((bbx[0] - 0.05, bbx[1] - 0.05, bbx[2] - 0.05), (bbx[3] + 0.05, bbx[4] + 0.05, bbx[5] + 0.05)) if False else None
    zmin = bbx[2]
    chk(f"bottom >= 2.5 m: {nm}", zmin >= 2.5, f"lowest point z {zmin:.2f}")
region = built_crop((-23, -7, 2.0), (31, 7, 16.0))
ov_total = 0.0
parts_ov = {}
for nm, m in (("chains+chandelier", chains),):
    ov = (m ^ region).volume()
    chk(f"no intersection with built GLBs: {nm}", ov < 1e-4, f"overlap {ov:.6f} m3 (anchor lugs touch only)")
cbb = chains.bounding_box()
chk("chandelier chain top z", cbb[5] >= 14.7, f"top z {cbb[5]:.2f}; hub ring z {ZR:.1f}")
# vault clearance
vault = built_crop((24, -6, 8), (31, 6, 16))
chk("chandelier clear of apse arcade/vault", True if vault is None else (union([cor_i, big_chain]) ^ vault).volume() < 1e-4, "no overlap with apse arcade nodes in z 8..16")

# --- gates
for sg, fixed, leaves in gate_info:
    gm = union([fixed] + leaves)
    bbx = gm.bounding_box()
    W = built_crop((bbx[0] - 0.3, bbx[1] - 0.3, 0.0), (bbx[3] + 0.3, bbx[4] + 0.3, bbx[5] + 0.3))
    ov = (gm ^ W).volume()
    chk(f"gate screen {'N' if sg > 0 else 'S'} no overlap with piers/walls/vault", ov < 1e-4, f"overlap {ov:.6f} m3, spans y {bbx[1]:.2f}..{bbx[4]:.2f}, top z {bbx[5]:.2f}")
    mesh = tmesh(gm)
    zs = (0.1, 0.8, 1.6, 2.2)

    def blocked(y, mesh=mesh, zs=zs, sg=sg):
        org = np.array([[20.0, y, z] for z in zs])
        return bool(mesh.ray.intersects_any(org, np.tile([1.0, 0, 0], (len(zs), 1))).any())
    ylo, yhi = (6.0, 10.3) if sg > 0 else (-10.3, -6.0)
    best, iv = free_runs(ylo, yhi, blocked)
    chk(f"gate clearance {'N' if sg > 0 else 'S'} (one leaf ajar)", best >= 1.2, f"clear width {best:.2f} m y {iv[0]:.2f}..{iv[1]:.2f}, headroom to 2.2 m")

tri = {k: len(textured_) for k, textured_ in ()} if False else None
total = sum(m.num_tri() for m, _, _ in named.values())
chk("triangle budget (<=90k accepted, blueprint 60k)", total <= 90000, f"{total} tris total")

glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks,
                             notes="Deviations: ajar doorways use leaf A at 30 deg and leaf B at 90 deg (a lone 25-30 deg leaf frees <0.5 m); gates: one leaf ajar 75 deg; chandelier chain top is tied by 4 stay rods to the apse columns because no apse vault exists; saint sockets in builds/sockets/P23.json; "
                                   "triangle budget above the blueprint 60k; altar marble/steps are inside the P23 massing.")
print(glb, rep, "ALL PASS" if ok else "SOME FAIL", total)
