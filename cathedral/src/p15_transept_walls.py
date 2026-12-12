"""Step 6 — P15 transept side walls (north arm built, mirrored to the south arm).

Run from cathedral/:  python3 src/p15_transept_walls.py
Writes builds/step06_P15_transept_side_walls.glb (+ report), builds/openings/P15.json, builds/sockets/P15.json
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1516_kit import (G, CrossSection, Manifold, Probe, box, corbel, cut_slab, cylinder_between, relief_slab,  # noqa: E402
                       shaft_cluster, to_trimesh, union, unit, U_of, hcourse)
from geom import ROOT, load_blueprint, part  # noqa: E402

PID = "P15"
BP = load_blueprint()
P = part(BP, PID)
U = (0.0, 1.0, 0.0)           # u axis along y for both side walls
Z_EAVE, Z_PAR = 28.6, 29.8
Z_SPRING_AISLE = 7.6
WIN = dict(w=4.0, sill=3.0, spring=21.0, apex=25.0, cy=17.0)
ARCH = dict(cy=8.15, w=3.7, spring=7.6, apex=11.4)

SIDES = [
    dict(name="W", xc=0.0, x_ext=-0.5, x_int=0.5, n_out=(-1.0, 0.0, 0.0), n_in=(1.0, 0.0, 0.0), par=(-0.5, 0.0), wx=(-0.5, 0.5)),
    dict(name="E", xc=10.0, x_ext=10.5, x_int=9.5, n_out=(1.0, 0.0, 0.0), n_in=(-1.0, 0.0, 0.0), par=(10.0, 10.5), wx=(9.5, 10.5)),
]


def window_cutter(s, w, sill, spring, apex, cy, splay=0.7, wall_t=1.0):
    n = unit(s["n_out"])
    o = np.array([s["xc"], cy, 0.0])
    straight = G.place(G.arch(w, spring, apex, sill), wall_t + 0.8, tuple(o), U_of(n), n)
    mid = G.place(G.arch(w, spring, apex, sill), 0.01, tuple(o), U_of(n), n)
    inner = G.place(G.arch(w + 2 * splay, spring + 0.3 * splay, apex + 1.1 * splay, sill), 0.01, tuple(o - n * (wall_t / 2 + 0.1)), U_of(n), n)
    return union([straight, Manifold.batch_hull([mid, inner])])


def build_side(s, sock):
    n_out, n_in = unit(s["n_out"]), unit(s["n_in"])
    xe, xi = s["x_ext"], s["x_int"]
    wx0, wx1 = s["wx"]
    wall_parts, trim, pins, cut_thru, cut_blind, courses = [], [], [], [], [], []

    # ---------------------------------------------------------------- masses
    wall_parts += [box((wx0, 10.5, -0.5), (wx1, 21.0, Z_EAVE)),
                   box((wx0, 5.5, Z_SPRING_AISLE), (wx1, 10.5, Z_EAVE)),
                   box((wx0, 10.0, -0.5), (wx1, 10.5, Z_SPRING_AISLE))]          # respond over the aisle junction
    # aisle arch: springing 7.6, apex 11.4, two recessed orders per face
    A = ARCH
    cut_thru.append(G.place(G.arch(A["w"], A["spring"], A["apex"]), 1.8, (s["xc"], A["cy"], 0.0), U_of(n_out), n_out))
    for face, nn in ((xe, n_out), (xi, n_in)):
        cut_blind.append(cut_slab(G.arch(A["w"] + 0.5, A["spring"], A["apex"] + 0.25), (face, A["cy"]), nn, U_of(nn), 0.2))
        trim.append(G.hood_mould(A["w"] + 0.5, A["spring"], A["apex"] + 0.25, (s["xc"], A["cy"]), U_of(nn), nn, 0.5, n=22))
        # impost block on the respond
        sgn = float(nn[0])
        x0, x1 = (face, face + sgn * 0.16)
        trim.append(box((min(x0, x1), 9.82, 7.2), (max(x0, x1), 10.5, 7.6)))

    # --------------------------------------------------------------- lancet
    Wn = WIN
    cut_thru.append(window_cutter(s, Wn["w"], Wn["sill"], Wn["spring"], Wn["apex"], Wn["cy"]))
    for w_add, dep in ((0.34, 0.16), (0.68, 0.1)):                       # stepped reveals on the outside
        cut_blind.append(cut_slab(G.arch(Wn["w"] + w_add, Wn["spring"], Wn["apex"] + 0.18 * w_add / 0.34, Wn["sill"] - 0.0),
                                  (xe, Wn["cy"]), n_out, U_of(n_out), dep))
    hood = G.hood_mould(Wn["w"] + 0.68, Wn["spring"], Wn["apex"] + 0.36, (s["xc"], Wn["cy"]), U_of(n_out), n_out, 0.5, n=26)
    trim.append(hood)
    for sgn in (-1, 1):
        sock.append(dict(name=f"P15_corbel_{s['name']}_{sgn}", kind="corbel",
                         pos=[round(xe + n_out[0] * 0.12, 3), round(Wn["cy"] + sgn * 2.45, 3), Wn["spring"] - 0.12],
                         facing=[n_out[0], 0, 0], scale=0.3))

    # ---------------------------------------------------- exterior courses
    for z, y0 in ((Wn["sill"], 11.5), (12.5, 11.5), (14.5, 5.5), (19.0, 5.5), (26.0, 5.5)):
        courses.append(hcourse((xe, y0, z), (xe, 21.0, z), n_out))
    trim.append(hcourse((xe, 11.5, 0.0), (xe, 21.0, 0.0), n_out, G.PROFILE_PLINTH))
    # cornice + corbel table
    trim.append(hcourse((xe, 5.5, Z_EAVE - 0.15), (xe, 21.0, Z_EAVE - 0.15), n_out, G.PROFILE_CORNICE))
    cb = []
    y = 5.8
    while y < 21.0:
        cb.append(corbel((xe, y, 28.45), n_out, w=0.2, proj=0.3, h=0.32))
        y += 0.5
    trim.append(union(cb))

    # blind lancets either side of the window, two tiers each, plus dado roundels
    strips = [(13.25, 2.2, 12.1, 22.8), (20.1, 1.2, 11.8, 22.0)]
    for yc, w, apx1, apx2 in strips:
        cut_blind.append(cut_slab(G.arch(w, 10.0, apx1, 3.4), (xe, yc), n_out, U_of(n_out), 0.15))
        cut_blind.append(cut_slab(G.arch(w, 20.0, apx2, 13.0), (xe, yc), n_out, U_of(n_out), 0.15))
        trim.append(G.hood_mould(w, 10.0, apx1, (s["xc"], yc), U_of(n_out), n_out, 0.5, n=14, label_len=0.15))
        trim.append(G.hood_mould(w, 20.0, apx2, (s["xc"], yc), U_of(n_out), n_out, 0.5, n=14, label_len=0.15))
        # trefoil in each head
        for apx in (apx1, apx2):
            cut_blind.append(cut_slab(G.foil(min(0.34, w * 0.3), 3, (0, apx - 0.95)), (xe, yc), n_out, U_of(n_out), 0.1))
    for yq in (12.2, 13.8, 15.4, 17.0, 18.6, 20.2):
        cut_blind.append(cut_slab(G.foil(0.36, 4, (0, 1.75)), (xe, yq), n_out, U_of(n_out), 0.1))
    # clerestory blind window over the aisle junction (exterior face above the aisle roof, and interior)
    for face, nn in ((xe, n_out), (xi, n_in)):
        cut_blind.append(cut_slab(G.arch(3.4, 21.0, 25.5, 14.5), (face, 8.3), nn, U_of(nn), 0.3))
    trim.append(G.hood_mould(3.4, 21.0, 25.5, (s["xc"], 8.3), U_of(n_out), n_out, 0.5, n=20))

    # ---------------------------------------------------- interior
    # dado arcade below the sill course
    centres = [11.1, 12.35] + [13.667 + 1.333 * i for i in range(6)]
    for yc in centres:
        cut_blind.append(cut_slab(G.arch(0.95, 1.9, 2.75, 0.55), (xi, yc), n_in, U_of(n_in), 0.12))
        cut_blind.append(cut_slab(G.foil(0.14, 4, (0, 2.3)), (xi, yc), n_in, U_of(n_in), 0.2))
    for z, y0 in ((WIN["sill"], 10.5), (14.5, 5.5), (19.0, 5.5)):
        courses.append(hcourse((xi, y0, z), (xi, 21.0, z), n_in))
    # blind lancets between the bay shaft and the window splay
    for yc in (13.8, 20.2):
        cut_blind.append(cut_slab(G.arch(0.8, 14.5, 17.8, 4.2), (xi, yc), n_in, U_of(n_in), 0.12))
    # wall shafts on the bay line y=13 and in the end corner, up to vault springing 19.0
    xs = xi + n_in[0] * 0.12
    trim.append(shaft_cluster(xs, 13.0, 3.0, 19.0, t=(0.0, 1.0)))
    trim.append(shaft_cluster(xs, 20.72, 3.0, 19.0, t=(0.0, 1.0)))
    # corbel heads under the sill course
    for yc in (13.0, 20.72):
        sock.append(dict(name=f"P15_corbel_in_{s['name']}_{yc}", kind="corbel", pos=[round(xi + n_in[0] * 0.1, 3), yc, 2.7],
                         facing=[n_in[0], 0, 0], scale=0.3))

    # ---------------------------------------------------- parapet (openwork)
    p0, p1 = s["par"]
    par = box((p0, 5.5, Z_EAVE), (p1, 21.0, Z_PAR))
    pier_y = (5.9, 13.0, 20.3)
    cuts = []
    yq = 6.55
    while yq < 20.9:
        if all(abs(yq - py) > 0.55 for py in pier_y):
            cuts.append(G.place(G.foil(0.31, 4, (0, 29.2)), 0.8, ((p0 + p1) / 2, yq, 0.0), U_of(n_out), n_out))
        yq += 0.9
    par = par - union(cuts)
    wall_parts.append(par)
    trim.append(hcourse((xe, 5.5, 29.72), (xe, 21.0, 29.72), n_out))
    trim.append(hcourse((xe, 5.5, 29.05), (xe, 21.0, 29.05), n_out, G.PROFILE_DRIP))
    # pinnacles at the parapet ends and on the bay line (separate node, may rise above the massing)
    xpn = (p0 + p1) / 2
    for yp, ss in ((5.95, 1.0), (13.0, 1.15), (20.3, 1.0)):
        pins.append(G.pinnacle((xpn, yp), Z_PAR, 0.44, 0.9 * ss, 1.7 * ss, gablets=False))
    # gargoyle seats at the gutter line
    for yg in (7.0, 13.0, 20.3):
        trim.append(box((min(xe, xe + n_out[0] * 0.35), yg - 0.2, 27.8), (max(xe, xe + n_out[0] * 0.35), yg + 0.2, 28.15)))
        sock.append(dict(name=f"P15_gargoyle_{s['name']}_{yg}", kind="gargoyle",
                         pos=[round(xe + n_out[0] * 0.3, 3), yg, 28.15], facing=[n_out[0], 0, 0], scale=1.0))

    wall = union([w for w in wall_parts if w is not None])
    trim = union([t for t in trim if t is not None]) + (union(courses) - union(cut_blind))
    thru = union(cut_thru)
    blind = union(cut_blind)
    wall = wall - thru - blind
    trim = trim - thru
    return wall, trim, union(pins)


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


def build():
    socks = []
    W, T, PN = [], [], []
    for s in SIDES:
        w, t, p = build_side(s, socks)
        W.append(w); T.append(t); PN.append(p)
    wall = G.chip(union(W), seed=1506, count=260, size=(0.08, 0.28), keep_above=0.6)
    trim = G.chip(union(T), seed=1507, count=80, size=(0.06, 0.2), keep_above=0.6)
    pins = union(PN)
    return wall, trim, pins, socks


def openings_list():
    out = []
    for sgn in (1, -1):
        for s in SIDES:
            out.append(dict(family="W_transept_side", center=[s["xc"], sgn * WIN["cy"]], u_axis=[0.0, 1.0],
                            normal=[s["n_out"][0], 0.0], width=WIN["w"], sill=WIN["sill"], spring=WIN["spring"],
                            apex=WIN["apex"], depth=1.0, lights=3, splay_inside=0.7))
    return out


def main():
    wall_n, trim_n, pins_n, socks_n = build()
    wall = union([wall_n, mirror_y(wall_n)])
    trim = union([trim_n, mirror_y(trim_n)])
    pins = union([pins_n, mirror_y(pins_n)])
    socks = list(socks_n)
    for sk in socks_n:
        m = dict(sk)
        m["name"] = sk["name"].replace("P15_", "P15_S_", 1)
        m["pos"] = [sk["pos"][0], -sk["pos"][1], sk["pos"][2]]
        m["facing"] = [sk["facing"][0], -sk["facing"][1], 0]
        socks.append(m)
    G.write_openings(PID, openings_list())
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(socks, fh, indent=1)

    named = {"SM_TransepSideWalls": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_TransepSideWalls_Trim": (trim, "M_Stone_Trim_Carved", 35),
             "SM_TransepSideWalls_Pinnacles": (pins, "M_Stone_Trim_Carved", 35)}
    checks = run_checks(named)
    glb, rep, ok = G.export_part(6, PID, "transept_side_walls", named, checks,
                                 notes=NOTES)
    print(glb, rep, "ALL PASS" if ok else "FAIL")
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " :: " + c[2])
    return 0 if ok else 1


NOTES = """Built for the north arm and mirrored in y for the south arm.

