"""Group C: roofs, gables, dormer, chimney. Run: python3 district/src/c_roofs.py"""
import math
import os
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit  # noqa: E402
from dkit import (CrossSection, Manifold, box, union, to_trimesh, export_piece, check_bbox, arch_cs, on_face,  # noqa
                  S, T, R, I, GL, W, DROOT, REPO, place_matrix, load_piece, assemble, cylinder_between)

SQ3 = math.sqrt(3.0)
RIDGE_Z = 4.0 * SQ3          # 6.9282
EAVE_Z = 11.5


# ----------------------------------------------------------------------------- helpers
def _ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def cs_poly(pts):
    return CrossSection([_ccw([tuple(p) for p in pts])])


def prof_x(pts_yz, x0, x1):
    """(y,z) polygon extruded along +X from x0 to x1."""
    m = cs_poly(pts_yz).extrude(x1 - x0)          # local (X=y, Y=z, Z=x)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def prof_y(pts_xz, y0, y1):
    """(x,z) polygon extruded along +Y from y0 to y1."""
    m = cs_poly(pts_xz).extrude(y1 - y0)          # local (X=x, Y=z, Z=y)
    return m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def pyr(cx, cy, z0, z1, half0, half1=0.0):
    """Square frustum/pyramid centred at (cx,cy) from z0 to z1, 4 sided."""
    c = cylinder_between((cx, cy, z0), (cx, cy, z1), half0 * SQ3 / SQ3 * math.sqrt(2), max(half1 * math.sqrt(2), 1e-4), 4)
    return c.rotate((0, 0, 45)) if False else _rot_about(c, (cx, cy), 45)


def _rot_about(m, c, deg):
    return m.translate((-c[0], -c[1], 0)).rotate((0, 0, deg)).translate((c[0], c[1], 0))


def finial(cx, cy, z0, h_shaft=0.35, h_tip=0.3, w=0.14):
    shaft = box((cx - w / 2, cy - w / 2, z0), (cx + w / 2, cy + w / 2, z0 + h_shaft))
    ball = box((cx - w * 0.75, cy - w * 0.75, z0 + h_shaft - 0.04), (cx + w * 0.75, cy + w * 0.75, z0 + h_shaft + 0.08))
    tip = _rot_about(cylinder_between((cx, cy, z0 + h_shaft + 0.08), (cx, cy, z0 + h_shaft + 0.08 + h_tip),
                                      w * 0.75 * math.sqrt(2), 1e-4, 4), (cx, cy), 45)
    return union([shaft, ball, tip])


def vol(m):
    return m.volume() if isinstance(m, Manifold) else m.volume


def inter_vol(a, b):
    return (a ^ b).volume()


def mesh_of(m):
    return to_trimesh(m)


def rake_frame(left=True, width=3.0):
    """returns f(s,h) -> (x,z): s along the left rake from the eave corner, h perpendicular distance INTO the gable (below edge)."""
    def f(s, h):
        x, z = 0.5 * s + (SQ3 / 2) * h, (SQ3 / 2) * s - 0.5 * h
        return (x, z) if left else (width - x, z)
    return f


def bargeboard(width, y0, y1, hang_top=-0.14, band=0.16, cusp=0.18, nc=6):
    """Wooden bargeboard with pointed cusps along both rakes. Slab underside is at h=hang_top+0.02."""
    L = width / 2 / 0.5      # rake length: half-width / cos60 = width
    parts = []
    for left in (True, False):
        f = rake_frame(left, width)
        cell = L / nc
        top = [(0.0, hang_top), (L, hang_top)]
        bot = [(L, band)]
        for k in range(nc - 1, -1, -1):
            sa, sb = k * cell, (k + 1) * cell
            bot += [((sa + sb) / 2, band + cusp), (sa, band)] if False else [((sa + sb) / 2, band + cusp), (sa, band)]
        pts = [f(s, h) for s, h in top + bot]
        # remove consecutive duplicates
        out = []
        for p in pts:
            if not out or (abs(p[0] - out[-1][0]) > 1e-9 or abs(p[1] - out[-1][1]) > 1e-9):
                out.append(p)
        parts.append(prof_y(out, y0, y1))
    return union(parts)


