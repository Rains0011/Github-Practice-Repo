"""Step 5 - P11 aisle outer walls (north built, mirrored to south).

Wall y 10.5..11.5, z -0.5..12.5 with one 3-light window per bay (registered, not glazed), deep splayed
interior reveals, exterior hood moulds, plinth + sill string courses, interior dado wall-arcade of blind
cusped arches, interior responds carrying the aisle vault springing (z 7.6), eaves cornice with corbel
table and pierced quatrefoil parapet.  Buttress strips (P13) stay flat: no mouldings inside |x-xs|<0.77.

Run from cathedral/:  python3 src/p11_aisle_walls.py
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, to_trimesh, union  # noqa: E402
from p08_nave_walls import (Prober, glb_solids, glb_overlap, arch_roll, corbel_table, course, cut_slab, mirror_y, pierced_parapet,  # noqa: E402
                            prof_solid, segments, splay_cutter, trefoil_light, uax)
from manifold3d import Manifold  # noqa: E402

PID, STEP, SLUG = "P11", 5, "aisle_outer_walls"
Y0, Y1, YM = 10.5, 11.5, 11.0
N_OUT = np.array([0.0, 1.0, 0.0])
N_IN = -N_OUT
RUNS = [(-28.0, -0.5), (10.5, 24.0)]
STRIPS = [-21.0, -14.0, -7.0, 17.0]
SHW = 0.77                                   # keep-out half width around the P13 buttress strips (strip is 0.75)
W_W, W_SILL, W_SPRING, W_APEX = 3.4, 2.5, 7.3, 10.5
SPLAY = 0.35
WIN_X = [-24.5, -17.5, -10.5, -3.5, 13.5, 20.5]
RESPONDS = [-27.7, -21.0, -14.0, -7.0, -0.95, 10.95, 17.0]
SEGS = [(-28.0, -21.0), (-21.0, -14.0), (-14.0, -7.0), (-7.0, -0.5), (10.5, 17.0), (17.0, 24.0)]


def respond(x):
    """Half-clustered respond on the aisle face (y=10.5, projects <= 0.3 into the aisle), z 0..7.6."""
    s = []
    s.append(box((x - 0.30, Y0 - 0.14, 0.0), (x + 0.30, Y0 + 0.05, 0.5)))                      # base block
    s.append(box((x - 0.26, Y0 - 0.18, 0.5), (x + 0.26, Y0 + 0.05, 0.62)))                      # base chamfer ring (stepped)
    for dx, r, yo in ((0.0, 0.16, -0.10), (-0.21, 0.095, -0.02), (0.21, 0.095, -0.02)):
        s.append(cylinder_between((x + dx, Y0 + yo, 0.62), (x + dx, Y0 + yo, 7.2), r, r, 14))
        s.append(cylinder_between((x + dx, Y0 + yo, 7.2), (x + dx, Y0 + yo, 7.5), r, r + 0.075, 14))  # capital bell
    s.append(box((x - 0.31, Y0 - 0.30, 7.5), (x + 0.31, Y0 + 0.05, 7.6)))                        # abacus, springing 7.6
    s.append(cylinder_between((x, Y0 - 0.10, 3.9), (x, Y0 - 0.10, 4.0), 0.2, 0.2, 14))          # shaft ring mid height
    return union(s)


def build_north():
    wall, trim = [], []
    cut = []
    for xa, xb in RUNS:
        wall.append(box((xa, Y0, -0.5), (xb, Y1, 12.5)))
    strip_x = lambda lo, hi: [s for s in STRIPS if lo - SHW < s < hi + SHW]   # noqa: E731

    for xc in WIN_X:
        cut.append(splay_cutter(xc, YM, N_OUT, W_W, W_SILL, W_SPRING, W_APEX, 1.0, SPLAY))
        trim.append(G.hood_mould(W_W, W_SPRING, W_APEX, (xc, YM), uax(N_OUT), tuple(N_OUT), 0.5))
        trim.append(arch_roll(xc, YM, N_IN, W_W + 2 * SPLAY + 0.1, W_SPRING + 0.1, W_APEX + 0.45, 0.5, 0.07, sill=W_SILL))
        # blind quatrefoil roundel above the head (exterior)
        cut.append(cut_slab(G.foil(0.32, 4, (0.0, 11.3), 0.42, 0.0, 16), 0.12, (xc, YM), N_OUT, 0, 1.0))

    # ---- interior dado wall-arcade per wall segment: 4 blind cusped arches 0.5..2.3
    for xa, xb in SEGS:
        xc = (xa + xb) / 2
        usable = (xb - xa) - 0.9
        pitch = usable / 4.0
        aw = pitch - 0.3
        for i in range(4):
            cx = xc + (i - 1.5) * pitch
            sh = trefoil_light(aw, 0.52, 1.4).translate((cx - xc, 0))
            cut.append(cut_slab(sh, 0.14, (xc, YM), N_IN, 0, 1.0))
        for i in range(5):
            sx = xc + (i - 2.0) * pitch
            if i in (0, 4):
                continue
            ys = Y0 - 0.02
            trim.append(cylinder_between((sx, ys, 0.52), (sx, ys, 1.62), 0.055, 0.055, 10))
            trim.append(cylinder_between((sx, ys, 1.5), (sx, ys, 1.62), 0.08, 0.08, 10))

    # ---- interior courses: base 0..0.5 and sill string course (top 2.5), whole run
    base_prof = [(-0.05, 0.0), (0.14, 0.0), (0.14, 0.3), (0.08, 0.5), (-0.05, 0.5)]
    for xa, xb in RUNS:
        trim.append(course(xa, xb, Y0, 0.0, N_IN, base_prof))
        trim.append(course(xa, xb, Y0, 2.44, N_IN))
    # ---- exterior plinth, sill course, cornice, corbels (all broken around buttress strips)
    for xa, xb in RUNS:
        for a, b in segments(xa, xb, strip_x(xa, xb), SHW):
            trim.append(course(a, b, Y1, 0.0, N_OUT, G.PROFILE_PLINTH))
            trim.append(course(a, b, Y1, 2.44, N_OUT))
            trim.append(course(a, b, Y1, 12.5 - 0.15, N_OUT, G.PROFILE_CORNICE))
            trim.append(course(a, b, Y1, 13.38, N_OUT))
        trim += corbel_table(xa + 0.3, xb - 0.3, Y1, 12.2, +1, drop=0.5, skip=[(s, SHW + 0.1) for s in STRIPS])
    # ---- responds
    for x in RESPONDS:
        trim.append(respond(x))
    # ---- parapet
    par = [pierced_parapet(xa, xb, 11.0, 11.5, 12.5, 13.5, [s for s in STRIPS if xa < s < xb], solid_half=0.95, pitch=0.6, r=0.18)
           for xa, xb in RUNS]
    wall_solid = union(wall + par) - union(cut)
    trim = [t for t in trim if t is not None]
    return dict(wall=wall_solid, trim=union(trim))


def main():
    N = build_north()
    wall = union([N["wall"], mirror_y(N["wall"])])
    trim = union([N["trim"], mirror_y(N["trim"])])
    print(f"built: wall {len(to_trimesh(wall).faces)} trim {len(to_trimesh(trim).faces)}", flush=True)
    keep = union([box((sx - 0.77, sg * 11.3 if sg > 0 else -11.5, 0.0), (sx + 0.77, 11.5 if sg > 0 else -11.3, 13.5))
                  for sx in STRIPS for sg in (1, -1)])
    wall0 = wall
    wall = G.chip(wall, seed=1101, count=120, size=(0.08, 0.3), keep_above=0.4)
    wall = wall + (wall0 ^ keep)           # buttress landing strips stay flat (P13 touches y=+-11.5)
    trim = G.chip(trim, seed=1102, count=45, size=(0.06, 0.2), keep_above=0.8)

    openings = []
    for sgn in (1, -1):
        n = np.array([0.0, float(sgn), 0.0])
        u = np.cross([0, 0, 1.0], n)[:2]
        for xc in WIN_X:
            openings.append(dict(family="W_aisle", center=[xc, sgn * YM], u_axis=[round(float(u[0]), 3), round(float(u[1]), 3)],
                                 normal=[0.0, float(sgn)], width=W_W, sill=W_SILL, spring=W_SPRING, apex=W_APEX, depth=1.0,
                                 lights=3, splay_inside=SPLAY))
    G.write_openings(PID, openings)

    checks = run_checks(wall, trim, openings)
    named = {"SM_AisleOuterWalls": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_AisleOuterWalls_Trim": (trim, "M_Stone_Trim_Carved", 35)}
    notes = ("Blueprint deviations: none of substance. Window centres are the true bay centres (-3.5 and 13.5 for the crossing-side bays), "
             "the dado arcade is centred on each wall segment. Responds at the run ends are inset (x=-27.7, -0.95, 10.95) so they stay "
             "inside the wall run and clear of the tower / transept massing. No sockets written for P11.")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL")
    return 0 if ok else 1


def run_checks(wall, trim, openings):
    ck = []

    def add(name, ok, det):
        ck.append((name, bool(ok), det))

    for nm, m in (("wall", wall), ("trim", trim)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    tw, tt = to_trimesh(wall), to_trimesh(trim)
    mn, mx = G.massing_bbox(PID)
    for nm, t in (("wall", tw), ("trim", tt)):
        bb = t.bounds
        ox = max(mn[0] - bb[0][0], bb[1][0] - mx[0], 0.0)
        oy = max(bb[1][1] - mx[1], -bb[0][1] - mx[1], 0.0)
        oz = max(bb[1][2] - mx[2], 0.0)
        add(f"bbox {nm} within massing +0.35", ox <= 0.35 and oy <= 0.35 + 1e-6 and oz <= 0.35 and bb[0][2] >= -0.5 - 1e-6,
            f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; overshoot x{ox:.2f} y{oy:.2f} z{oz:.2f}")
        gap = [v for v in t.vertices if -0.5 + 0.02 < v[0] < 10.5 - 0.02]
        add(f"no {nm} geometry in the transept gap x -0.5..10.5", len(gap) == 0, f"{len(gap)} vertices")
    # touch against P15 faces
    lo = tw.vertices[tw.vertices[:, 0] < 5]
    hi = tw.vertices[tw.vertices[:, 0] > 5]
    add("P15 touch: wall ends flush at x=-0.5 and x=10.5", abs(lo[:, 0].max() + 0.5) < 0.02 and abs(hi[:, 0].min() - 10.5) < 0.02,
        f"max x of west run {lo[:, 0].max():.3f}, min x of east run {hi[:, 0].min():.3f}")
    p15 = glb_solids(os.path.join(ROOT, "builds", "step06_P15_transept_side_walls.glb"))
    if p15:
        mass = max(p15, key=lambda t: len(t.faces))
        V = mass.vertices
        w_hi = V[(V[:, 1] > 10.6) & (V[:, 2] < 12.4) & (V[:, 0] < 5)][:, 0].min()
        e_lo = V[(V[:, 1] > 10.6) & (V[:, 2] < 12.4) & (V[:, 0] > 5)][:, 0].max()
        ok15 = abs(w_hi - (-0.5)) < 0.02 and abs(e_lo - 10.5) < 0.02
        add("P15 touch (built GLB): transept wall faces at x=-0.5 / 10.5 meet the wall ends", ok15, f"P15 west wall min x {w_hi:.3f}, east wall max x {e_lo:.3f}")
        from geom import from_trimesh
        ov = float((wall ^ from_trimesh(mass)).volume())
        add("P11 wall does not overlap P15 mass (built GLB)", ov < 0.05, f"overlap {ov:.4f} m3")
    add("trim stays inside the wall runs", tt.vertices[tt.vertices[:, 0] < 5][:, 0].max() <= -0.5 + 1e-3 and tt.vertices[tt.vertices[:, 0] > 5][:, 0].min() >= 10.5 - 1e-3, "trim ends at x=-0.5 / 10.5")
    PW, PT = Prober(wall), Prober(trim)

    def first(o, d):
        a, b = PW.hit(o, d), PT.hit(o, d)
        c = [v for v in (a, b) if v is not None]
        return min(c) if c else None

    for sg in (1, -1):
        s = 'N' if sg > 0 else 'S'
        for xc in WIN_X:
            for z in (4.0, 6.5, 9.0):
                h = first((xc, sg * 8.5, z), (0.0, float(sg), 0.0))
                if h is not None:
                    add(f"window pierce {s} x={xc:g} z={z}", False, f"ray hit at {h:.3f}")
                    break
            else:
                add(f"window pierce {s} x={xc:g}: rays z 4/6.5/9 clear", True, "no hit through the opening")
    for xc in WIN_X:
        dn = PW.hit((xc, 11.3, 6.0), (0.0, 0.0, -1.0))
        up = PW.hit((xc, 11.3, 6.0), (0.0, 0.0, 1.0))
        hw = PW.hit((xc, 11.3, 5.0), (1.0, 0.0, 0.0))
        add(f"window sill/apex/width x={xc:g}", dn is not None and up is not None and hw is not None and abs(6 - dn - W_SILL) < 0.02 and abs(6 + up - W_APEX) < 0.02 and abs(2 * hw - W_W) < 0.02,
            f"sill {6 - dn:.3f}, apex {6 + up:.3f}, width {2 * hw:.3f}")
    eaves = PW.hit((-24.5, 10.75, 20.0), (0.0, 0.0, -1.0))
    add("eaves wall top z=12.5", eaves is not None and abs(20 - eaves - 12.5) < 0.01, f"z={20 - eaves:.3f}")
    ptop = PW.hit((-18.0, 11.25, 20.0), (0.0, 0.0, -1.0))
    add("parapet top z=13.5", ptop is not None and abs(20 - ptop - 13.5) < 0.01, f"z={20 - ptop:.3f}")
    pin = first((-24.5, 10.8, 12.65), (0.0, 1.0, 0.0))
    add("P21 touch: parapet inner face y=11.0", pin is not None and abs(10.8 + pin - 11.0) < 0.02, f"y={10.8 + pin:.3f}" if pin else "none")
    fd = PW.hit((-24.5, 8.0, -3.0), (0.0, 0.0, 1.0))
    add("foundation course to z=-0.5", tw.bounds[0][2] <= -0.499, f"min z {tw.bounds[0][2]:.3f}")
    # P13: strips flat at y=11.5, no mouldings inside the keep-out
    worst = 0.0
    bad = 0
    for sx in STRIPS:
        for dx in (-0.7, -0.35, 0.0, 0.35, 0.7):
            for z in (0.3, 1.0, 2.44, 3.5, 6.0, 9.0, 11.3, 12.2, 12.7, 13.3, 13.45):
                for sg in (1, -1):
                    h = first((sx + dx, sg * 14.0, z), (0.0, -float(sg), 0.0))
                    if h is None or abs(h - 2.5) > 0.02:
                        bad += 1
                        worst = max(worst, abs((h or 0) - 2.5))
    add("P13 touch: faces y=+-11.5 flat across all 4 strips (rays at 55 points x 2 sides each)", bad == 0, f"{bad} deviating rays, worst {worst:.3f}")
    for nm, t in (("wall", tw), ("trim", tt)):
        v = t.vertices
        nbad = sum(int(((abs(v[:, 1]) > 11.52) & (abs(v[:, 0] - sx) < 0.76)).sum()) for sx in STRIPS)
        add(f"no {nm} geometry proud of y=11.5 inside the strips", nbad == 0, f"{nbad} vertices")
    # hood/string course ends outside strips are implied by the above; ensure hoods clear
    add("openings registered: 12 W_aisle", len(openings) == 12 and all(o["family"] == "W_aisle" for o in openings), f"{len(openings)} openings")
    tri = {"wall": len(tw.faces), "trim": len(tt.faces)}
    add("triangle budget 80k", sum(tri.values()) <= 80000, f"{tri} total {sum(tri.values())}")
    return ck


if __name__ == "__main__":
    sys.exit(main())