Blueprint deviations:
- The aisle-junction zone y 5.5..10.5 is massing-free below z 12.5. The pointed aisle arch needs its ring and spandrel
  (z 7.6..12.5) plus a 0.5 m respond (y 10.0..10.5, z 0..7.6) to carry the clerestory wall; both are inside the wall's x range.
  The arch opening is y 6.3..10.0, springing 7.6, apex 11.4. Left jamb is the crossing pier P07 (the wall embeds in it, as in the blueprint).
- Pinnacles at the parapet ends/bay line rise to ~32.4 (above the 29.8 massing top); they are their own node
  SM_TransepSideWalls_Pinnacles and are excluded from the 0.35 m envelope check.
- Wall shafts project 0.25 m into the transept and the dado string courses 0.16 m (surface detail inside the 0.35 m rule).
"""


def run_checks(named):
    checks = []
    probes = {}
    for k, (m, _, _) in named.items():
        t = to_trimesh(m)
        st = m.status().name
        checks.append((f"{k} manifold", st == "NoError" and not m.is_empty() and t.is_watertight,
                       f"status {st}, watertight {t.is_watertight}, tris {len(t.faces)}"))
        probes[k] = Probe(m)
    mn, mx = G.massing_bbox(PID)
    mn, mx = np.array(mn), np.array(mx)
    allv = np.vstack([probes[k].t.vertices for k in ("SM_TransepSideWalls", "SM_TransepSideWalls_Trim")])
    allv = allv.copy(); allv[:, 1] = np.abs(allv[:, 1])
    lo, hi = allv.min(0), allv.max(0)
    over = max(float(mn[0] - lo[0]), float(mn[1] - lo[1]), float(hi[0] - mx[0]), float(hi[1] - mx[1]), float(hi[2] - mx[2]))
    # foundation is allowed down to -0.5
    checks.append(("bbox within massing +0.35 (walls+trim; foundation to -0.5 allowed)", over <= 0.35 + 1e-6,
                   f"max overshoot {over:.3f} m; bbox {lo.round(2).tolist()}..{hi.round(2).tolist()}, massing {mn.tolist()}..{mx.tolist()}"))
    pv = probes["SM_TransepSideWalls_Pinnacles"].t.vertices
    checks.append(("pinnacle top (documented overshoot)", pv[:, 2].max() < 33.5, f"pinnacle tops z {pv[:, 2].max():.2f}; xy within wall footprint"))
    wl = probes["SM_TransepSideWalls"]
    tr = probes["SM_TransepSideWalls_Trim"]
    both = lambda f: max(v for v in (f(wl), f(tr)) if v is not None)  # noqa: E731
    # heights
    e = wl.top(0.3, 15.0)
    checks.append(("eave / wall top 28.6", e is not None and abs(e - 28.6) < 0.02, f"probe down at (0.3,15) -> {e}"))
    pt = both(lambda p: p.top(-0.25, 16.3))
    checks.append(("parapet top 29.8", pt is not None and abs(pt - 29.8) < 0.1, f"probe down on parapet rail (-0.25,16.3) -> {pt}"))
    sill = wl.top(0.0, 17.0, 10.0)
    checks.append(("lancet sill 3.0", sill is not None and abs(sill - 3.0) < 0.15, f"sill top at window centre -> {sill}"))
    for z, want in ((24.8, True), (25.2, False)):
        h = wl.first([-3.0, 17.0, z], [1, 0, 0])
        clear = (h is None) if want else (h is not None)
        checks.append((f"lancet apex 25.0: ray at z={z} {'clear' if want else 'hits wall'}", clear, f"first hit {h}"))
    # pierce probes through all registered openings
    for op in openings_list():
        c, nrm = op["center"], op["normal"]
        zc = (op["sill"] + op["spring"]) / 2
        o = [c[0] - 3 * nrm[0], c[1], zc]
        d = [nrm[0], 0, 0]
        hit = wl.first(o, d)
        hit2 = tr.first(o, d)
        checks.append((f"opening pierce {op['family']} at {c} nrm {nrm}", hit is None and hit2 is None,
                       f"ray through window centre z={zc}: wall {hit}, trim {hit2}"))
    # aisle arch springing / clearance
    for y in (7.0, 8.15, 9.5):
        for z in (1.0, 2.0):
            h = wl.first([-2.0, y, z], [1, 0, 0])
            checks.append((f"aisle arch walk-through y={y} z={z}", h is None, f"first hit {h}"))
    ap = max(v for v in (wl.bottom(0.0, 8.15, 0.0),) if v is not None)
    checks.append(("aisle arch intrados apex 11.4", abs(ap - 11.4) < 0.1, f"upward probe at y=8.15 -> {ap:.3f}"))
    spr = wl.bottom(0.0, 9.95, 0.0)
    checks.append(("aisle arch springs ~7.6 (probe near right jamb)", spr is not None and 7.5 <= spr <= 8.4, f"upward probe at y=9.95 -> {spr}"))
    # attachments
    xface = part(BP, "P11")["massing"][0]["max"][0]
    h = wl.first([xface - 0.5, 11.0, 6.0], [1, 0, 0])
    checks.append(("attach P11-P15 touch at x=-0.5 (west face)", h is not None and abs(h - 0.5) < 0.02,
                   f"P11 massing max x {xface}; ray from x={xface-0.5} hits my wall after {h}"))
    p11e = part(BP, "P11")["massing"][1]
    xe_face = p11e["min"][0]
    h = wl.first([xe_face + 0.5, 11.0, 6.0], [-1, 0, 0])
    checks.append(("attach P11-P15 touch at x=10.5 (east face, choir aisle wall)", h is not None and abs(h - 0.5) < 0.02,
                   f"P11 choir wall min x {xe_face}; ray hits my wall after {h}"))
    ymax = float(max(probes[k].t.vertices[:, 1].max() for k in ("SM_TransepSideWalls", "SM_TransepSideWalls_Trim")))
    checks.append(("attach P16-P15 touch at y=21 (end face)", abs(ymax - 21.0) < 0.02, f"max y of P15 walls+trim {ymax:.3f}"))
    # budget
    tri = sum(len(to_trimesh(m).faces) for m, _, _ in named.values())
    checks.append(("triangle budget 120k", tri <= P["tri_budget"]["nanite"], f"{tri} tris"))
    reg = openings_list()
    checks.append(("openings registered (blueprint W_transept_side count 4)", len(reg) == 4, f"{len(reg)} registered"))
    return checks


if __name__ == "__main__":
    sys.exit(main())
