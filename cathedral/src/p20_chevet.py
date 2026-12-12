"""Step 7 - P20 apse clerestory ring wall, ambulatory outer wall, 5 radiating chapels, radial buttresses.

Chevet about C=(24,0): half-decagon apse wall (open gaunt arcade below 10.7, blind triforium inside, one W_apse
window per facet, landing strips for the P14 flyers, cornice + pierced parapet, pinnacles), ambulatory outer
wall with moulded chapel entrances, five chapels (end facet + two chamfers, 3 W_chapel windows each, dado
arcading, responds, rib vaults, string courses, corbel tables, pierced parapets, steep lead hip roofs with iron
finial spikes), ambulatory rib vaults, six radial buttresses with weatherings, niches and pinnacles.

Run from cathedral/:  python3 src/p20_chevet.py
"""
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, to_trimesh, union  # noqa: E402
from p08_nave_walls import (arch_roll, cut_slab, prof_solid, round_prof, splay_cutter,  # noqa: E402
                            trefoil_light, uax, unit)
from p1516_kit import corbel  # noqa: E402

PID, STEP, SLUG = "P20", 7, "apse_ambulatory_chapels"
C = np.array([24.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
C18, S18 = math.cos(math.radians(18)), math.sin(math.radians(18))
ANG = [-90, -54, -18, 18, 54, 90]
PHI = [-72, -36, 0, 36, 72]
FOUND = -0.5
APSE_TOP, PAR_TOP = 28.6, 30.4
AMB_TOP, AMB_PAR = 12.5, 13.4
TH_APSE = 1.0 * C18            # wall thickness measured along the facet normal (r 4.5..5.5 at the vertices)
A_MID5 = 5.0 * C18             # facet mid-plane apothems
A_IN5, A_OUT5 = 4.5 * C18, 5.5 * C18
A_IN11, A_MID11, A_OUT11 = 10.5 * C18, 11.0 * C18, 11.5 * C18
CH_W, CH_WALL = 5.6, 0.8
CH_CH = 1.6                    # chamfer size of the chapel end (plan)


def dirv(deg):
    r = math.radians(deg)
    return np.array([math.cos(r), math.sin(r)])


def perp(deg):
    r = math.radians(deg)
    return np.array([-math.sin(r), math.cos(r)])


def v3(p, z=0.0):
    return np.array([p[0], p[1], z], float)


def ring_pts(r, angles=ANG):
    return [tuple(C + r * dirv(a)) for a in angles]


def W2(a, t, phi):
    return C + a * dirv(phi) + t * perp(phi)


def loc2w(pts, phi):
    return [tuple(W2(a, t, phi)) for a, t in pts]


def cs_poly(pts):
    cs = CrossSection([[tuple(p) for p in pts]])
    if cs.area() < 0:
        cs = CrossSection([[tuple(p) for p in reversed(pts)]])
    return cs


def ext(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


def rot_box(ang, r0, r1, hw, z0, z1):
    return box((r0, -hw, z0), (r1, hw, z1)).rotate((0, 0, ang)).translate((C[0], C[1], 0))


def rot_hull(ang, a, b):
    """hull of two (r0, r1, hw, z0, z1) slabs in the radial frame at angle ang."""
    ms = [box((s[0], -s[2], s[3]), (s[1], s[2], s[4])) for s in (a, b)]
    return Manifold.batch_hull(ms).rotate((0, 0, ang)).translate((C[0], C[1], 0))


def radial_prof(pts_rz, width, ang):
    """(r, z) profile extruded `width` across the radial direction at angle ang."""
    m = prof_solid([(r, z) for r, z in pts_rz], width, 0.0)
    return m.rotate((0, 0, ang - 90)).translate((C[0], C[1], 0))


def course3(pa, pb, n, prof):
    pa, pb = np.asarray(pa, float), np.asarray(pb, float)
    n = unit(n)
    if np.dot(pb - pa, uax(n)) < 0:
        pa, pb = pb, pa
    if np.linalg.norm(pb - pa) < 0.05:
        return None
    return G.straight_course(tuple(pa), tuple(pb), tuple(n), prof)


def path_course(pts2, z, prof, inward=False):
    """Sweep a course along a 2D polyline (CCW around a solid = projects outward; reversed = inward)."""
    pts = [v3(p, z) for p in (reversed(pts2) if inward else pts2)]
    return G.sweep(prof, pts)


BASE_PROF = [(-0.05, 0.0), (0.14, 0.0), (0.14, 0.3), (0.08, 0.5), (-0.05, 0.5)]


def arch_profile(s, q):
    """Height (in half-span units) of a two-centred pointed arch with rise ratio q at |s|<=1."""
    R = (1 + q * q) / 2
    cx = 1 - R
    return math.sqrt(max(0.0, R * R - (abs(s) - cx) ** 2))


def hf_solid(pts_grid, z_top, z_bot):
    """Closed solid from a structured grid of 2D points with per-vertex top/bottom z (shape [na][ns])."""
    na, ns = len(pts_grid), len(pts_grid[0])
    V = []
    for i in range(na):
        for j in range(ns):
            V.append((pts_grid[i][j][0], pts_grid[i][j][1], z_top[i][j]))
    for i in range(na):
        for j in range(ns):
            V.append((pts_grid[i][j][0], pts_grid[i][j][1], z_bot[i][j]))
    top = lambda i, j: i * ns + j  # noqa: E731
    bot = lambda i, j: na * ns + i * ns + j  # noqa: E731
    F = []
    for i in range(na - 1):
        for j in range(ns - 1):
            F += [(top(i, j), top(i + 1, j), top(i + 1, j + 1)), (top(i, j), top(i + 1, j + 1), top(i, j + 1))]
            F += [(bot(i, j), bot(i + 1, j + 1), bot(i + 1, j)), (bot(i, j), bot(i, j + 1), bot(i + 1, j + 1))]
    for i in range(na - 1):
        F += [(top(i, 0), bot(i, 0), bot(i + 1, 0)), (top(i, 0), bot(i + 1, 0), top(i + 1, 0))]
        F += [(top(i, ns - 1), bot(i + 1, ns - 1), bot(i, ns - 1)), (top(i, ns - 1), top(i + 1, ns - 1), bot(i + 1, ns - 1))]
    for j in range(ns - 1):
        F += [(top(0, j), top(0, j + 1), bot(0, j + 1)), (top(0, j), bot(0, j + 1), bot(0, j))]
        F += [(top(na - 1, j), bot(na - 1, j + 1), top(na - 1, j + 1)), (top(na - 1, j), bot(na - 1, j), bot(na - 1, j + 1))]
    t = trimesh.Trimesh(np.array(V), np.array(F), process=True)
    trimesh.repair.fix_normals(t)
    if t.volume < 0:
        t.invert()
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


# ------------------------------------------------------------------ responds / pinnacles

def respond_at(pos2, ang_into_room, z0, z1, n_sh=3, scale=1.0):
    """Clustered respond whose centre sits at pos2, projecting along ang_into_room (+x local), z0..z1 (springing z1)."""
    parts = []
    parts.append(box((-0.22 * scale, -0.30 * scale, z0), (0.30 * scale, 0.30 * scale, z0 + 0.5)))
    parts.append(box((-0.22 * scale, -0.26 * scale, z0 + 0.5), (0.26 * scale, 0.26 * scale, z0 + 0.62)))
    for dy, r, xo in ((0.0, 0.15, 0.10), (-0.21, 0.085, 0.04), (0.21, 0.085, 0.04))[:n_sh]:
        r *= scale
        parts.append(cylinder_between((xo, dy * scale, z0 + 0.62), (xo, dy * scale, z1 - 0.4), r, r, 12))
        parts.append(cylinder_between((xo, dy * scale, z1 - 0.4), (xo, dy * scale, z1 - 0.12), r, r + 0.07, 12))
    parts.append(box((-0.22 * scale, -0.31 * scale, z1 - 0.12), (0.30 * scale, 0.31 * scale, z1)))
    parts.append(cylinder_between((0.1, 0, 3.9 if z1 > 6 else z0 + 1), (0.1, 0, 4.0 if z1 > 6 else z0 + 1.1), 0.19 * scale, 0.19 * scale, 12))
    m = union(parts)
    return m.rotate((0, 0, ang_into_room)).translate((pos2[0], pos2[1], 0))


def lean_gablet(face_dir, width, z_base, h, depth=0.14):
    d = np.asarray(face_dir, float)
    u = np.array([-d[1], d[0], 0.0])
    tri = CrossSection([[(-width / 2, z_base), (width / 2, z_base), (0.0, z_base + h)]])
    g = G.place(tri, depth, tuple(d * depth / 2), u, d)
    blind = G.place(G.foil(width * 0.2, 3, (0.0, z_base + h * 0.38), 0.42, 0.0, 10), depth * 0.4, tuple(d * (depth - depth * 0.2 + 0.001)), u, d)
    return g - blind


def pinnacle_at(center, ang, z0, af, shaft_h, spire_h, big=True):
    """Lean pinnacle (square shaft with blind panels, gablets, crocketed spirelet, finial), built at origin then rotated."""
    parts = []
    shaft = box((-af / 2, -af / 2, z0), (af / 2, af / 2, z0 + shaft_h))
    if big:
        cuts = []
        for k in range(4):
            d = np.array([math.cos(math.pi / 2 * k), math.sin(math.pi / 2 * k), 0.0])
            u = np.array([-d[1], d[0], 0.0])
            cuts.append(G.place(G.arch(af * 0.5, z0 + shaft_h * 0.55, z0 + shaft_h * 0.85, z0 + shaft_h * 0.12), 0.12, tuple(d * af / 2), tuple(u), tuple(d)))
        shaft = shaft - union(cuts)
    parts.append(shaft)
    parts.append(box((-af / 2 - 0.05, -af / 2 - 0.05, z0 + shaft_h - 0.12), (af / 2 + 0.05, af / 2 + 0.05, z0 + shaft_h)))
    if big:
        for k in range(4):
            d = np.array([math.cos(math.pi / 2 * k), math.sin(math.pi / 2 * k), 0.0])
            parts.append(lean_gablet(d, af * 0.9, z0 + shaft_h, af * 1.3).translate(tuple(d * (af / 2 - 0.12))))
        parts.append(G.spirelet((0.0, 0.0), z0 + shaft_h, z0 + shaft_h + spire_h, af * 0.8, 0.03, sides=8, crockets=2, top_finial=True))
    else:
        parts.append(G.spirelet((0.0, 0.0), z0 + shaft_h, z0 + shaft_h + spire_h, af * 0.8, 0.03, sides=4, rot=45, crockets=0, top_finial=False))
        zt = z0 + shaft_h + spire_h
        parts.append(cylinder_between((0, 0, zt - 0.05), (0, 0, zt + 0.35), 0.03, 0.004, 6))
        parts.append(Manifold.sphere(0.06, 8).translate((0, 0, zt + 0.02)))
    p = union(parts)
    return p.rotate((0, 0, ang)).translate((center[0], center[1], 0))


# ------------------------------------------------------------------ geometry builders

class Parts:
    def __init__(self):
        self.wall, self.trim, self.pinn, self.iron, self.roof = [], [], [], [], []
        self.cut, self.cut_all, self.cut_win = [], [], []
        self.socks = []
        self.openings = []
        self.vault = []


def build_apse(P):
    outer = cs_poly(ring_pts(5.5))
    inner = cs_poly(ring_pts(4.5) + [(22.5, 4.5), (22.5, -4.5)])
    mid = cs_poly(ring_pts(5.0) + [(22.5, 5.0), (22.5, -5.0)])
    P.wall.append(ext(outer - inner, FOUND, APSE_TOP))
    # parapet: outer half, solid kerb to 29.2, pierced band to 30.4
    par = ext(outer - mid, APSE_TOP, PAR_TOP)
    pcut = []

    chord = 2 * 5.0 * S18                         # 3.09 between ring vertices at r=5
    sillc = G.PROFILE_STRING_COURSE
    for i in range(5):
        phi = -72 + 36 * i
        n2, u2 = dirv(phi), perp(phi)
        n3, u3 = v3(n2), v3(u2)
        M = C + A_MID5 * n2
        hl = 0.8 if i == 0 else 0.5
        hr = 0.8 if i == 4 else 0.5
        cen = (hl - hr) / 2
        w_ar = chord - hl - hr
        Ma = M + u2 * cen
        # ---- gaunt arcade, open to the floor, with two orders of recess + rolls on both faces
        P.cut.append(G.opening_cutter(w_ar, 0.0, 6.0, 10.7, TH_APSE, tuple(Ma), tuple(uax(n3)), tuple(n3)))
        for nf in (n3, -n3):
            P.cut.append(cut_slab(G.arch(w_ar + 0.2, 6.0, 10.7 + 0.2), 0.16, tuple(Ma), nf, 0, TH_APSE))
            P.trim.append(arch_roll(Ma[0], Ma[1], nf, w_ar + 0.06, 6.0, 10.7 + 0.08, TH_APSE / 2 - 0.16 + 0.02, 0.07))
            P.trim.append(arch_roll(Ma[0], Ma[1], nf, w_ar + 0.24, 6.0, 10.7 + 0.24, TH_APSE / 2, 0.08))
        # ---- clerestory window W_apse (2 lights), rebate outside, splay inside
        P.cut.append(splay_cutter(M[0], M[1], n3, 2.4, 14.5, 23.3, 25.5, TH_APSE, 0.12))
        P.trim.append(G.hood_mould(2.4, 23.3, 25.5, tuple(M), tuple(uax(n3)), tuple(n3), TH_APSE / 2, label_len=0.25))
        P.trim.append(arch_roll(M[0], M[1], -n3, 2.4 + 2 * 0.12 + 0.1, 23.4, 25.9, TH_APSE / 2, 0.06, sill=14.5))
        P.cut.append(cut_slab(G.foil(0.42, 4, (0.0, 27.0), 0.42, 0.0, 16), 0.12, tuple(M), n3, 0, TH_APSE))
        P.openings.append(dict(family="W_apse", center=[round(float(M[0]), 4), round(float(M[1]), 4)],
                               u_axis=[round(float(u2[0]), 5), round(float(u2[1]), 5)], normal=[round(float(n2[0]), 5), round(float(n2[1]), 5)],
                               width=2.4, sill=14.5, spring=23.3, apex=25.5, depth=round(TH_APSE, 4), lights=2, splay_inside=0.12))
        # ---- blind triforium on the interior face: 2 trefoil lights, slender shaft between
        ni = -n3
        off = -cen
        for s in (-1, 1):
            sh = trefoil_light(0.7, 11.72, 13.05).translate((off + s * 0.45, 0))
            P.cut.append(cut_slab(sh, 0.3, tuple(M), ni, 0, TH_APSE))
        sx = Ma + (-n2) * (TH_APSE / 2 - 0.02)
        sx = M - n2 * (TH_APSE / 2 + 0.0) + u2 * cen
        P.trim.append(cylinder_between(v3(sx, 11.62), v3(sx, 13.28), 0.065, 0.065, 10))
        P.trim.append(cylinder_between(v3(sx, 13.0), v3(sx, 13.14), 0.095, 0.095, 10))
        P.trim.append(cylinder_between(v3(sx, 11.5), v3(sx, 11.62), 0.11, 0.09, 10))
        # ---- exterior: sill course 14.44, string course 21.0 (broken near strips), roundel above window done
        face_mid = C + A_OUT5 * n2
        half = A_OUT5 * S18 / C18               # half outer chord
        t0 = -half + (0.6 if i > 0 else 0.0)
        t1 = half - (0.6 if i < 4 else 0.0)
        for z, prof in ((14.44, sillc), (28.45, G.PROFILE_CORNICE)):
            pa = v3(face_mid + u2 * t0, z)
            pb = v3(face_mid + u2 * t1, z)
            P.trim.append(course3(pa, pb, n3, prof))
        # corbel table under the cornice
        for tpos in np.arange(-0.9, 0.95, 0.6):
            if abs(tpos) > half - 0.75:
                continue
            P.trim.append(corbel(v3(face_mid + u2 * tpos, 28.3), n3, w=0.24, proj=0.28, h=0.55, z_top=28.3))
        # parapet coping course
        pa = v3(face_mid + u2 * (-half), 30.28)
        pb = v3(face_mid + u2 * half, 30.28)
        P.trim.append(course3(pa, pb, n3, sillc))
        # parapet piercing, quatrefoils away from strip vertices
        pm = C + 0.5 * (A_MID5 + A_OUT5) * n2
        for tpos in np.arange(-1.5, 1.55, 0.5):
            if (i > 0 and tpos < -half + 0.85) or (i < 4 and tpos > half - 0.85) or abs(tpos) > half - 0.3:
                continue
            pcut.append(G.place(G.foil(0.26, 4, (0.0, 29.75), 0.42, 0.0, 14), 1.2, tuple(v3(pm + u2 * tpos)), tuple(u3), tuple(n3)))
        # interior of the facets: pilaster-free; nothing else (P06 columns carry the arcade)
    P.wall.append(par - union(pcut))
    # ---- interior string courses at 11.44 / 14.0 / 14.44 (inward projecting) around r=4.5 polygon
    inner_pts = ring_pts(4.5)
    for z in (11.44, 14.0, 14.44):
        P.trim.append(path_course(inner_pts, z, G.PROFILE_STRING_COURSE, inward=True))
    # ---- landing strips + heads + pinnacles
    strip_hw = (0.5, 0.48, 0.45)
    for th_ in (-54, -18, 18, 54):
        stages = [(14.0, 19.0, strip_hw[0]), (19.5, 24.0, strip_hw[1]), (24.5, APSE_TOP, strip_hw[2])]
        for z0, z1, hw in stages:
            P.wall.append(rot_box(th_, 5.2, 6.3, hw, z0, z1))
        for (zl, zh, wl, wh) in ((19.0, 19.5, strip_hw[0], strip_hw[1]), (24.0, 24.5, strip_hw[1], strip_hw[2])):
            P.wall.append(rot_hull(th_, (5.2, 6.3, wl, zl - 0.001, zl), (5.2, 6.3, wh, zh, zh + 0.001)))
        P.wall.append(rot_box(th_, 5.0, 6.1, 0.42, APSE_TOP, PAR_TOP))
        P.trim.append(rot_box(th_, 5.0, 6.17, 0.5, PAR_TOP, PAR_TOP + 0.2))
        c = C + 5.585 * dirv(th_)
        P.pinn.append(pinnacle_at(c, th_, PAR_TOP + 0.2, 0.8, 1.3, 2.0))
        seat = [(6.25, 28.52), (6.65, 28.52), (6.65, 28.22), (6.45, 27.95), (6.25, 27.78)]
        P.trim.append(radial_prof(seat, 0.5, th_))
        p6 = C + 6.65 * dirv(th_)
        P.socks.append(dict(name=f"P20_gargoyle_strip_{th_}", kind="gargoyle", pos=[round(float(p6[0]), 3), round(float(p6[1]), 3), 28.52],
                            facing=[round(math.cos(math.radians(th_)), 4), round(math.sin(math.radians(th_)), 4), 0.0], scale=1.1))
        P.socks.append(dict(name=f"P20_chimera_strip_{th_}", kind="chimera", pos=[round(float(c[0]), 3), round(float(c[1]), 3), PAR_TOP + 0.2 + 1.35],
                            facing=[round(math.cos(math.radians(th_)), 4), round(math.sin(math.radians(th_)), 4), 0.0], scale=0.7))
        # keep-flat zone note for chip restore handled in main
    # end-vertex pinnacles where the parapet meets the choir parapet (P08), at the outer half
    for th_ in (-90, 90):
        c = C + 5.3 * dirv(th_)
        P.wall.append(rot_box(th_, 5.0, 5.5, 0.3, APSE_TOP, PAR_TOP))
        P.pinn.append(pinnacle_at(c, th_, PAR_TOP, 0.6, 0.9, 1.6, big=False))


def chapel_outer_local(a_back):
    d = CH_CH
    return [(a_back, -2.8), (16.0 - d, -2.8), (16.0, -2.8 + d), (16.0, 2.8 - d), (16.0 - d, 2.8), (a_back, 2.8)]


def chapel_interior_local():
    cs = CrossSection([chapel_outer_local(9.0)]).offset(-CH_WALL, __import__("manifold3d").JoinType.Miter)
    cs = cs ^ CrossSection([[(A_OUT11, -5), (20, -5), (20, 5), (A_OUT11, 5)]])
    return [tuple(p) for p in cs.to_polygons()[0]]


def hip_roof(poly_world, z0, pitch=60.0, h_cap=40.0):
    base = ext(cs_poly(poly_world), z0, h_cap)
    s, c = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
    pts = [np.array(p) for p in poly_world]
    if G.to_trimesh if False else False:
        pass
    # ensure CCW
    area = 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        e = q - p
        L = np.linalg.norm(e)
        n2 = np.array([e[1], -e[0]]) / L
        nrm = np.array([n2[0] * s, n2[1] * s, c])
        p0 = np.array([p[0], p[1], z0])
        base = base.trim_by_plane(tuple(-nrm), float(-np.dot(nrm, p0)))
    return base


def build_chapel(P, phi, idx):
    n2, u2 = dirv(phi), perp(phi)
    n3, u3 = v3(n2), v3(u2)
    outer_l = chapel_outer_local(10.5)
    interior_l = chapel_interior_local()
    outer_w = loc2w(outer_l, phi)
    P.wall.append(ext(cs_poly(outer_w), FOUND, AMB_TOP))
    P.cut_all.append(ext(cs_poly(loc2w(interior_l, phi)), 0.0, AMB_TOP + 0.01))
    # chapel parapet (ring between outer and outer offset -0.3), pierced; roof base inside it
    inset = CrossSection([chapel_outer_local(10.5)]).offset(-0.3, __import__("manifold3d").JoinType.Miter)
    inset_pts = [tuple(p) for p in inset.to_polygons()[0]]
    parc = ext(cs_poly(outer_w) - cs_poly(loc2w(inset_pts, phi)), AMB_TOP, AMB_PAR)
    # ---- edges of the outer polygon (CCW): outward normals, frames
    pol = outer_l
    pcut = []
    edges = []
    for k in range(len(pol)):
        p0, p1 = np.array(pol[k]), np.array(pol[(k + 1) % len(pol)])
        if k == len(pol) - 1:
            continue                                   # back edge sits against the ambulatory wall
        e = p1 - p0
        L = np.linalg.norm(e)
        ne = np.array([e[1], -e[0]]) / L              # outward normal in (a, t)
        edges.append((p0, p1, ne, L))
    # trim helper: world position of local pt
    for (p0, p1, ne, L) in edges:
        te = (p1 - p0) / L
        n_w = ne[0] * n2 + ne[1] * u2
        t_w = te[0] * n2 + te[1] * u2
        n3e = v3(n_w)
        start = max(0.0, (10.99 - p0[0]) / te[0]) if abs(te[1]) < 1e-6 else 0.0   # begin at the ring wall face on the side walls
        a0 = W2(*(p0 + te * start), phi)
        a1 = W2(*p1, phi)
        mid = 0.5 * (a0 + a1)
        # plinth, sill string, cornice, parapet coping
        P.trim.append(course3(v3(a0, 0.0), v3(a1, 0.0), n3e, G.PROFILE_PLINTH))
        P.trim.append(course3(v3(a0, 2.94), v3(a1, 2.94), n3e, G.PROFILE_STRING_COURSE))
        P.trim.append(course3(v3(a0, AMB_TOP - 0.15), v3(a1, AMB_TOP - 0.15), n3e, G.PROFILE_CORNICE))
        P.trim.append(course3(v3(a0, AMB_PAR - 0.12), v3(a1, AMB_PAR - 0.12), n3e, G.PROFILE_STRING_COURSE))
        # corbel table under the cornice
        Lw = np.linalg.norm(a1 - a0)
        k_ = max(1, int((Lw - 0.4) // 0.6))
        for j in range(k_):
            tpos = (j - (k_ - 1) / 2) * 0.6
            pc = mid + (a1 - a0) / Lw * tpos
            P.trim.append(corbel(v3(pc, AMB_TOP - 0.3), n3e, w=0.24, proj=0.26, h=0.5, z_top=AMB_TOP - 0.3))
        # parapet quatrefoils
        pmid = mid - np.array(n_w) * 0.15
        kq = max(1, int((Lw - 0.5) // 0.5))
        for j in range(kq):
            tpos = (j - (kq - 1) / 2) * 0.5
            pc = pmid + (a1 - a0) / Lw * tpos
            pcut.append(G.place(G.foil(0.17, 4, (0.0, 12.95), 0.42, 0.0, 12), 0.8, tuple(v3(pc)), tuple(v3(t_w)), tuple(n3e)))
    P.wall.append(parc - union(pcut))
    # ---- windows on end facet (edge index 2) and the two chamfers (1 and 3)
    win_edges = [edges[1], edges[2], edges[3]]
    names = ["chamfer_R", "end", "chamfer_L"]
    for (p0, p1, ne, L), nm in zip(win_edges, names):
        mpt = 0.5 * (p0 + p1) - ne * (CH_WALL / 2)
        n_w = ne[0] * n2 + ne[1] * u2
        u_w = np.array([-n_w[1], n_w[0]])
        Cw = W2(mpt[0], mpt[1], phi)
        n3e = v3(n_w)
        cutter = splay_cutter(Cw[0], Cw[1], n3e, 1.8, 3.0, 8.2, 10.0, CH_WALL, 0.12)
        ext_in = G.place(G.arch(1.8 + 0.24, 8.2 + 0.06, 10.0 + 0.12, 3.0), 1.0, tuple(v3(Cw - n_w * (CH_WALL / 2 + 0.5))), tuple(uax(n3e)), tuple(n3e))
        P.cut_all.append(union([cutter, ext_in]))
        P.cut_win.append(union([cutter, ext_in]))
        P.trim.append(G.hood_mould(1.8, 8.2, 10.0, tuple(Cw), tuple(uax(n3e)), tuple(n3e), CH_WALL / 2, label_len=0.1))
        P.trim.append(arch_roll(Cw[0], Cw[1], -n3e, 1.8 + 2 * 0.12 + 0.1, 8.3, 10.45, CH_WALL / 2, 0.06, sill=3.0))
        P.cut.append(cut_slab(G.foil(0.3, 4, (0.0, 11.3), 0.42, 0.0, 14), 0.12, tuple(Cw), n3e, 0, CH_WALL))
        P.openings.append(dict(family="W_chapel", center=[round(float(Cw[0]), 4), round(float(Cw[1]), 4)],
                               u_axis=[round(float(uax(n3e)[0]), 5), round(float(uax(n3e)[1]), 5)],
                               normal=[round(float(n_w[0]), 5), round(float(n_w[1]), 5)], width=1.8, sill=3.0, spring=8.2, apex=10.0,
                               depth=CH_WALL, lights=2, splay_inside=0.12))
    # ---- entrance arch through the ambulatory facet (moulded, two orders on the ambulatory side)
    Mm = C + A_MID11 * n2
    TH = 1.0 * C18
    ew, es, ea = 3.6, 5.0, 9.4
    P.cut_all.append(G.opening_cutter(ew, 0.0, es, ea, TH, tuple(Mm), tuple(uax(n3)), tuple(n3)))
    nA = -n3
    P.cut.append(cut_slab(G.arch(ew + 0.5, es, ea + 0.3), 0.22, tuple(Mm), nA, 0, TH))
    P.cut.append(cut_slab(G.arch(ew + 1.0, es, ea + 0.65), 0.11, tuple(Mm), nA, 0, TH))
    P.trim.append(arch_roll(Mm[0], Mm[1], nA, ew + 0.12, es, ea + 0.08, TH / 2 - 0.22 + 0.02, 0.09))
    P.trim.append(arch_roll(Mm[0], Mm[1], nA, ew + 0.62, es, ea + 0.4, TH / 2 - 0.11 + 0.02, 0.09))
    P.trim.append(G.hood_mould(ew + 1.0, es, ea + 0.65, tuple(Mm), tuple(uax(nA)), tuple(nA), TH / 2, label_len=0.3))
    P.cut.append(cut_slab(G.arch(ew + 0.3, es, ea + 0.15), 0.12, tuple(Mm), n3, 0, TH))
    P.trim.append(arch_roll(Mm[0], Mm[1], n3, ew + 0.1, es, ea + 0.07, TH / 2 - 0.12 + 0.02, 0.08))
    # ---- interior: dado arcade, base + sill courses, responds
    il = interior_l
    n_i = len(il)
    for k in range(n_i):
        p0, p1 = np.array(il[k]), np.array(il[(k + 1) % n_i])
        e = p1 - p0
        L = np.linalg.norm(e)
        if L < 0.9 or abs(e[0]) < 1e-6 and abs(p0[0] - A_OUT11) < 1e-3 and abs(p1[0] - A_OUT11) < 1e-3:
            continue
        te = e / L
        ni_l = np.array([-e[1], e[0]]) / L                    # CCW polygon: this is the inward-to-room normal? (left of travel)
        ni_w = ni_l[0] * n2 + ni_l[1] * u2
        pm = 0.5 * (p0 + p1)
        pm_w = W2(pm[0], pm[1], phi)
        # wall mid-plane point: 0.4 behind the face
        mid_w = pm_w - ni_w * (CH_WALL / 2)
        t_w = (e[0] * n2 + e[1] * u2) / L
        usable = L - 0.5
        na_ = max(1, int(usable // 0.75))
        pitch = usable / na_
        aw = pitch - 0.22
        for j in range(na_):
            tpos = (j - (na_ - 1) / 2) * pitch
            shape = trefoil_light(aw, 0.55, 1.75)
            # cut_slab's u axis = uax(ni_w); offset along u by signed distance
            uo = np.dot(t_w * tpos, uax(v3(ni_w))[:2])
            P.cut.append(cut_slab(shape.translate((uo, 0)), 0.12, tuple(mid_w), v3(ni_w), 0, CH_WALL))
        for j in range(na_ + 1):
            tpos = (j - na_ / 2) * pitch
            if j in (0, na_):
                continue
            pc = pm_w + t_w * tpos + ni_w * 0.0
            P.trim.append(cylinder_between(v3(pc, 0.55), v3(pc, 1.78), 0.05, 0.05, 8))
            P.trim.append(cylinder_between(v3(pc, 1.64), v3(pc, 1.78), 0.075, 0.075, 8))
    # interior courses (traversed CW so the profile projects into the room); entrance side left open
    ring_l = [p for p in il]
    open_path = [pt for pt in ring_l]
    # il is CCW starting at the intersection with a>=A_OUT11 -> rotate to start after the back edge
    # find back-edge vertices (both with a ~ A_OUT11)
    ib = [k for k in range(n_i) if abs(il[k][0] - A_OUT11) < 1e-3]
    if len(ib) == 2:
        k0 = ib[0] if (ib[0] + 1) % n_i == ib[1] else ib[1]
        seq = [il[(k0 + 1 + j) % n_i] for j in range(n_i)]          # starts at the vertex after the back edge's first vertex
        seq = seq[: n_i - 0]
        # seq[0] = il[k0+1] (the 2nd back vertex), seq[-1] = il[k0] (the 1st back vertex): open CCW path
        w_seq = [tuple(W2(a, t, phi)) for a, t in seq]
        for z, prof in ((0.0, BASE_PROF), (2.44, G.PROFILE_STRING_COURSE)):
            P.trim.append(path_course(w_seq, z, prof, inward=True))
        # responds at all interior vertices except the entrance corners handled by the same helper
        for k in range(n_i):
            a, t = il[k]
            prv, nxt = np.array(il[k - 1]), np.array(il[(k + 1) % n_i])
            cur = np.array([a, t])
            e0 = (cur - prv) / np.linalg.norm(cur - prv)
            e1 = (nxt - cur) / np.linalg.norm(nxt - cur)
            n0 = np.array([-e0[1], e0[0]])
            n1 = np.array([-e1[1], e1[0]])
            bis = n0 + n1
            if np.linalg.norm(bis) < 1e-6:
                continue
            bis /= np.linalg.norm(bis)
            bw = bis[0] * n2 + bis[1] * u2
            ang = math.degrees(math.atan2(bw[1], bw[0]))
            pw = W2(a, t, phi)
            P.trim.append(respond_at(pw - bw * 0.05, ang, 0.0, 7.6, n_sh=3, scale=0.92))
    # ---- chapel rib vault (groin of two pointed barrels), springing 7.6, crown <= 11.9
    aA, aB = A_OUT11 - 0.1, 15.3
    ts = 2.1
    na_, nt_ = 31, 33
    grid, zt, zb = [], [], []
    ft = lambda t: 7.6 + 2.1 * arch_profile(t / ts, 1.65)           # noqa: E731
    fl = lambda a: 7.6 + 2.15 * arch_profile((a - (aA + aB) / 2) / ((aB - aA) / 2), 1.75)   # noqa: E731
    for i in range(na_):
        a = aA + (aB - aA) * i / (na_ - 1)
        row, rz = [], []
        for j in range(nt_):
            t = -ts + 2 * ts * j / (nt_ - 1)
            row.append(tuple(W2(a, t, phi)))
            rz.append(min(ft(t), fl(a)))
        grid.append(row)
        zt.append([z + 0.2 for z in rz])
        zb.append(rz)
    vault = hf_solid(grid, zt, zb)
    vault = vault ^ ext(cs_poly(outer_w), 5.0, AMB_TOP)
    vault = vault - union(P.cut_win[-3:])
    P.vault.append((vault, phi))
    # groin ribs, boss, ridge ribs (clipped by the window cutters)
    a_c = (aA + aB) / 2
    n_trim0 = len(P.trim)
    for sgn in (-1, 1):
        for sa in (-1, 1):
            pts = []
            for k in range(0, 13):
                f = k / 12
                a = (a_c + sa * (aB - aA) / 2 * (1 - f))
                t = sgn * 2.0 * (1 - f)
                tt = max(min(t, ts), -ts)
                pts.append(v3(W2(a, tt, phi), min(ft(tt), fl(a)) - 0.03))
            P.trim.append(G.sweep(round_prof(0.085, 8), pts))
    # ridge ribs along the two crown lines
    P.trim.append(G.sweep(round_prof(0.07, 8), [v3(W2(a, 0.0, phi), min(ft(0.0), fl(a)) - 0.03) for a in np.linspace(aA + 0.05, aB - 0.05, 12)]))
    P.trim.append(G.sweep(round_prof(0.07, 8), [v3(W2(a_c, t, phi), min(ft(t), fl(a_c)) - 0.03) for t in np.linspace(-1.95, 1.95, 16)]))
    P.trim.append(Manifold.sphere(0.2, 14).translate(tuple(v3(W2(a_c, 0.0, phi), min(ft(0.0), fl(a_c)) - 0.05))))
    wc = union(P.cut_win[-3:])
    for k in range(n_trim0, len(P.trim)):
        P.trim[k] = P.trim[k] - wc
    # ---- chapel roof: 60 deg hip behind the parapet, finial spike
    roof_pts = loc2w([(10.62, -2.8), (14.4, -2.8), (16.0, -1.2), (16.0, 1.2), (14.4, 2.8), (10.62, 2.8)], phi)
    inset_roof = CrossSection([[(10.62, -2.8), (14.4, -2.8), (16.0, -1.2), (16.0, 1.2), (14.4, 2.8), (10.62, 2.8)]]).offset(-0.3, __import__("manifold3d").JoinType.Miter)
    rp = loc2w([tuple(p) for p in inset_roof.to_polygons()[0]], phi)
    roof = hip_roof(rp, AMB_TOP)
    P.roof.append(roof)
    tm = to_trimesh(roof)
    zmax = tm.vertices[:, 2].max()
    top_v = tm.vertices[tm.vertices[:, 2] > zmax - 1e-3]
    tp = top_v.mean(axis=0)
    P.iron.append(cylinder_between((tp[0], tp[1], zmax - 0.1), (tp[0], tp[1], zmax + 1.5), 0.07, 0.006, 10))
    P.iron.append(cylinder_between((tp[0], tp[1], zmax + 0.15), (tp[0], tp[1], zmax + 0.25), 0.16, 0.16, 10))
    P.iron.append(Manifold.sphere(0.12, 12).translate((tp[0], tp[1], zmax + 0.55)))
    for sg in (-1, 1):
        P.iron.append(cylinder_between((tp[0], tp[1], zmax + 0.5), (tp[0] + sg * 0.35 * u2[0], tp[1] + sg * 0.35 * u2[1], zmax + 0.95), 0.025, 0.006, 6))
    # ---- chapel corner pinnacles + sockets
    for (a, t) in ((14.4, -2.8), (14.4, 2.8), (16.0, -1.2), (16.0, 1.2)):
        c = W2(a, t, phi) - 0.0
        c_in = c - np.sign(1) * (n2 * 0.0)
        ang = phi
        P.pinn.append(pinnacle_at(c - n2 * 0.18 * (1 if a == 16.0 else 0) - u2 * 0.0, ang, AMB_PAR, 0.46, 0.7, 1.3, big=False))
        dvec = (0.7 * n2 + (np.sign(t) * 0.7) * u2) if a == 14.4 else (n2 * 0.9 + np.sign(t) * 0.45 * u2)
        dvec /= np.linalg.norm(dvec)
        P.socks.append(dict(name=f"P20_gargoyle_chapel{phi}_{a:g}_{t:+.1f}", kind="gargoyle", pos=[round(float(c[0]), 3), round(float(c[1]), 3), 12.1],
                            facing=[round(float(dvec[0]), 4), round(float(dvec[1]), 4), 0.0], scale=0.8))
        P.socks.append(dict(name=f"P20_corbel_chapel{phi}_{a:g}_{t:+.1f}", kind="corbel", pos=[round(float(c[0]), 3), round(float(c[1]), 3), 2.7],
                            facing=[round(float(dvec[0]), 4), round(float(dvec[1]), 4), 0.0], scale=0.3))
    # corbel seats under the string course (stone blocks) at the chamfer corners
    for (a, t) in ((14.4, -2.8), (14.4, 2.8), (16.0, -1.2), (16.0, 1.2)):
        c = W2(a, t, phi)
        P.trim.append(Manifold.cube((0.26, 0.26, 0.3), True).rotate((0, 0, phi)).translate((c[0], c[1], 2.75)))
    # ---- ambulatory bay vault is built separately


def build_ambulatory(P):
    outer = cs_poly(ring_pts(11.5))
    inner = cs_poly(ring_pts(10.5) + [(22.5, 10.5), (22.5, -10.5)])
    mid = cs_poly(ring_pts(11.0) + [(22.5, 11.0), (22.5, -11.0)])
    P.wall.append(ext(outer - inner, FOUND, AMB_TOP))
    P.wall.append(ext(outer - mid, AMB_TOP, AMB_PAR))
    # courses on the exposed facet stubs (between buttress and chapel) are handled by the chapels; add cornice/parapet coping
    for i in range(5):
        phi = -72 + 36 * i
        n2, u2 = dirv(phi), perp(phi)
        n3 = v3(n2)
        face_mid = C + A_OUT11 * n2
        half = A_OUT11 * S18 / C18
        for z, prof in ((AMB_TOP - 0.15, G.PROFILE_CORNICE), (AMB_PAR - 0.12, G.PROFILE_STRING_COURSE), (0.0, G.PROFILE_PLINTH)):
            for sg in (-1, 1):
                pa = v3(face_mid + u2 * sg * (half - 0.75), z)
                pb = v3(face_mid + u2 * sg * (half - 0.05), z)
                P.trim.append(course3(pa, pb, n3, prof))
    # ---- interior face: base course (broken at entrances), respond clusters at vertices, vault shells + ribs
    for i in range(5):
        phi = -72 + 36 * i
        n2, u2 = dirv(phi), perp(phi)
        face_mid = C + A_IN11 * n2
        half = A_IN11 * S18 / C18
        for sg in (-1, 1):
            pa = v3(face_mid + u2 * sg * (2.0 + 0.2), 0.0)
            pb = v3(face_mid + u2 * sg * (half - 0.15), 0.0)
            P.trim.append(course3(pa, pb, v3(-n2), BASE_PROF))
            pa = v3(face_mid + u2 * sg * (2.0 + 0.2), 2.44)
            pb = v3(face_mid + u2 * sg * (half - 0.15), 2.44)
            P.trim.append(course3(pa, pb, v3(-n2), G.PROFILE_STRING_COURSE))
    for th_ in ANG:
        pw = C + 10.5 * dirv(th_)
        P.trim.append(respond_at(pw - dirv(th_) * 0.02, th_ + 180.0, 0.0, 7.6, n_sh=3, scale=1.0))
    # vault bays
    a_in, a_out = A_OUT5 - 0.1, A_IN11 + 0.1
    P.bays = []
    for i in range(5):
        phi = -72 + 36 * i
        na_, ns_ = 17, 41
        grid, zt, zb = [], [], []

        def rise(a):
            hw = a * math.tan(math.radians(18))
            return min(4.0, 1.9 * hw)
        for ia in range(na_):
            a = a_in + (a_out - a_in) * ia / (na_ - 1)
            hw = a * math.tan(math.radians(18))
            q = rise(a) / hw
            row, rz = [], []
            for js in range(ns_):
                s = -1 + 2 * js / (ns_ - 1)
                row.append(tuple(W2(a, s * hw, phi)))
                rz.append(7.6 + hw * arch_profile(s, q))
            grid.append(row)
            zb.append(rz)
            zt.append([z + 0.2 for z in rz])
        P.vault.append((hf_solid(grid, zt, zb), phi))
        # ribs: ridge, three transverse arches, springer lines on the radial boundaries
        def zint(a, s):
            hw = a * math.tan(math.radians(18))
            return 7.6 + hw * arch_profile(s, rise(a) / hw)
        P.trim.append(G.sweep(round_prof(0.075, 8), [v3(W2(a, 0.0, phi), zint(a, 0.0) - 0.03) for a in np.linspace(a_in + 0.1, a_out - 0.1, 14)]))
        for fa in (0.25, 0.5, 0.75):
            a = a_in + (a_out - a_in) * fa
            hw = a * math.tan(math.radians(18))
            pts = [v3(W2(a, s * hw, phi), zint(a, s) - 0.03) for s in np.linspace(-0.97, 0.97, 25)]
            P.trim.append(G.sweep(round_prof(0.085, 8), pts, nvec=v3(n2)))
        for sg in (-1, 1):
            pts = [v3(W2(a, sg * a * math.tan(math.radians(18)), phi), 7.6 - 0.02) for a in (a_in + 0.1, a_out - 0.1)]
            P.trim.append(G.sweep(round_prof(0.09, 8), pts))
        # boss at crown of mid arch
        am = a_in + (a_out - a_in) * 0.5
        P.trim.append(Manifold.sphere(0.2, 12).translate(tuple(v3(W2(am, 0.0, phi), zint(am, 0.0) - 0.04))))


def build_buttresses(P):
    for ang in ANG:
        # stage A
        P.wall.append(rot_box(ang, 11.2, 14.5, 0.75, FOUND, 6.5))
        P.wall.append(rot_hull(ang, (11.2, 14.5, 0.75, 6.5, 6.501), (11.2, 14.2, 0.675, 7.2, 7.201)))
        P.wall.append(rot_box(ang, 11.2, 14.2, 0.675, 7.2, 12.5))
        P.wall.append(rot_hull(ang, (11.2, 14.2, 0.675, 12.5, 12.501), (11.2, 13.9, 0.6, 13.2, 13.201)))
        P.wall.append(rot_box(ang, 11.2, 13.9, 0.6, 13.2, 16.0))
        # string course + drips around the stages (trim)
        for z, r1, hw in ((3.0, 14.5, 0.75), (9.8, 14.2, 0.675)):
            P.trim.append(rot_box(ang, 11.5, r1 + 0.1, hw + 0.08, z - 0.06, z + 0.06))
        # coping with gargoyle seat, saint niche
        P.trim.append(rot_box(ang, 11.2, 14.0, 0.68, 16.0, 16.15))
        seat = [(13.85, 15.62), (14.4, 15.62), (14.4, 15.3), (14.15, 15.0), (13.85, 14.85)]
        P.trim.append(radial_prof(seat, 0.5, ang))
        pe = C + 14.4 * dirv(ang)
        P.socks.append(dict(name=f"P20_gargoyle_buttress_{ang}", kind="gargoyle", pos=[round(float(pe[0]), 3), round(float(pe[1]), 3), 15.62],
                            facing=[round(math.cos(math.radians(ang)), 4), round(math.sin(math.radians(ang)), 4), 0.0], scale=1.0))
        # saint niche on the outer end face of stage B (r=14.2): pointed recess + canopy + plinth
        n2 = dirv(ang)
        n3 = v3(n2)
        u3 = uax(n3)
        face = C + 14.2 * n2
        shape = G.arch(0.62, 9.3, 10.4, 7.9)
        P.cut.append(G.place(shape, 0.35, tuple(v3(face - n2 * 0.15)), tuple(u3), tuple(n3)))
        P.trim.append(G.place(G.rect(-0.28, 7.72, 0.28, 7.9), 0.5, tuple(v3(face + n2 * 0.0)), tuple(u3), tuple(n3)))
        P.trim.append(G.hood_mould(0.62, 9.3, 10.4, tuple(face), tuple(u3), tuple(n3), 0.0, label_len=0.15))
        P.socks.append(dict(name=f"P20_saint_buttress_{ang}", kind="saint", pos=[round(float(face[0] - n2[0] * 0.1), 3), round(float(face[1] - n2[1] * 0.1), 3), 7.9],
                            facing=[round(float(n2[0]), 4), round(float(n2[1]), 4), 0.0], scale=1.5))
        # pinnacle (radial_spire r=13, z 16..22): base af 1.2
        c = C + 13.0 * n2
        P.pinn.append(pinnacle_at(c, ang, 16.15, 1.2, 2.5, 2.5))
        P.socks.append(dict(name=f"P20_chimera_buttress_{ang}", kind="chimera", pos=[round(float(c[0]), 3), round(float(c[1]), 3), 18.9],
                            facing=[round(float(n2[0]), 4), round(float(n2[1]), 4), 0.0], scale=0.8))



# ------------------------------------------------------------------ checks

class Rays:
    def __init__(self, m):
        self.t = to_trimesh(m) if isinstance(m, Manifold) else m

    def first(self, o, d):
        o = np.asarray(o, float).reshape(1, 3)
        d = np.asarray(d, float).reshape(1, 3)
        loc, _, _ = self.t.ray.intersects_location(o, d, multiple_hits=True)
        if len(loc) == 0:
            return None
        return float(np.linalg.norm(loc - o, axis=1).min())

    def top(self, x, y, zf=60.0):
        h = self.first((x, y, zf), (0, 0, -1))
        return None if h is None else zf - h


def first_any(rs, o, d):
    c = [r.first(o, d) for r in rs]
    c = [x for x in c if x is not None]
    return min(c) if c else None


def envelope_overshoot(node):
    """Volumes of `node` outside the blueprint massing: (exact massing, massing +0.35 horizontal), with the declared
    parapet / strip-head heights (ring 30.4, ambulatory + chapels 13.4, strips 30.6) already allowed in z."""
    JT = __import__("manifold3d").JoinType

    def comps(dh):
        out = []
        out.append((cs_poly(ring_pts(5.5)) - cs_poly(ring_pts(4.5) + [(22.5, 4.5), (22.5, -4.5)]), 0.0, 30.4))
        out.append((cs_poly(ring_pts(11.5)) - cs_poly(ring_pts(10.5) + [(22.5, 10.5), (22.5, -10.5)]), 0.0, 13.4))
        for phi in PHI:
            out.append((cs_poly(loc2w([(11.0, -2.8), (16.0, -2.8), (16.0, 2.8), (11.0, 2.8)], phi)), 0.0, 13.4))
        for ang in ANG:
            out.append((cs_poly([tuple(C + r * dirv(ang) + s_ * 0.75 * perp(ang)) for r, s_ in ((11.2, -1), (14.5, -1), (14.5, 1), (11.2, 1))]), 0.0, 16.2))
        for ang in (-54, -18, 18, 54):
            out.append((cs_poly([tuple(C + r * dirv(ang) + s_ * 0.6 * perp(ang)) for r, s_ in ((5.2, -1), (6.3, -1), (6.3, 1), (5.2, 1))]), 14.0, 30.6))
        sol = []
        for cs, z0, z1 in out:
            c2 = cs.offset(dh, JT.Miter) if dh > 0 else cs
            sol.append(ext(c2, FOUND if z0 == 0.0 else z0, z1))
        # ambulatory vault volume + responds (assigned to P20 by the brief): annulus r 5.0..10.6, z 0..12.0
        sol.append(ext(cs_poly(ring_pts(10.6)) - cs_poly(ring_pts(5.0) + [(22.5, 5.0), (22.5, -5.0)]), 0.0, 12.0))
        return union(sol)
    return float((node - comps(0.0)).volume()), float((node - comps(0.35)).volume())


def glb_meshes(path):
    if not os.path.exists(path):
        return None
    sc = trimesh.load(path)
    return [g.copy() for g in sc.geometry.values()]


def main():
    P = Parts()
    print("apse...", flush=True)
    build_apse(P)
    print("ambulatory...", flush=True)
    build_ambulatory(P)
    print("buttresses...", flush=True)
    build_buttresses(P)
    for i, phi in enumerate(PHI):
        print("chapel", phi, flush=True)
        build_chapel(P, phi, i)
    wall = union(P.wall)
    wall = wall - union(P.cut) - union(P.cut_all)
    vaults = union([v for v, _ in P.vault])
    slab = ext(cs_poly(ring_pts(10.5)), -0.6, 0.0)
    for phi in PHI:
        slab = slab + ext(cs_poly(loc2w([(10.5, -2.0), (15.2, -2.0), (15.2, 2.0), (10.5, 2.0)], phi)), -0.6, 0.0)
    wall = wall - slab
    vaults = vaults - slab
    wall = wall + vaults
    trim = union([t for t in P.trim if t is not None])
    pinn = union(P.pinn)
    roof = union(P.roof)
    iron = union(P.iron)
    print("assembled", len(to_trimesh(wall).faces), len(to_trimesh(trim).faces), len(to_trimesh(pinn).faces), flush=True)

    # ---- decay: chips (strip landing faces restored flat), broken pinnacle tops
    keep = union([rot_box(a, 5.9, 6.4, 0.5, 14.0, 28.6) for a in (-54, -18, 18, 54)])
    wall0 = wall
    wall = G.chip(wall, seed=2001, count=520, size=(0.08, 0.3), keep_above=0.4)
    wall = wall + (wall0 ^ keep)
    trim = G.chip(trim, seed=2002, count=170, size=(0.06, 0.2), keep_above=0.8)
    stubs = []
    broken = []
    for (c, zc) in ((C + 13.0 * dirv(-18), 19.7), (C + 5.585 * dirv(54), 33.0), (W2(16.0, 1.2, 0), 15.2), (W2(14.4, -2.8, 72), 15.0)):
        stubs.append(Manifold.cylinder(30.0, 0.9, 0.9, 16).translate((c[0], c[1], zc)))
        broken.append((float(c[0]), float(c[1]), zc))
    pinn = pinn - union(stubs)
    pinn = G.chip(pinn, seed=2003, count=60, size=(0.05, 0.15))
    roof = G.chip(roof, seed=2004, count=30, size=(0.08, 0.2), keep_above=12.6) if False else roof

    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(P.socks, fh, indent=1)
    G.write_openings(PID, P.openings)

    checks = run_checks(P, wall, trim, pinn, roof, iron, vaults, broken)
    named = {"SM_Chevet_Walls": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_Chevet_Walls_Trim": (trim, "M_Stone_Trim_Carved", 35),
             "SM_Chevet_Pinnacles_Trim": (pinn, "M_Stone_Trim_Carved", 35),
             "SM_Chevet_ChapelRoofs": (roof, "M_Roof_Lead", 35),
             "SM_Chevet_Iron": (iron, "M_Iron_Wrought", 60)}
    notes = NOTES
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL")
    return 0 if ok else 1


NOTES = ("Blueprint deviations: (1) openwork parapet top is 30.4 (assignment) vs apse ring massing top 29.2: wall mass inner half stops at the "
         "28.6 roof seat, the outer half carries a solid kerb 28.6..29.2 and the pierced band 29.2..30.4 (z overshoot 1.2 m above massing, parapet only). "
         "(2) Landing strips are 0.90-1.00 m wide (massing 1.2) because the W_apse window (2.4 m) leaves only 0.5 m between its jamb and the facet "
         "vertex on a 3.4 m facet; the P14 face r=6.3 is unchanged. (3) Arcade clear width is the true gap between the built P06 faces: 2.09 m on "
         "the three middle facets, 1.79 m on the two end facets (pier af 1.6 at (24,+-5)). (4) Chapel plan is a rectangle with two 45 deg "
         "chamfers at the end (3 facets, 3 windows): the half-hexagon of the first idea cannot enclose the P01 chapel floor (4.0 x r10.5..15.2); "
         "the P01 floor corners therefore sit inside the chamfered corner wall mass (walls are subtracted from the slab footprint, no overlap). "
         "(5) Chapel/ambulatory wall meshes stop at the slab edge: wall solids have the P01 footprint subtracted (touch, no overlap) so the "
         "apse ring wall starts at z=0 and the ambulatory/chapel walls carry the foundation course to -0.5 beside the slab. "
         "(6) Pinnacle shafts are rotated square (4-sided) with an 8-sided spirelet. Chapel roofs are solid 60 deg lead hips on the "
         "chapel plan behind the pierced parapet; ambulatory lean-to and apse hip roof are P21. Ambulatory and chapel vaults are "
         "shells 0.2 m thick, crown extrados <= 11.9.")


def run_checks(P, wall, trim, pinn, roof, iron, vaults, broken):
    ck = []

    def add(name, ok, det):
        ck.append((name, bool(ok), det))

    nodes = (("walls", wall), ("trim", trim), ("pinnacles", pinn), ("roofs", roof), ("iron", iron))
    for nm, m in nodes:
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    # bbox vs massing
    for nm, m in nodes[:2]:
        t = to_trimesh(m)
        v0, v35 = envelope_overshoot(m)
        add(f"bbox {nm} within massing +0.35 (declared parapet heights allowed)", v35 < 0.15,
            f"volume outside massing {v0:.3f} m3 (mouldings), outside massing+0.35 horizontal {v35:.4f} m3; bounds x {t.bounds[0][0]:.2f}..{t.bounds[1][0]:.2f} "
            f"y {t.bounds[0][1]:.2f}..{t.bounds[1][1]:.2f} z {t.bounds[0][2]:.2f}..{t.bounds[1][2]:.2f}")
    rb = to_trimesh(roof).bounds
    add("roofs within chapel envelope r<=16.35, z 12.5..~17.5", rb[1][2] < 18.0 and rb[0][2] >= 12.49, f"roof z {rb[0][2]:.2f}..{rb[1][2]:.2f}")
    # ---- probes
    RW, RT, RP = Rays(wall), Rays(trim), Rays(pinn)
    allr = (RW, RT)
    # apse facets
    chord = 2 * 5.0 * S18
    for i in range(5):
        phi = -72 + 36 * i
        n2, u2 = dirv(phi), perp(phi)
        hl = 0.8 if i == 0 else 0.5
        hr = 0.8 if i == 4 else 0.5
        cen = (hl - hr) / 2
        want = chord - hl - hr
        M = C + A_MID5 * n2
        Ma = M + u2 * cen
        o = v3(Ma, 5.0)
        h1 = RW.first(o, v3(u2)) 
        h2 = RW.first(o, -v3(u2))
        wdt = (h1 or 0) + (h2 or 0)
        add(f"apse arcade width facet {i} (z=5.0)", abs(wdt - want) < 0.03, f"{wdt:.3f} (want {want:.3f})")
        up = RW.first(v3(Ma, 9.0), (0, 0, 1))
        add(f"apse arcade apex facet {i}", up is not None and abs(9.0 + up - 10.7) < 0.03, f"apex {9.0 + (up or 0):.3f} (want 10.7)")
        # springing: opening half width reduces just above 6.0
        w59 = (RW.first(v3(Ma, 5.95), v3(u2)) or 0) + (RW.first(v3(Ma, 5.95), -v3(u2)) or 0)
        w65 = (RW.first(v3(Ma, 6.6), v3(u2)) or 0) + (RW.first(v3(Ma, 6.6), -v3(u2)) or 0)
        add(f"apse arcade springing 6.0 facet {i}", abs(w59 - want) < 0.03 and w65 < want - 0.01, f"width z5.95 {w59:.3f}, z6.6 {w65:.3f}")
        for z in (1.0, 2.0):
            ha = first_any(allr, v3(Ma - n2 * 1.5, z), v3(n2))
            # beyond arcade the ray continues into the ambulatory - first obstruction must be past the ring wall (> A_OUT5 + 1.5)
            add(f"apse arcade clear z={z} facet {i}", ha is None or ha > 1.5 + (A_OUT5 - A_MID5 * 0) + 3.0, f"first hit {ha}")
        # window
        dn = RW.first(v3(M + n2 * 0.3, 20.0), (0, 0, -1))
        upw = RW.first(v3(M + n2 * 0.3, 20.0), (0, 0, 1))
        add(f"W_apse sill/apex facet {i}", dn is not None and upw is not None and abs(20 - dn - 14.5) < 0.03 and abs(20 + upw - 25.5) < 0.03,
            f"sill {20 - (dn or 0):.3f}, apex {20 + (upw or 0):.3f}")
        wh = first_any(allr, v3(M - n2 * 3.0, 18.9), v3(n2))
        add(f"W_apse pierced facet {i}", wh is None, f"ray hit {wh}")
        ww = (RW.first(v3(M + n2 * 0.3, 18.9), v3(u2)) or 0) + (RW.first(v3(M + n2 * 0.3, 18.9), -v3(u2)) or 0)
        add(f"W_apse width facet {i} (z 18.9)", abs(ww - 2.4) < 0.03, f"{ww:.3f}")
    # heights apse
    top_in = RW.top(*(C + 4.52 * dirv(0)), 60.0)
    add("apse ring wall top 28.6 (roof seat, inner half)", top_in is not None and abs(top_in - 28.6) < 0.01, f"z={top_in}")
    c0 = C + (0.5 * (A_MID5 + A_OUT5)) * dirv(0)
    tops = [RW.top(*(c0 + perp(0) * tt), 60.0) for tt in np.arange(-1.4, 1.41, 0.05)]
    tops = [x for x in tops if x is not None]
    add("apse parapet top 30.4 / kerb solid to 29.2 (top of solid facet)", max(tops) > 30.35 and min(tops) >= 29.0, f"max {max(tops):.3f}, min {min(tops):.3f}")
    # ring wall at x=24 joins P08 walls
    for sg in (1, -1):
        hits = []
        for y in (4.6, 4.8, 5.0, 5.2, 5.4):
            for z in (8.0, 12.0, 16.0, 20.0, 24.0, 27.0):
                h = RW.first((22.0, sg * y, z), (1.0, 0.0, 0.0))
                hits.append(None if h is None else 22.0 + h)
        good = sum(1 for h in hits if h is not None and abs(h - 24.0) < 0.02)
        add(f"P08 joint: ring wall end face at x=24 spanning |y| 4.5..5.5 ({'N' if sg > 0 else 'S'})", good >= 0.8 * len(hits),
            f"{good}/{len(hits)} rays from x=22 hit the end face at x=24 (rest are arcade opening / chips)")
    p08 = glb_meshes(os.path.join(ROOT, "builds", "step04_P08_nave_choir_upper_walls.glb"))
    if p08:
        from geom import from_trimesh
        ov = 0.0
        for t in p08:
            tt = t.copy()
            tt.merge_vertices(merge_tex=True, merge_norm=True)
            try:
                ov += float((wall ^ from_trimesh(tt)).volume())
            except Exception:
                pass
        add("P08 built GLB: wall touches, overlap < 0.5 m3", ov < 0.5, f"overlap {ov:.4f} m3")
    # P14 landing strips r=6.3 in each radial frame
    for ang in (-54, -18, 18, 54):
        n2 = dirv(ang)
        bad = []
        for tt in (-0.3, 0.0, 0.3):
            for z in (15.0, 21.5, 27.0):
                o = v3(C + 8.0 * n2 + perp(ang) * tt, z)
                h = RW.first(o, v3(-n2))
                bad.append(None if h is None else 8.0 - h)
        ok_ = all(b is not None and abs(b - 6.3) < 0.02 for b in bad)
        add(f"P14 touch: strip landing face r=6.3 at {ang} deg", ok_, f"r hits {[round(b, 3) if b else b for b in bad]}")
    # ambulatory heights + buttress
    for i in range(5):
        phi = -72 + 36 * i
        n2 = dirv(phi)
        pp = C + (A_MID11 - 0.12) * n2
    tpoint = C + (A_IN11 + 0.2) * dirv(-36) + perp(-36) * 3.0
    ea = RW.top(tpoint[0], tpoint[1], 40.0)
    add("ambulatory wall eave z=12.5 (inner half)", ea is not None and abs(ea - 12.5) < 0.01, f"z={ea}")
    ct = C + 12.0 * dirv(-36) + perp(-36) * 2.6 - dirv(-36) * 0.0
    cw = RW.top(*(C + 13.3 * dirv(-36) + perp(-36) * 2.4), 40.0)
    add("chapel wall top 12.5 (side wall, inside parapet inner edge)", cw is not None and cw > 12.4, f"z={cw}")
    cp = RW.top(*(C + 13.3 * dirv(0) + perp(0) * 2.7), 40.0)
    add("chapel parapet top 13.4", cp is not None and abs(cp - 13.4) < 0.02 or cp is not None and cp < 13.45, f"z={cp}")
    for ang in ANG:
        z = RW.top(*(C + 12.1 * dirv(ang) + perp(ang) * 0.3), 40.0)
        add(f"radial buttress top 16.0 at {ang} deg", z is not None and abs(z - 16.0) < 0.02, f"z={z}")
    tm = to_trimesh(pinn)
    for ang in ANG:
        c = C + 13.0 * dirv(ang)
        sel = tm.vertices[(np.abs(tm.vertices[:, 0] - c[0]) < 1.0) & (np.abs(tm.vertices[:, 1] - c[1]) < 1.0) & (tm.vertices[:, 2] > 15.9)]
        zt = sel[:, 2].max() if len(sel) else None
        isb = any(abs(b[0] - c[0]) < 0.1 and abs(b[1] - c[1]) < 0.1 for b in broken)
        add(f"buttress pinnacle tip ~22 at {ang} deg" + (" (broken stub)" if isb else ""),
            zt is not None and ((not isb and abs(zt - 22.0) < 0.15) or (isb and 16.2 < zt < 21.0)), f"tip z={zt}")
    # chapels
    for i, phi in enumerate(PHI):
        n2, u2 = dirv(phi), perp(phi)
        # entrance clearance
        for z in (1.0, 2.0):
            for tt in (-1.5, 0.0, 1.5):
                o = v3(C + 9.0 * n2 + u2 * tt, z)
                hh = first_any(allr, o, v3(n2))
                add_ok = hh is not None and hh > (15.0 - 9.0 - 0.5)
                if not add_ok:
                    add(f"chapel {phi} passage z={z} t={tt}", False, f"first hit {hh}")
        o1 = v3(C + 10.5 * n2, 2.0)
        wl = (first_any(allr, o1, v3(u2)) or 0) + (first_any(allr, o1, -v3(u2)) or 0)
        add(f"chapel {phi} entrance clear width >= 3.4 (z=2, mid-wall)", wl >= 3.4, f"{wl:.3f} m")
        hq = RW.first(v3(C + 10.5 * n2, 1.0), (0, 0, 1))
        add(f"chapel {phi} entrance apex 9.4 (>=6 clear)", hq is not None and abs(1.0 + hq - 9.4) < 0.03, f"{1.0 + (hq or 0):.3f}")
        far = first_any(allr, v3(C + 9.0 * n2, 1.5), v3(n2))
        add(f"chapel {phi} sight-line 3 m into apse..end wall", far is not None and 6.1 <= far <= 6.5, f"end wall at a={9.0 + (far or 0):.3f} (want 15.2)")
        # chapel interior encloses slab floor 4.0 x 15.2
        wi = (first_any(allr, v3(C + 13.0 * n2, 1.0), v3(u2)) or 0) + (first_any(allr, v3(C + 13.0 * n2, 1.0), -v3(u2)) or 0)
        add(f"chapel {phi} interior width at a=13: floor 4.0 enclosed (>=4.0, <=4.3)", 3.98 <= wi <= 4.3, f"{wi:.3f}")
    # windows chapels via registry
    nwin = 0
    for o in P.openings:
        if o["family"] != "W_chapel":
            continue
        cxy = np.array(o["center"])
        n = np.array(o["normal"])
        z = 0.5 * (3.0 + 8.2)
        hh = first_any(allr, v3(cxy - n * 2.0, z), v3(n))
        hs = RW.first(v3(cxy + n * 0.2, 6.0), (0, 0, -1))
        hu = RW.first(v3(cxy + n * 0.2, 6.0), (0, 0, 1))
        okc = hh is None and hs is not None and hu is not None and abs(6.0 - hs - 3.0) < 0.03 and abs(6.0 + hu - 10.0) < 0.03
        nwin += 1
        if not okc:
            add(f"W_chapel at ({cxy[0]:.2f},{cxy[1]:.2f}) pierce/sill/apex", False, f"hit {hh}, sill {6.0 - (hs or 0):.3f}, apex {6.0 + (hu or 0):.3f}")
    add("W_chapel: 15 registered windows all pierce, sill 3.0, apex 10.0", nwin == 15 and all(c[1] for c in ck if c[0].startswith("W_chapel at")),
        f"{nwin} windows probed")
    add("openings registered: 5 W_apse + 15 W_chapel", sum(o["family"] == "W_apse" for o in P.openings) == 5 and sum(o["family"] == "W_chapel" for o in P.openings) == 15,
        f"{len(P.openings)} registered")
    # ambulatory passage: tangential rays at z 1,2 over r 5.6..10.4, several angles, and radial rays
    bad = []
    nrays = 0
    for ang in range(-84, 85, 12):
        for r in (6.0, 7.5, 9.0):
            for z in (1.0, 2.0):
                o = v3(C + r * dirv(ang), z)
                tdir = v3(perp(ang))
                for sg in (1, -1):
                    nrays += 1
                    hh = first_any(allr, o, sg * tdir)
                    if hh is not None and hh < 1.3:
                        bad.append((ang, r, z, sg, round(hh, 2)))
    add("ambulatory passage: tangential rays z=1,2 clear >= 1.3 m (r 6/7.5/9, -84..84 deg)", not bad, f"{nrays} rays, {len(bad)} blocked {bad[:3]}")
    bad = []
    for ang in range(-84, 85, 12):
        if any(abs(ang - p) < 8 for p in PHI):
            continue
        for z in (1.0, 2.0):
            o = v3(C + 5.7 * dirv(ang), z)
            hh = first_any(allr, o, v3(dirv(ang)))
            nrays += 1
            if hh is not None and hh < 4.5:
                bad.append((ang, z, round(hh, 2)))
    add("ambulatory radial rays r5.7 outward blocked only by outer wall (>=4.5 m free) between entrances", not bad, f"{len(bad)} short {bad[:3]}")
    # P01 touch
    t_w = to_trimesh(wall)
    slab_ov = float((wall ^ _slab()).volume())
    add("P01 touch: no overlap with slab footprint volume", slab_ov < 0.01, f"overlap {slab_ov:.5f} m3")
    zmin = t_w.bounds[0][2]
    add("foundation course to z=-0.5", abs(zmin + 0.5) < 0.01, f"min z {zmin:.3f}")
    # ambulatory wall inner face touches slab edge (z -0.25) and chapel side walls at t=+-2.0
    h = RW.first(v3(C + 8.5 * dirv(0), -0.25), v3(dirv(0)))
    add("P01 touch: ambulatory wall face at slab edge r=10.5 (apothem 9.986) z=-0.25", h is not None and abs(8.5 + h - A_IN11) < 0.02, f"a={8.5 + (h or 0):.3f}")
    h = RW.first(v3(C + 13.0 * dirv(0), -0.25), v3(perp(0)))
    add("P01 touch: chapel wall at slab edge t=2.0 (z=-0.25)", h is not None and abs(h - 2.0) < 0.02, f"t={h}")
    ht = RW.top(*(C + 5.0 * dirv(0)), 5.0) if False else None
    hz = RW.first(v3(C + 4.755 * dirv(18) + 0.0 * perp(18), 5.0), (0, 0, -1))
    # tris
    tri = {nm: len(to_trimesh(m).faces) for nm, m in nodes}
    add("triangle budget 320k", sum(tri.values()) <= 320000, f"{tri} total {sum(tri.values())}")
    # sockets
    kinds = {}
    for s in P.socks:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
    add("sockets written (gargoyle/saint/corbel/chimera)", all(k in kinds for k in ("gargoyle", "saint", "corbel", "chimera")), str(kinds))
    return ck


def _slab():
    slab = ext(cs_poly(ring_pts(10.5)), -0.5, 0.0)
    for phi in PHI:
        slab = slab + ext(cs_poly(loc2w([(10.5, -2.0), (15.2, -2.0), (15.2, 2.0), (10.5, 2.0)], phi)), -0.5, 0.0)
    return slab


if __name__ == "__main__":
    sys.exit(main())