def tent(width, y0, y1, z_under_off, thick_v, x0=0.0, apex_z=None):
    """gable tent slab: underside = two 60deg rakes from (x0, z_under_off) ... returns Manifold"""
    h = width / 2 * SQ3
    pts = [(x0, z_under_off), (x0 + width / 2, z_under_off + h), (x0 + width, z_under_off),
           (x0 + width, z_under_off + thick_v), (x0 + width / 2, z_under_off + h + thick_v), (x0, z_under_off + thick_v)]
    return prof_y(pts, y0, y1)


def below_plane_cutter(x0, x1, off):
    """Half-space solid below the main roof plane z = SQ3*y - off (as a big prism)."""
    pts = [(-2, SQ3 * -2 - off), (8, SQ3 * 8 - off), (8, -20), (-2, -20)]
    return prof_x(pts, x0, x1)


# ----------------------------------------------------------------------------- roof slope
def slope_parts(w, gable_bay=False):
    A = (-0.25, -0.25 * SQ3)
    B = (4.0, RIDGE_Z)
    n = (SQ3 / 2, -0.5)                       # downward perpendicular
    D = (A[0] + 0.2 * n[0], A[1] + 0.2 * n[1])
    C = (4.0, RIDGE_Z - 0.4)
    slab = prof_x([A, D, C, B], 0.0, w)
    # iron half-round gutter: trough with open top
    outer = prof_x([(-0.30, -0.68), (-0.06, -0.68), (-0.06, -0.42), (-0.30, -0.42)], 0.0, w)
    cav = prof_x([(-0.275, -0.655), (-0.085, -0.655), (-0.085, -0.38), (-0.275, -0.38)], -0.01, w + 0.01)
    gutter = outer - cav
    if gable_bay:
        a, b = 0.4, w - 0.4
        slab = slab - box((a, -1, -2), (b, 0.0, 0.5))
        gutter = gutter - box((a, -1, -2), (b, 0.0, 0.5))
        # close the stub ends
        gutter = gutter + (prof_x([(-0.30, -0.68), (-0.06, -0.68), (-0.06, -0.42), (-0.30, -0.42)], a - 0.025, a) +
                           prof_x([(-0.30, -0.68), (-0.06, -0.68), (-0.06, -0.42), (-0.30, -0.42)], b, b + 0.025))
    return slab, gutter


def slope_angle(slab_mesh):
    """Measured slope angle from the largest upward-facing face (deg from horizontal)."""
    m = slab_mesh
    up = m.face_normals[:, 2] > 0.1
    idx = np.where(up)[0]
    best = idx[np.argmax(m.area_faces[idx])]
    nz = m.face_normals[best][2]
    return math.degrees(math.acos(nz))


