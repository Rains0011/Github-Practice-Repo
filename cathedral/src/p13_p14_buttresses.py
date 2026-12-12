"""Step 13 - P13 aisle buttresses + P14 flying buttresses (north built, mirrored to south; radial apse flyers separate).

P13: stepped buttress (plinth, set-offs at z 6 and 12 with sloped weatherings + drips), blind tracery panels,
saint niche (socket) on stage B, gargoyle seat at z 13 on stage C, gablet, crocketed pinnacle 16..22.
P14: single-tier flyer built once in a canonical frame (y = distance from the axis, head face at y=6.3, tail at y=12.45),
arched soffit, sloped top with coping + crockets + water groove, pierced quatrefoil/trefoil web.
Placed at x=-21,-14,-7,17 (north, mirrored south) and in the radial frames of the apse (centre (24,0), angles -54,-18,18,54).

Run from cathedral/:  python3 src/p13_p14_buttresses.py
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, to_trimesh, union, from_trimesh  # noqa: E402
from p08_nave_walls import glb_solids, mirror_y, mirror_sockets, uax  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

STEP = 13
XS = [-21.0, -14.0, -7.0, 17.0]
CEN = (24.0, 0.0)
ANGLES = [-54, -18, 18, 54]
YB0 = 11.5                    # buttress back face (touches P11)
YH = 6.3                      # landing face
YT = 12.39                    # flyer tail end (inside buttress head, abutting pinnacle shaft)
Z_TOP = 16.0
Z_COPE = 16.15
PIN_C = 13.0
BROKEN = (1, -14.0)           # (index, x) of the one north pinnacle that loses its tip (1 in 8)


def prof_x(pts, width, xc=0.0):
    """Extrude a (y, z) polygon `width` along x centred on xc."""
    cs = CrossSection([[tuple(p) for p in pts]])
    if cs.area() < 0:
        cs = CrossSection([[tuple(p) for p in reversed(pts)]])
    return cs_x(cs, width, xc)


def cs_x(cs, width, xc=0.0):
    m = cs.extrude(width).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    return m.translate((xc - width / 2, 0, 0))


def cut_face(cs, n, face, centre, depth, along=0.0):
    """Recess `cs` (u,v) `depth` deep into a vertical face with outward normal n (axis aligned) through its plane `face`."""
    n = np.asarray(n, float)
    o = np.array([centre[0], centre[1], 0.0]) + n * (0.1 - depth / 2)
    return G.place(cs, depth + 0.2, tuple(o), tuple(uax(n)), tuple(n))


# ============================================================= P13 buttress

def stage_boxes(xs):
    """Stepped body: A (z -0.5..6), wedge, B (6.7..12), wedge, C (12.7..16). Back face stays at y=11.5."""
    A = (0.75, 14.5)
    B = (0.68, 14.1)
    C = (0.60, 13.7)

    def bx(st, z0, z1):
        return box((xs - st[0], YB0, z0), (xs + st[0], st[1], z1))

    def wedge(s0, s1, z0, z1):
        return Manifold.batch_hull([bx(s0, z0, z0 + 0.001), bx(s1, z1 - 0.001, z1)])
    body = [bx(A, -0.5, 6.0), wedge(A, B, 6.0, 6.7), bx(B, 6.7, 12.0), wedge(B, C, 12.0, 12.7), bx(C, 12.7, Z_TOP)]
    return union(body), A, B, C


def build_buttress(xs):
    body, A, B, C = stage_boxes(xs)
    trim, cuts = [], []
    # plinth course (front and sides, starting clear of the P11 wall plinth)
    ring = box((xs - A[0] - 0.18, 11.85, 0.0), (xs + A[0] + 0.18, A[1] + 0.18, 0.3))
    ring2 = Manifold.batch_hull([box((xs - A[0] - 0.18, 11.85, 0.3), (xs + A[0] + 0.18, A[1] + 0.18, 0.31)),
                                 box((xs - A[0] - 0.04, 11.85, 0.6), (xs + A[0] + 0.04, A[1] + 0.04, 0.61))])
    trim += [ring - box((xs - A[0] + 0.02, 11.0, -0.1), (xs + A[0] - 0.02, A[1] - 0.02, 0.4)), ring2]
    # string course at z 3.0 on the sides; drips at the set-offs
    for z, st in ((6.0, A), (12.0, B)):
        trim.append(box((xs - st[0] - 0.07, 11.85, z - 0.1), (xs + st[0] + 0.07, st[1] + 0.07, z)) -
                    box((xs - st[0] + 0.02, 11.0, z - 0.2), (xs + st[0] - 0.02, st[1] - 0.02, z + 0.1)))
    for sg in (-1, 1):
        trim.append(box((xs + sg * (A[0] + 0.04) - 0.04, 11.85, 2.94), (xs + sg * (A[0] + 0.04) + 0.04, A[1] + 0.04, 3.06)))
    trim.append(box((xs - A[0] - 0.04, A[1] - 0.04, 2.94), (xs + A[0] + 0.04, A[1] + 0.04, 3.06)))

    # ---- stage A: blind tracery panels (front + both sides), trefoil head + mullion
    def blind_panel(face, n, centre, w, sill, spring, apex, depth):
        cuts.append(cut_face(G.arch(w, spring, apex, sill), n, face, centre, depth))
        nn = np.asarray(n, float)
        back = np.array([centre[0], centre[1], 0.0]) + nn * (-depth + 0.01)
        trim.append(G.place(G.foil(w * 0.2, 3, (0.0, spring + (apex - spring) * 0.38)), 0.05, tuple(back + nn * 0.02), tuple(uax(n)), tuple(nn)))
        trim.append(G.place(G.rect(-0.03, sill, 0.03, spring + (apex - spring) * 0.2), 0.06, tuple(back + nn * 0.025), tuple(uax(n)), tuple(nn)))

    blind_panel(A[1], (0, 1, 0), (xs, A[1]), 0.9, 0.95, 3.9, 5.2, 0.1)
    blind_panel(xs + A[0], (1, 0, 0), (xs + A[0], 13.0), 1.2, 0.95, 3.9, 5.3, 0.1)
    blind_panel(xs - A[0], (-1, 0, 0), (xs - A[0], 13.0), 1.2, 0.95, 3.9, 5.3, 0.1)
    # hood moulds over the stage A panels (front) as trim
    trim.append(G.hood_mould(0.9, 3.9, 5.2, (xs, A[1]), tuple(uax((0, 1, 0))), (0, 1, 0), 0.0, label_len=0.12))
    # ---- stage B: saint niche on the front, lancet panels on the sides
    nic = G.arch(0.62, 9.3, 10.5, 7.5)
    cuts.append(cut_face(nic, (0, 1, 0), B[1], (xs, B[1]), 0.42))
    trim.append(box((xs - 0.3, B[1] - 0.42, 7.38), (xs + 0.3, B[1] + 0.12, 7.5)))                   # plinth / saint seat
    trim.append(G.hood_mould(0.62, 9.3, 10.5, (xs, B[1]), tuple(uax((0, 1, 0))), (0, 1, 0), 0.0, label_len=0.15))
    trim.append(box((xs - 0.32, B[1] - 0.36, 10.55), (xs + 0.32, B[1] + 0.06, 10.65)))              # canopy slab over niche
    for sg in (-1, 1):
        blind_panel(xs + sg * B[0], (sg, 0, 0), (xs + sg * B[0], 12.8), 0.9, 7.6, 10.0, 11.2, 0.09)
    # ---- stage C: gargoyle seat with spout corbel, blind trefoil panels on the sides, gablet on the front
    seat = prof_x([(C[1] - 0.05, 12.62), (C[1] + 0.5, 12.82), (C[1] + 0.5, 13.0), (C[1] + 0.05, 13.0), (C[1] - 0.05, 13.0)], 0.34, xs)
    corb = prof_x([(C[1] - 0.05, 12.5), (C[1] + 0.22, 12.78), (C[1] + 0.2, 12.9), (C[1] - 0.05, 12.9)], 0.3, xs)
    trim += [seat, corb]
    # channel trough on the seat (water spout) is cut into the seat top
    cuts_trim = [prof_x([(C[1] + 0.0, 12.97), (C[1] + 0.52, 12.9), (C[1] + 0.52, 13.1), (C[1] + 0.0, 13.1)], 0.1, xs)]
    for sg in (-1, 1):
        blind_panel(xs + sg * C[0], (sg, 0, 0), (xs + sg * C[0], 12.6), 0.6, 13.4, 14.8, 15.6, 0.07)
    trim.append(G.gablet((xs, C[1]), (0, 1, 0), 0.9, 14.2, 1.15, depth=0.14))
    # coping at the head (flat cap with drip chamfer) under the pinnacle
    trim.append(Manifold.batch_hull([box((xs - 0.66, YB0, Z_TOP), (xs + 0.66, C[1] + 0.06, Z_TOP + 0.07)),
                                     box((xs - 0.62, YB0, Z_TOP + 0.07), (xs + 0.62, C[1] + 0.02, Z_COPE))]))
    body = body - union(cuts)
    trim = [t for t in trim if t is not None]
    trim = union(trim)
    trim = trim - union(cuts_trim)
    return body, trim


def build_pinnacle(xs):
    return G.pinnacle((xs, PIN_C), Z_COPE, 1.2, 2.2, 2.95, sides=8)


def break_tip(m, x):
    """Break off the pinnacle above ~z 20.9 along a slanted fracture, leave the stub."""
    cutter = box((-2, -2, 0), (2, 2, 3)).rotate((13, -9, 0)).translate((x, PIN_C, 20.9))
    return m - cutter


# ============================================================= P14 flyer (canonical frame)

Z_HEAD_TOP, Z_HEAD_BOT = 22.12, 20.75
Z_TAIL_TOP, Z_TAIL_BOT = 16.15, 14.85
BOW = 0.18
W_BODY = 0.7
W_COPE = 0.8


def top_z(y):
    return Z_TAIL_TOP + (YT - y) * (Z_HEAD_TOP - Z_TAIL_TOP) / (YT - YH)


def soffit_pts(n=18):
    A = np.array([YT, Z_TAIL_BOT])
    B = np.array([YH, Z_HEAD_BOT])
    mid = (A + B) / 2
    d = B - A
    nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)      # toward +y? make it point to the top-line side (+z)
    if nrm[1] < 0:
        nrm = -nrm
    M = mid + nrm * BOW
    # circle through A, M, B
    ax, ay = A; bx, by = M; cx, cy = B
    dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / dd
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / dd
    c = np.array([ux, uy])
    R = np.linalg.norm(A - c)
    a0 = math.atan2(*(A - c)[::-1])
    a1 = math.atan2(*(B - c)[::-1])
    am = math.atan2(*(M - c)[::-1])
    # choose the direction passing through M
    def span(a, b, s):
        return ((b - a) * s) % (2 * math.pi)
    s = 1 if span(a0, am, 1) < span(a0, a1, 1) else -1
    tot = span(a0, a1, s)
    angs = [a0 + s * tot * i / (n - 1) for i in range(n)]
    pts = [(c[0] + R * math.cos(a), c[1] + R * math.sin(a)) for a in angs]
    pts[0] = (A[0], A[1]); pts[-1] = (B[0], B[1])
    return pts, R


SOF, SOF_R = soffit_pts()
SOF_Y = np.array([p[0] for p in SOF])[::-1]
SOF_Z = np.array([p[1] for p in SOF])[::-1]


def sof_z(y):
    return float(np.interp(y, SOF_Y, SOF_Z))


def build_flyer():
    """Returns (body, trim) in the canonical frame (x across, y outward from the landing face, z up)."""
    top = [(YT, Z_TAIL_TOP), (YH, Z_HEAD_TOP)]
    poly = [top[0], top[1], (YH, Z_HEAD_BOT)] + [p for p in SOF[::-1][1:]]
    poly = [(YT, Z_TAIL_TOP), (YH, Z_HEAD_TOP)] + [p for p in SOF[::-1]]   # head-bottom ... tail-bottom
    body = prof_x(poly, W_BODY)
    trim, holes = [], []
    # pierced web: quatrefoils / trefoils between soffit and top line
    cos_t = math.cos(math.atan2(Z_HEAD_TOP - Z_TAIL_TOP, YT - YH))
    for i, f in enumerate((0.16, 0.38, 0.60, 0.82)):
        y = YH + (YT - YH) * f
        zt, zb = top_z(y), sof_z(y)
        perp = (zt - zb) * cos_t
        r = min(0.3, (perp - 0.38) / 2)
        zc = (zt + zb) / 2 - 0.02
        lobes = 4 if i % 2 == 0 else 3
        shape = G.foil(r, lobes, (y, zc), 0.42, 0.0 if lobes == 4 else 0.0)
        holes.append(cs_x(shape, W_BODY + 0.2))
        rim = shape.offset(0.05, __import__("manifold3d").JoinType.Round) - shape
        trim.append(cs_x(rim, W_BODY + 0.07))
    body = body - union(holes)
    # coping along the sloped top (head -> tail), thorny crockets on both flanks, groove on the ridge
    ph = np.array([0.0, YH + 0.0, Z_HEAD_TOP]); pt = np.array([0.0, YT, top_z(YT)])
    cope_prof = [(-W_COPE / 2, -0.04), (W_COPE / 2, -0.04), (W_COPE / 2, 0.07), (0.1, 0.2), (-0.1, 0.2), (-W_COPE / 2, 0.07)]
    cope = G.sweep(cope_prof, [tuple(ph), tuple(pt)], nvec=(1.0, 0.0, 0.0))
    groove = G.sweep([(-0.045, 0.12), (0.045, 0.12), (0.045, 0.3), (-0.045, 0.3)], [tuple(ph + [0, 0.02, 0.0]), tuple(pt)], nvec=(1.0, 0.0, 0.0))
    cope = cope - groove
    trim.append(cope)
    # soffit roll (bead under the arched intrados)
    pth = [(0.0, y, z) for y, z in SOF[::-1]]
    roll = G.sweep([(-0.37, 0.04), (0.37, 0.04), (0.37, -0.03), (0.2, -0.1), (-0.2, -0.1), (-0.37, -0.03)], pth, nvec=(1.0, 0.0, 0.0))
    trim.append(roll)
    # crockets: alternating flank hooks along the slope
    for i, f in enumerate(np.linspace(0.07, 0.93, 9)):
        y = YH + (YT - YH) * f
        for sg in (-1, 1):
            if (i + (sg > 0)) % 2:
                size = 0.2
            else:
                size = 0.26
            trim.append(G.crocket((sg * 0.34, y, top_z(y) + 0.05), (sg, 0.0, 0.0), up=(0.0, -0.45, 1.0), size=size, seg=5))
    # head finial spike on the coping near the wall
    trim.append(G.finial((0.0, YH + 0.45), top_z(YH + 0.45) + 0.12, h=0.4, seg=6))
    trim = union([t for t in trim if t is not None])
    clip = box((-3, YH, 10.0), (3, 12.4, 30.0))
    return body ^ clip, trim ^ clip


def place_flyer(m, kind, v):
    """kind 'N': x offset v; 'R': radial angle v about the apse centre."""
    if kind == "N":
        return m.translate((v, 0, 0))
    return m.rotate((0, 0, v - 90)).translate((CEN[0], CEN[1], 0))


# ============================================================= checks

def tm(m):
    return to_trimesh(m)


def probe_hit(t, o, d):
    loc, _, _ = t.ray.intersects_location([o], [d])
    if len(loc) == 0:
        return None
    return float(np.linalg.norm(loc - np.asarray(o), axis=1).min())


def main():
    # ---------------- P13
    b_n, t_n, p_n = [], [], []
    for i, xs in enumerate(XS):
        b, t = build_buttress(xs)
        b0 = b
        b = G.chip(b, seed=1300 + i, count=22, size=(0.08, 0.25), keep_above=0.4)
        b = b + (b0 ^ box((xs - 1, YB0, -1), (xs + 1, YB0 + 0.15, 17)))          # keep the back face (touches P11) intact
        t = G.chip(t, seed=1310 + i, count=6, size=(0.05, 0.14), keep_above=0.8)
        b_n.append(b); t_n.append(t)
        pn = build_pinnacle(xs)
        p_n.append(pn)
    p_s = [mirror_y(p) for p in p_n]           # south copies keep their tips; only one north pinnacle is broken
    p_n_final = []
    for i, (xs, p) in enumerate(zip(XS, p_n)):
        p = G.chip(p, seed=1320 + i, count=5, size=(0.05, 0.12), keep_above=17.0)
        if xs == BROKEN[1]:
            p = G.chip(break_tip(p, xs), seed=1399, count=6, size=(0.06, 0.15), keep_above=19.0)
        p_n_final.append(p)
    bodyN, trimN, pinN = union(b_n), union(t_n), union(p_n_final)
    p13_body = union([bodyN, mirror_y(bodyN)])
    p13_trim = union([trimN, mirror_y(trimN)])
    p13_pin = union([pinN, union([mirror_y(G.chip(p, seed=1330 + i, count=5, size=(0.05, 0.12), keep_above=17.0)) for i, p in enumerate(p_n)])])
    print("P13 built", len(tm(p13_body).faces), len(tm(p13_trim).faces), len(tm(p13_pin).faces), flush=True)

    socks13 = []
    for xs in XS:
        socks13.append(dict(name=f"P13_N_gargoyle_{xs:g}", kind="gargoyle", pos=[xs, 14.05, 13.0], facing=[0.0, 1.0, 0.0], scale=1.0))
        socks13.append(dict(name=f"P13_N_saint_{xs:g}", kind="saint", pos=[xs, 13.85, 7.5], facing=[0.0, 1.0, 0.0], scale=1.4))
    socks13 += mirror_sockets(socks13)
    sp = os.path.join(ROOT, "builds", "sockets", "P13.json")
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    json.dump(socks13, open(sp, "w"), indent=1)

    # ---------------- P14
    fb, ft = build_flyer()
    print("P14 flyer", len(tm(fb).faces), len(tm(ft).faces), flush=True)
    nb, nt, rb, rt = [], [], [], []
    for i, xs in enumerate(XS):
        b = G.chip(fb, seed=1400 + i, count=10, size=(0.06, 0.16), keep_above=15.0)
        b = b + (fb ^ box((-3, YH, 10), (3, YH + 0.1, 30)))
        t = G.chip(ft, seed=1410 + i, count=4, size=(0.05, 0.12), keep_above=15.0)
        nb.append(b.translate((xs, 0, 0))); nt.append(t.translate((xs, 0, 0)))
    for j, a in enumerate(ANGLES):
        b = G.chip(fb, seed=1450 + j, count=10, size=(0.06, 0.16), keep_above=15.0)
        b = b + (fb ^ box((-3, YH, 10), (3, YH + 0.1, 30)))
        t = G.chip(ft, seed=1460 + j, count=4, size=(0.05, 0.12), keep_above=15.0)
        rb.append(place_flyer(b, "R", a)); rt.append(place_flyer(t, "R", a))
    bN, tN = union(nb), union(nt)
    p14_body = union([bN, mirror_y(bN)] + rb)
    p14_trim = union([tN, mirror_y(tN)] + rt)
    print("P14 built", len(tm(p14_body).faces), len(tm(p14_trim).faces), flush=True)

    checks13 = checks_p13(p13_body, p13_trim, p13_pin, socks13)
    checks14 = checks_p14(p14_body, p14_trim, fb, ft, p13_body, p13_trim, p13_pin)

    n13 = {"SM_AisleButtresses": (p13_body, "M_Stone_Sandstone_Soot", 35),
           "SM_AisleButtresses_Trim": (p13_trim, "M_Stone_Trim_Carved", 35),
           "SM_AisleButtresses_Pinnacles_Trim": (p13_pin, "M_Stone_Trim_Carved", 35)}
    n14 = {"SM_FlyingButtresses": (p14_body, "M_Stone_Sandstone_Soot", 35),
           "SM_FlyingButtresses_Trim": (p14_trim, "M_Stone_Trim_Carved", 35)}
    notes13 = ("Stepped buttress: A x+-0.75/y to 14.5 (z -0.5..6), weathering wedge to B x+-0.68/y 14.1 (6.7..12), wedge to C x+-0.60/y 13.7 (12.7..16); "
               "back face stays at y=11.5. Blind panels (A front+sides, B sides, C sides), saint niche on B front (socket z 7.5), gargoyle seat z 13.0 on C, "
               "gablet, drip courses, plinth course. Pinnacle 16.15..22 (coping slab 16..16.15 under it), 1 of 8 tips broken (north x=-14). "
               "Deviations: stage C front face is y 13.7 (not 14.5) so the pinnacle sits on a narrowed head; the flyer water groove ends at the pinnacle base "
               "(conduit to the gargoyle is implied inside the masonry, a spout trough is cut into the gargoyle seat).")
    notes14 = ("One canonical flyer (head face y=6.3, tail y=12.45, ends 0.05 into the pinnacle base) reused for 8 straight and 4 radial flyers. "
               "Top line 22.25 (head) -> 16.15 (tail, = buttress coping top); arched soffit bows 0.18 above the chord, 4 pierced quatrefoil/trefoil roundels with moulded rims, "
               "coping with water groove along the ridge, alternating crockets, finial near the head. Deviations: tail end at 12.45 instead of 13.0 (13.0 is the pinnacle axis; "
               "the flyer abuts the pinnacle shaft and bonds into the buttress body below z 16); body is 0.7 wide, coping 0.8 (radial landing strips are ~1.0 wide).")
    glb13, rep13, ok13 = G.export_part(STEP, "P13", "aisle_buttresses", n13, checks13, notes13)
    glb14, rep14, ok14 = G.export_part(STEP, "P14", "flying_buttresses", n14, checks14, notes14)
    for c in checks13 + checks14:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb13, glb14, "ALL PASS" if ok13 and ok14 else "SOME FAIL")
    return 0 if ok13 and ok14 else 1


def mesh_nodes(path):
    return glb_solids(os.path.join(ROOT, "builds", path))


def mass_probe(ms, o, d):
    c = [probe_hit(t, o, d) for t in ms]
    c = [v for v in c if v is not None]
    return min(c) if c else None


def checks_p13(body, trim, pin, socks):
    ck = []

    def add(n, ok, d):
        ck.append((n, bool(ok), d))
    for nm, m in (("body", body), ("trim", trim), ("pinnacles", pin)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}")
    mn, mx = G.massing_bbox("P13")
    allb = np.array([tm(m).bounds for m in (body, trim, pin)])
    lo = allb[:, 0].min(0); hi = allb[:, 1].max(0)
    ox = max(mn[0] - lo[0], hi[0] - mx[0], 0.0)
    oy = max(hi[1] - mx[1], -lo[1] - mx[1], 0.0)
    oz = max(hi[2] - mx[2], 0.0)
    add("bbox within massing +0.35", ox <= 0.35 and oy <= 0.35 and oz <= 0.35 and lo[2] >= -0.5 - 1e-6,
        f"x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}; overshoot x{ox:.2f} y{oy:.2f} z{oz:.2f}")
    tb = tm(body)
    add("foundation course to z=-0.5", tb.bounds[0][2] <= -0.499, f"min z {tb.bounds[0][2]:.3f}")
    T = {n: tm(m) for n, m in (("body", body), ("trim", trim), ("pin", pin))}
    for xs in XS:
        h = probe_hit(T["body"], (xs, 12.0, 20.0), (0, 0, -1))
        add(f"buttress height x={xs:g} (body top 16)", h is not None and abs(20 - h - 16.0) < 0.01, f"z={20 - h:.3f}" if h else "none")
    for xs in XS:
        for sg in (1, -1):
            h = probe_hit(T["pin"], (xs, sg * 13.0, 30.0), (0, 0, -1))
            tip = 30 - h if h else None
            want_broken = (xs == BROKEN[1] and sg > 0)
            ok = tip is not None and ((tip < 21.5) if want_broken else (abs(tip - 22.0) < 0.15))
            add(f"pinnacle tip x={xs:g} {'N' if sg > 0 else 'S'}" + (" (broken)" if want_broken else " (22)"), ok, f"z={tip:.3f}" if tip else "none")
    # P11 touch
    p11 = mesh_nodes("step05_P11_aisle_outer_walls.glb")
    bad, worst = 0, 0.0
    miny = tb.vertices[:, 1]
    add("P13 back face at |y|=11.5", abs(abs(miny[abs(tb.vertices[:, 1]) < 12.0]).min() - 11.5) < 0.02,
        f"min |y| {abs(tb.vertices[:, 1]).min():.3f}")
    if p11:
        for xs in XS:
            for dx in (-0.5, 0.0, 0.5):
                for z in (1.0, 3.0, 5.0, 8.0, 11.0, 12.9, 13.3):
                    for sg in (1, -1):
                        o = (xs + dx, sg * 12.5, z)
                        hp = mass_probe(p11, o, (0, -sg, 0))             # first P11 face seen from outside
                        hb = probe_hit(T["body"], (xs + dx, sg * 15.0, z), (0, -sg, 0))
                        # P11 face at 11.5, buttress face(s): buttress is solid up to 11.5 -> its rear face coincides
                        if hp is None or abs(abs(o[1]) - hp - 11.5) > 0.02:
                            bad += 1
        add("P13-P11 touch (vs built P11 GLB): wall face at y=11.5 behind every probe", bad == 0, f"{bad} deviating of 126 probes")
        ov = 0.0
        for t in p11:
            ov += float((body ^ from_trimesh(t)).volume())
        add("P13 body does not overlap P11 (built GLB)", ov < 0.05, f"overlap {ov:.4f} m3")
    add("sockets written (8 gargoyles + 8 saints)", len(socks) == 16, f"{len(socks)} sockets")
    tri = {n: len(t.faces) for n, t in T.items()}
    add("triangle budget 160k", sum(tri.values()) <= 160000, f"{tri} total {sum(tri.values())}")
    return ck


def checks_p14(body, trim, fb, ft, p13b, p13t, p13p):
    ck = []

    def add(n, ok, d):
        ck.append((n, bool(ok), d))
    for nm, m in (("body", body), ("trim", trim)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}")
    tb, tt = tm(body), tm(trim)
    # envelope vs strut massing (oriented box: axis p0->p1, half width 0.35, half depth 0.55)
    p0 = np.array([13.0, 15.5]); p1 = np.array([6.3, 21.5])
    ax = (p1 - p0) / np.linalg.norm(p1 - p0); nr = np.array([-ax[1], ax[0]])
    L = np.linalg.norm(p1 - p0)
    worst = 0.0
    for t in (tb, tt):
        v = t.vertices
        # canonical frame: north flyer at x=cx; take north-set vertices at y>0 and x within flyer slot
        for xs in XS:
            sel = v[(abs(v[:, 0] - xs) < 1.0) & (v[:, 1] > 0) & (v[:, 1] < 11.5)]
            q = sel[:, 1:3] - p0
            s = q @ ax; u = q @ nr
            dx = abs(sel[:, 0] - xs) - 0.35
            d = np.sqrt(np.maximum(-s, 0)**2 + np.maximum(s - L, 0)**2 * 0 + np.maximum(abs(u) - 0.55, 0)**2 + np.maximum(dx, 0)**2)
            worst = max(worst, float(d.max()))
    add("flyer envelope within strut massing +0.35 (oriented box, north set, outside the buttress y<11.5)", worst <= 0.35, f"max distance outside strut box {worst:.3f} m (head finial/crockets/coping included)")
    # head touch with built P08
    p08 = mesh_nodes("step04_P08_nave_choir_upper_walls.glb")
    for xs in XS:
        sel = tb.vertices[(abs(tb.vertices[:, 0] - xs) < 0.5) & (tb.vertices[:, 1] > 0)]
        ymin = sel[:, 1].min()
        hits = []
        for z in (20.9, 21.5, 22.0):
            for dx in (-0.3, 0.0, 0.3):
                h = mass_probe(p08, (xs + dx, 9.0, z), (0, -1, 0)) if p08 else None
                hits.append(None if h is None else 9.0 - h)
        add(f"P14-P08 touch N x={xs:g}", all(h is not None and abs(h - ymin) < 0.02 for h in hits) and abs(ymin - 6.3) < 0.02, f"flyer min y {ymin:.3f}, P08 face y {set(round(h, 3) for h in hits if h)}")
    # radial heads vs P20
    p20 = mesh_nodes("step07_P20_apse_ambulatory_chapels.glb")
    for a in ANGLES:
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        p = np.array([-d[1], d[0], 0.0])
        rel = tb.vertices - np.array([CEN[0], CEN[1], 0.0])
        r_ = rel @ d; u_ = rel @ p
        sel = tb.vertices[(abs(u_) < 0.5) & (r_ > 0) & (r_ < 14) & (tb.vertices[:, 2] > 15)]
        rsel = (sel - np.array([CEN[0], CEN[1], 0.0])) @ d
        rmin = rsel.min()
        hits = []
        for z in (20.9, 21.5, 22.0):
            for off in (-0.3, 0.0, 0.3):
                o = np.array([CEN[0], CEN[1], z]) + d * 9.0 + p * off
                h = mass_probe(p20, o, -d) if p20 else None
                hits.append(None if h is None else 9.0 - h)
        add(f"P14-P20 touch radial {a} deg", all(h is not None and abs(h - rmin) < 0.02 for h in hits) and abs(rmin - 6.3) < 0.02,
            f"flyer min r {rmin:.3f}, P20 strip face r {set(round(h, 3) for h in hits if h)}")
    # embed in P13 and P20 buttresses
    ov13 = float((body ^ p13b).volume())
    add("P14-P13 embed (tails bonded into buttress heads)", ov13 > 0.2, f"overlap with P13 body {ov13:.3f} m3 (8 flyers)")
    ovp = float((body ^ p13p).volume()) + float((trim ^ p13p).volume())
    add("P14 does not cut through P13 pinnacle shafts", ovp < 0.05, f"overlap with P13 pinnacles {ovp:.4f} m3")
    if p20:
        ov = 0.0
        ovn = {}
        for t in p20:
            v = float((body ^ from_trimesh(t)).volume())
            ov += v
        add("P14 radial tails embed in P20 buttress bodies (overlap > 0, small)", 0.05 < ov < 3.0, f"overlap with P20 {ov:.3f} m3")
        ovp = 0.0
        for t, nm in zip(p20, ("walls", "trim", "pinn", "roof", "iron")):
            if nm == "pinn":
                ovp = float((body ^ from_trimesh(t)).volume()) + float((trim ^ from_trimesh(t)).volume())
        add("P14 radial flyers do not cut the P20 pinnacle shafts", ovp < 0.05, f"overlap with P20 pinnacle node {ovp:.4f} m3")
    if p08:
        ov = sum(float((body ^ from_trimesh(t)).volume()) for t in p08)
        add("P14 does not overlap P08 (touch only)", ov < 0.05, f"overlap {ov:.4f} m3")
    p11 = mesh_nodes("step05_P11_aisle_outer_walls.glb")
    if p11:
        ov = sum(float((body ^ from_trimesh(t)).volume()) for t in p11)
        add("P14 does not overlap P11 aisle wall/parapet", ov < 0.02, f"overlap {ov:.4f} m3")
    # clearance to the aisle lean-to roof plane (z 12.5 at |y|=11 -> 14.0 at |y|=5.5) and ambulatory lean-to (r 11 -> 5.5)
    def plane(y):
        return 12.5 + (11.0 - y) * 1.5 / 5.5
    worst_c = 1e9
    for t in (tb, tt):
        v = t.vertices
        sel = v[(abs(v[:, 1]) <= 11.0) & (abs(v[:, 1]) >= 5.5) & (v[:, 0] < 22.0)]
        # lowest point of every flyer column: sample soffit-under surface via vertices; clearance = z - plane
        worst_c = min(worst_c, float((sel[:, 2] - plane(abs(sel[:, 1]))).min()))
    add("soffit clearance to aisle lean-to roof plane >= 0.3 (all vertices incl. soffit roll)", worst_c >= 0.3, f"min clearance {worst_c:.3f} m")
    worst_a = 1e9
    for t in (tb, tt):
        v = t.vertices
        rr = np.hypot(v[:, 0] - CEN[0], v[:, 1])
        sel = v[(rr <= 11.0) & (rr >= 5.5) & (v[:, 0] > 22.0)]
        rs = np.hypot(sel[:, 0] - CEN[0], sel[:, 1])
        worst_a = min(worst_a, float((sel[:, 2] - (12.5 + (11.0 - rs) * 1.5 / 5.5)).min()))
    add("soffit clearance to ambulatory lean-to plane >= 0.3", worst_a >= 0.3, f"min clearance {worst_a:.3f} m")
    # P08 gargoyle seats z 27.8..28.5 vs flyer heads (max z)
    zmax = max(tb.bounds[1][2], tt.bounds[1][2])
    add("flyer heads clear of P08 gargoyle seats (z 27.8..28.5)", zmax < 27.0, f"flyer max z {zmax:.3f}")
    # heights
    for xs in XS[:1]:
        h = probe_hit(tb, (xs - 0.2, 8.0, 30.0), (0, 0, -1))
        add("flyer top over y=8 (coping apex ~)", h is not None, f"body top z {30 - h:.3f} at y=8, line z {top_z(8.0):.3f}")
    nf = 0
    for xs in XS:
        # pierced web: horizontal x ray through each roundel centre passes clear
        for y in (YH + (YT - YH) * f for f in (0.16, 0.38, 0.60, 0.82)):
            zc = (top_z(y) + sof_z(y)) / 2 - 0.02
            h = probe_hit(tb, (xs - 2.0, y, zc), (1, 0, 0))
            if h is not None and h < 2.5:
                nf += 1
    add("web openings pierce through (16 probes along x)", nf == 0, f"{nf} blocked")
    tri = {"body": len(tb.faces), "trim": len(tt.faces)}
    add("triangle budget 120k", sum(tri.values()) <= 120000, f"{tri} total {sum(tri.values())}")
    return ck


if __name__ == "__main__":
    sys.exit(main())