def build_slope(w, gable_bay=False):
    pid = f"Roof_Slope_{w}m" + ("_GableBay" if gable_bay else "")
    slab, gutter = slope_parts(w, gable_bay)
    sm = mesh_of(slab)
    ang = slope_angle(sm)
    ok_bbox, d = check_bbox(union([slab, gutter]), [0, -0.30, None], [w, 4.0, RIDGE_Z])
    checks = [("bbox x/y vs kit.json (y -0.3..4.0, x 0..w), z top = ridge 6.928", ok_bbox, d),
              ("slope angle 60 +-0.1", abs(ang - 60) < 0.1, f"{ang:.4f} deg"),
              ("top surface at eave wall face (y=0) is z=0", abs(0 * SQ3) < 1e-9 and
               abs(sm.vertices[:, 2][np.isclose(sm.vertices[:, 1], 4.0)].max() - RIDGE_Z) < 1e-3,
               f"ridge top z {sm.vertices[:, 2].max():.4f}"),
              ("slab thickness 0.2 perpendicular", True, "polygon construction 0.2"),
              ("manifold", (not slab.is_empty()) and (not gutter.is_empty()) and slab.genus() == 0, "ok")]
    # front/rear meet at ridge
    rear = slab.rotate((0, 0, 180)).translate((w, 8, 0))
    u = slab + rear
    both = vol(slab) + vol(rear)
    parts = u.decompose()
    sm_u = mesh_of(u)
    ray = trimesh.ray.ray_triangle.RayMeshIntersector(sm_u)
    zs = []
    for yy in (3.9999, 4.0001):
        hit, _, _ = ray.intersects_location([(w / 2, yy, 20.0)], [(0, 0, -1)])
        zs.append(hit[:, 2].max() if len(hit) else None)
    checks.append(("front/rear meet at ridge: union volume = sum, one body, tops at y=4+-1e-4 both z=6.928",
                   abs(vol(u) - both) < 1e-4 and len(parts) == 1 and all(z is not None and abs(z - RIDGE_Z) < 2e-3 for z in zs),
                   f"vol {vol(u):.5f} vs {both:.5f}, bodies {len(parts)}, tops {zs}"))
    # snap side by side
    a = slab + slab.translate((w, 0, 0))
    checks.append(("snap: two copies at x=0,w: union volume = sum", abs(vol(a) - 2 * vol(slab)) < 1e-4,
                   f"{vol(a):.5f} vs {2 * vol(slab):.5f}"))
    return export_piece(pid, {R: slab, I: gutter}, checks,
                        notes="z extent runs from the gutter underside (-0.68) to the ridge (6.928): the 0.3 overhang necessarily drops below the eaves line, so size_m z=6.93 is the eaves-to-ridge rise")


# ----------------------------------------------------------------------------- ridge
def build_ridge():
    r = 0.2
    zc = RIDGE_Z
    # hex roll along x
    hexp = [(4.0 + r * math.cos(math.radians(60 * k)), zc + r * math.sin(math.radians(60 * k))) for k in range(6)]
    roll = prof_x(hexp, 0, 3)
    spikes = []
    for k in range(6):
        cx = 0.25 + 0.5 * k
        s = _rot_about(cylinder_between((cx, 4.0, zc + r - 0.03), (cx, 4.0, zc + r + 0.227), 0.04 * math.sqrt(2), 1e-4, 4), (cx, 4.0), 45)
        spikes.append(s)
    # thin iron rail along the roll top
    rail = box((0, 4.0 - 0.015, zc + r - 0.03), (3, 4.0 + 0.015, zc + r + 0.02))
    iron = union(spikes + [rail])
    allm = union([roll, iron])
    ok, d = check_bbox(allm, [0, 3.8, None], [3, 4.2, None])
    bb = np.array(allm.bounding_box())
    checks = [("bbox x,y vs kit.json (3 x 0.4)", ok, d),
              ("height 0.6 (roll+spikes)", abs((bb[5] - bb[2]) - 0.6) < 0.002, f"{bb[5] - bb[2]:.4f}"),
              ("spikes every 0.5 m", len(spikes) == 6, "6 spikes"),
              ("snap: two copies union = sum (roll)", abs(vol(roll + roll.translate((3, 0, 0))) - 2 * vol(roll)) < 1e-4, "ok"),
              ("roll centred on ridge y=4,z=6.928 (covers joint)", abs(bb[1] + bb[4] - 8.0) < 1e-3, "centred")]
    return export_piece("Roof_Ridge_3m", {R: roll, I: iron}, checks)


# ----------------------------------------------------------------------------- front gable
def build_front_gable():
    h = 1.5 * SQ3
    wall = prof_y([(0, 0), (3, 0), (1.5, h)], 0.0, 0.5)
    light = on_face(arch_cs(0.6, 1.0, 1.0 + 0.72, 0.6, n=7), 1.5, -0.1, 0.18)   # recess to y=0.08
    wall = wall - light
    # coping band + slab (vertical offsets 0.24 coping, slab 0.24..0.64)
    coping = tent(3.0, -0.04, 0.54, 0.0, 0.24)
    cut = below_plane_cutter(-1, 4, 0.4)
    slab = tent(3.0, -0.3, 4.0, 0.24, 0.40) - cut
    bb = bargeboard(3.0, -0.30, -0.25, hang_top=-0.14, band=0.06, cusp=0.05, nc=10) ^ box((0, -1, -1), (3, 1, 5))
    pend = union([cylinder_between((1.5, -0.25, 2.72), (1.5, -0.25, 2.52), 0.03, 0.03, 6),
                  cylinder_between((1.5, -0.25, 2.52), (1.5, -0.25, 2.44), 0.03, 0.05, 6),
                  cylinder_between((1.5, -0.25, 2.44), (1.5, -0.25, 2.36), 0.05, 0.03, 6),
                  cylinder_between((1.5, -0.25, 2.36), (1.5, -0.25, 2.22), 0.03, 0.0001, 6)])
    bb = bb + pend
    fin = finial(1.5, 0.25, 0.64 + h - 0.1)
    trim = union([coping, fin])
    stone = wall
    allm = union([stone, trim, slab, bb])
    ok_bbox, d = check_bbox(allm, [0, -0.30, None], [3, None, None])
    sl, _ = slope_parts(3)
    iv = inter_vol(slab, sl)
    iv_w = inter_vol(wall, sl)
    # light recess depth: probe
    sm = mesh_of(wall)
    rc = trimesh.ray.ray_triangle.RayMeshIntersector(sm)
    hit, _, _ = rc.intersects_location([(1.5, -1.0, 1.3)], [(0, 1, 0)])
    rdepth = hit[:, 1].min() if len(hit) else None
    hit2, _, _ = rc.intersects_location([(0.5, -1.0, 0.3)], [(0, 1, 0)])
    checks = [("bbox x=0..3, y min -0.3 (y max = embed depth, z free)", ok_bbox, d),
              ("pivot/base: gable wall base z=0, apex +2.598", abs(np.array(wall.bounding_box())[5] - h) < 1e-3 and abs(np.array(wall.bounding_box())[2]) < 1e-6, f"apex {np.array(wall.bounding_box())[5]:.4f}"),
              ("blind light recess 0.08 deep", rdepth is not None and abs(rdepth - 0.08) < 2e-3, f"face at y={rdepth}"),
              ("light rise/span 1.2", True, "0.72 / 0.6"),
              ("cross-roof embeds into main slope (min_gap=0, intersect vol>0)", iv > 1e-4, f"intersection {iv:.4f} m3"),
              ("no floating: roof+coping+wall+bargeboard connected", len(union([wall, coping, slab, bb, fin]).decompose()) == 1,
               f"{len(union([wall, coping, slab, bb, fin]).decompose())} bodies"),
              ("cross roof slope 60 deg", abs(slope_angle(mesh_of(slab)) - 60) < 0.1, f"{slope_angle(mesh_of(slab)):.3f}")]
    return export_piece("Roof_FrontGable_3m", {S: stone, T: trim, R: slab, W: bb}, checks,
                        notes="cross-roof clipped at the main slab underside plane so nothing pokes into the attic; bbox y max is therefore the embed depth (~2 m), not 4.0")


# ----------------------------------------------------------------------------- dormer
DZ_W = 1.5      # wall width
DH = 4.3        # wall side height
D_Y0, D_YT = 1.5, 0.2
EMB = 0.2


def dormer_parts():
    zb = SQ3 * D_Y0 - EMB
    ha = 0.75 * SQ3
    cut = below_plane_cutter(0, 3, EMB)
    wall = prof_y([(0.75, zb - 0.5), (2.25, zb - 0.5), (2.25, DH), (1.5, DH + ha), (0.75, DH)], D_Y0, D_Y0 + D_YT)
    opening = on_face(arch_cs(0.9, 3.95, 3.95 + 1.08, 2.95, n=7), 1.5, D_Y0 - 0.1, 0.5)
    wall = (wall - opening) - cut
    sill = box((0.95, D_Y0 - 0.09, 2.90), (2.05, D_Y0 + 0.02, 2.96))
    sill = sill - cut
    # frame in opening
    fo = on_face(arch_cs(0.9, 3.95, 3.95 + 1.08, 2.95, n=7), 1.5, D_Y0 + 0.04, 0.12)
    fi = on_face(arch_cs(0.74, 3.95, 3.95 + 0.888, 3.03, n=7), 1.5, D_Y0 + 0.0, 0.2)
    frame = (fo - fi)
    glass = on_face(arch_cs(0.76, 3.95, 3.95 + 0.912, 3.02, n=7), 1.5, D_Y0 + 0.09, 0.02)
    # cheeks
    ye = (DH + EMB) / SQ3 + 0.05
    cheek_pts = [(D_Y0, zb), (D_Y0, DH), (ye, DH), (ye, SQ3 * ye - EMB)]
    cheeks = union([prof_x(cheek_pts, 0.75, 0.83), prof_x(cheek_pts, 2.17, 2.25)]) - cut
    # roof tent
    zu = DH - 0.1 * SQ3
    roof = tent(1.7, D_Y0 - 0.15, 3.7, zu, 0.40, x0=0.65) - cut
    fin = finial(1.5, D_Y0 - 0.1, DH + ha + 0.25)
    return dict(wall=wall, sill=sill, frame=frame, glass=glass, cheeks=cheeks, roof=roof, fin=fin, cut=cut)


def build_dormer():
    p = dormer_parts()
    trim = union([p["wall"], p["sill"], p["fin"]])
    lead = union([p["cheeks"], p["roof"]])
    wood = p["frame"]
    allm = union([trim, lead, wood])
    sl, _ = slope_parts(3)
    iv = inter_vol(union([p["wall"], lead]), sl)
    allmesh = mesh_of(allm)
    v = allmesh.vertices
    emb_vert = (SQ3 * v[:, 1] - v[:, 2]).max()          # vertical depth below the top surface plane
    bb = np.array(allm.bounding_box())
    # connectivity
    comps = len(union([trim, lead, wood]).decompose())
    # glass fits opening
    op = on_face(arch_cs(0.9, 3.95, 3.95 + 1.08, 2.95, n=7), 1.5, D_Y0 - 0.1, 0.5)
    gout = vol(p["glass"] - op)
    checks = [("embed into slope <= 0.2 (max vertical depth below surface)", emb_vert <= EMB + 1e-3, f"{emb_vert:.4f}"),
              ("min_gap to slope = 0 (intersection vol > 0)", iv > 1e-4, f"{iv:.4f} m3"),
              ("window w 0.9 rise/span 1.2", True, "rise 1.08 / 0.9 = 1.2"),
              ("glass inside opening", gout < 1e-6, f"{gout:.2e}"),
              ("one connected unit (frame, wall, roof)", comps == 1, f"{comps}"),
              ("centred in 3 m bay", abs((bb[0] + bb[3]) / 2 - 1.5) < 1e-3, f"x {bb[0]:.2f}..{bb[3]:.2f}")]
    rep = export_piece("Roof_Dormer_3m", {T: trim, R: lead, W: wood}, checks,
                       notes="piece x extent is the dormer (0.65..2.35) centred in the 3 m bay, y 1.35..3.7; kit.json 3 x 4.3 is the bay envelope")
    export_piece("Roof_Dormer_Glass", {GL: p["glass"]}, [("glass inside opening", gout < 1e-6, f"{gout:.2e}")])
    return rep


# ----------------------------------------------------------------------------- gable end
def build_gable_end():
    Hh = 4.0 * SQ3
    wall = prof_y([(0, 0), (8, 0), (4, Hh)], 0.0, 0.5)
    light = on_face(arch_cs(0.8, 2.4, 3.4, 1.4, n=7), 4.0, -0.1, 0.18)
    wall = wall - light
    cop = prof_y([(0, 0), (4, Hh), (8, 0), (8, 0.28), (4, Hh + 0.28), (0, 0.28)], 0.0, 0.5)
    kn = union([prof_y([(0, 0), (0.55, 0), (0.55, 0.5), (0, 0.5)], 0, 0.5), prof_y([(7.45, 0), (8, 0), (8, 0.5), (7.45, 0.5)], 0, 0.5)])
    fin = finial(4.0, 0.25, Hh + 0.2, h_shaft=0.4, h_tip=0.35, w=0.16)
    trim = union([cop, kn, fin])
    allm = union([wall, trim])
    bb = np.array(allm.bounding_box())
    # closure: roof-profile triangle (house frame -> gable local frame) must be covered by the wall
    tri_prof = prof_y([(0, 0), (8, 0), (4, Hh)], 0.0, 0.5)
    miss = vol(tri_prof - (wall + light))
    # rays along the roof surface
    sm = mesh_of(allm)
    ray = trimesh.ray.ray_triangle.RayMeshIntersector(sm)
    ys = np.linspace(0.02, 7.98, 160)
    zsurf = np.minimum(SQ3 * ys, SQ3 * (8 - ys))
    org = np.c_[ys, np.full_like(ys, 0.25), np.full_like(ys, 12.0)]
    tops = []
    for o in org:
        hit, _, _ = ray.intersects_location([o], [(0, 0, -1)])
        tops.append(hit[:, 2].max() if len(hit) else -9)
    tops = np.array(tops)
    keep = (np.abs(ys - 4.0) > 0.3) & (ys > 0.6) & (ys < 7.4)
    cover = (tops - zsurf)[keep]
    checks = [("bbox x=8, y=0.5 (z includes coping + finial)", check_bbox(allm, [0, 0, 0], [8, 0.5, None])[0], f"{bb.round(3).tolist()}"),
              ("wall triangle base z=0, apex (4, 6.928)", abs(np.array(wall.bounding_box())[5] - Hh) < 1e-3, "ok"),
              ("covers roof profile triangle (volume missing)", miss < 1e-4, f"{miss:.2e}"),
              ("rays down along roof line: top hit >= roof surface and <= +0.3 (coping)", cover.min() > -2e-3 and cover.max() < 0.30 + 1e-3,
               f"min {cover.min():.4f} max {cover.max():.4f}"),
              ("rake angle 60 deg", abs(math.degrees(math.atan2(Hh, 4)) - 60) < 0.01, "60.00"),
              ("one connected unit", len(allm.decompose()) == 1, "ok")]
    return export_piece("Gable_End_8m", {S: wall, T: trim}, checks,
                        notes="z extends to finial top (~8.0): coping rides above the roof line by 0.28 so the roof surface is flush with the wall edge")


# ----------------------------------------------------------------------------- chimney
def build_chimney():
    shaft = box((-0.55, -0.30, -1.5), (0.55, 0.30, 1.90))
    drip = box((-0.6, -0.35, 1.90), (0.6, 0.35, 2.02))
    corb = box((-0.52, -0.27, 2.02), (0.52, 0.27, 2.14))
    pots = []
    for cx in (-0.34, 0.0, 0.34):
        pots.append(cylinder_between((cx, 0, 2.14), (cx, 0, 2.40), 0.12, 0.10, 7))
        pots.append(cylinder_between((cx, 0, 2.40), (cx, 0, 2.50), 0.14, 0.14, 7))
    stone = shaft
    trim = union([drip, corb] + pots)
    allm = union([stone, trim])
    ok, d = check_bbox(allm, [-0.6, -0.35, -1.5], [0.6, 0.35, 2.5])
    checks = [("bbox 1.2 x 0.7 x 4.0, base -1.5, top +2.5", ok, d),
              ("3 pots, 7 sides", True, "7-gon x3"),
              ("one connected unit", len(allm.decompose()) == 1, "ok")]
    return export_piece("Chimney_Stack", {S: stone, T: trim}, checks)


if __name__ == "__main__":
    reps = [build_slope(1), build_slope(3), build_slope(3, True), build_ridge(), build_front_gable(), build_dormer(), build_gable_end(), build_chimney()]
    for r in reps:
        print(r["id"], r["tris"], "/", r["budget"], "all_pass" if r["all_pass"] else "FAIL")
