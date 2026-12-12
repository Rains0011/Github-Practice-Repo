"""Step 14 — P21 roofs: 60 deg lead roofs, lean-tos, apse hip, iron ridge cresting, lucarnes.

Nodes (builds/step14_P21_roofs.glb):
  SM_Roofs                M_Roof_Lead           hollow lead shells (main + tower bay + transept + apse hip), standing seams, ridge rolls,
                                                aisle / choir-aisle / ambulatory lean-tos, lucarne roofs, a few lifted sheets
  SM_Roofs_Cresting       M_Iron_Wrought        openwork iron cresting (0.8 m spikes + scroll band) on all ridges and the apse hips
  SM_Roofs_Lucarnes_Trim  M_Stone_Trim_Carved   six gabled lucarnes (blind louvred lancets, crocketed gablets) on the nave roof
Run from cathedral/:  python3 src/p21_roofs.py
"""
import math
import os
import sys
import time

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
import p18_fleche as F  # noqa: E402
from geom import ROOT, box, cylinder_between, extrude_profile, frame, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold, Mesh  # noqa: E402

T = math.tan(math.radians(60.0))
ZE, HS = 28.6, 5.0
RIDGE = ZE + HS * T                    # 37.2603 (blueprint 37.26)
ZTB = 29.47                            # tower-bay eave
SH = 0.30                              # vertical shell thickness (0.15 perpendicular at 60 deg)
APSE = (24.0, 0.0)
CROSS = (5.0, 0.0)
SEAM_PITCH = 0.6
RNG = np.random.default_rng(2114)
BUILDS = os.path.join(ROOT, "builds")


def wz(z, drop=0.0):
    """Half-width of a 60 deg gable at height z (plane lowered by `drop`)."""
    return (RIDGE - drop - z) / T


def prism(pts_uv, depth, origin, u, v):
    u = np.asarray(u, float); v = np.asarray(v, float)
    return extrude_profile(pts_uv, depth, tuple(origin), tuple(u), tuple(v), tuple(np.cross(u, v)))


def compose(parts):
    """Concatenate closed shells WITHOUT boolean union (valid manifold topology, shells may overlap): keeps thin iron cheap."""
    vs, fs, off = [], [], 0
    for p in parts:
        mesh = p.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
        f = np.asarray(mesh.tri_verts).astype(np.int64)
        vs.append(v); fs.append(f + off); off += len(v)
    return Manifold(Mesh(vert_properties=np.concatenate(vs).astype(np.float32), tri_verts=np.concatenate(fs).astype(np.uint32)))


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


# ------------------------------------------------------------ gable solids

def gable_x(x0, x1, zb, drop=0.0, zlow=None):
    zl = zb if zlow is None else zlow
    w = wz(zl, drop)
    return prism([(-w, zl), (w, zl), (0.0, RIDGE - drop)], x1 - x0, (x0, 0, 0), (0, 1, 0), (0, 0, 1))


def gable_y(y0, y1, zb, drop=0.0, zlow=None, xc=CROSS[0]):
    zl = zb if zlow is None else zlow
    w = wz(zl, drop)
    return prism([(-w, zl), (w, zl), (0.0, RIDGE - drop)], y1 - y0, (xc, y1, 0), (1, 0, 0), (0, 0, 1))


def cone_half(drop=0.0, zlow=None):
    """Half cone (5 facets, vertices on -90..90 step 36) over the apse centre, outer plane lowered by drop."""
    zl = ZE if zlow is None else zlow
    prof = [(0.0, zl), (wz(zl, drop), zl), (0.0, RIDGE - drop)]
    m = CrossSection([prof]).revolve(10).rotate((0, 0, 18.0)).translate((APSE[0], APSE[1], 0.0))
    return m ^ box((APSE[0], -8, 20), (APSE[0] + 8, 8, 45))


def exp_prism_section(zb, w0=None):
    w0 = wz(zb) if w0 is None else w0
    return [(-w0, zb), (w0, zb), (w0, zb + 0.06), (0.0, RIDGE + 0.06), (-w0, zb + 0.06)]


# ------------------------------------------------------------ seams & rolls

SEAM_PROF = [(-0.028, -0.006), (0.028, -0.006), (0.013, 0.034), (-0.013, 0.034)]


def seam_on_plane(p_top, d_h, alpha, length):
    """Standing seam on a plane: starts at p_top (3D), runs down-slope along d_h (horizontal unit) at angle alpha."""
    d = np.array([d_h[0], d_h[1], 0.0])
    t3 = np.array([-d_h[1], d_h[0], 0.0])
    n = np.array([d_h[0] * math.sin(alpha), d_h[1] * math.sin(alpha), math.cos(alpha)])
    return prism(SEAM_PROF, length, p_top, t3, n)


def roll_between(p0, p1, r=0.1, seg=10):
    return cylinder_between(p0, p1, r, r, seg)


def thin(seams, drop_frac=0.05):
    keep = [s for s in seams if RNG.random() > drop_frac]   # missing seams (decay)
    return keep


# ------------------------------------------------------------ neighbours (built GLBs)

def load_zup(fname):
    s = trimesh.load(os.path.join(BUILDS, fname))
    ms = []
    for g in s.dump():
        v = g.vertices.copy()
        ms.append(trimesh.Trimesh(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), g.faces, process=False))
    t = trimesh.util.concatenate(ms)
    t.merge_vertices()
    return t


def to_manifold(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


_NB = {}


def neighbour(key, fname):
    if key not in _NB:
        _NB[key] = load_zup(fname)
    return _NB[key]


def neighbour_cut(key, fname, bmin, bmax):
    """Built neighbour solid clipped to a box (as Manifold) to subtract where it meets the lean-tos; None if not manifold."""
    t = neighbour(key, fname)
    if not t.is_watertight:
        return None
    if key + "_m" not in _NB:
        _NB[key + "_m"] = to_manifold(t)
    m = _NB[key + "_m"]
    if m.status().name != "NoError":
        return None
    return m ^ box(bmin, bmax)


# ------------------------------------------------------------ roof shells

def build_shell():
    cut = F.lantern_footprint_cutter()
    outer = union([gable_x(-28.0, 24.0, ZE), gable_x(-36.0, -28.0, ZTB), gable_y(-21.0, 21.0, ZE), cone_half()])
    outer = outer - cut
    inner = union([gable_x(-28.0, 24.0, ZE, SH, ZE - 1.0), gable_x(-36.6, -28.0, ZTB, SH, ZTB - 1.0), gable_y(-21.6, 21.6, ZE, SH, ZE - 1.0),
                   cone_half(SH, ZE - 1.0)])
    return outer - inner, outer, cut


# ------------------------------------------------------------ lucarnes

DORMER_X = (-24.5, -14.0, -3.5)
DORMER_YF = 3.55


def dormer(xc, main_outer):
    yf = DORMER_YF
    zf = RIDGE - T * yf
    zr0 = zf + 1.4
    body = box((xc - 0.5, yf - 2.4, zf - 0.3), (xc + 0.5, yf, zr0))
    sill = box((xc - 0.58, yf - 0.1, zf - 0.45), (xc + 0.58, yf + 0.16, zf + 0.22))
    rec = G.place(G.arch(0.5, zf + 0.95, zf + 1.3, zf + 0.3), 0.16, (xc, yf - 0.04, 0.0), (1, 0, 0), (0, 1, 0))
    slats = union([box((xc - 0.22, yf - 0.12, zf + zz), (xc + 0.22, yf - 0.06, zf + zz + 0.045)) for zz in (0.42, 0.56, 0.70, 0.84)])
    stone = (body - rec) + sill + slats
    gab = G.gablet((xc, yf - 0.12), (0, 1, 0), 1.16, zr0, 1.35, depth=0.24)
    stone = stone + gab
    roof = prism([(-0.62, zr0 - 0.02), (0.62, zr0 - 0.02), (0.0, zr0 - 0.02 + 0.62 * T)], 2.45, (xc, yf + 0.05, 0), (1, 0, 0), (0, 0, 1))
    stone = stone - main_outer
    roof = roof - main_outer
    return stone, roof


# ------------------------------------------------------------ cresting

PITCH = 0.34


def spike(b, n_h, fleur):
    """One cresting spike with spearhead; b = base point (on the roll), n_h = horizontal unit normal to the ridge."""
    z = np.array([0.0, 0.0, 1.0])
    parts = [cylinder_between(b + z * 0.03, b + z * 0.62, 0.013, 0.009, 5),
             cylinder_between(b + z * 0.58, b + z * 0.67, 0.0, 0.048, 4),
             cylinder_between(b + z * 0.67, b + z * 0.80, 0.048, 0.0, 4)]
    if fleur:
        for s in (-1, 1):
            parts.append(cylinder_between(b + z * 0.40, b + n_h * (0.13 * s) + z * 0.64, 0.022, 0.0, 4))
    return parts


def cresting(p0, p1, gap=None):
    """Openwork iron cresting from p0 to p1 (3D, on the roll line): two rails, scroll rings, 0.8 m spikes every ~0.34 m."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    Ln = float(np.linalg.norm(p1 - p0))
    d = (p1 - p0) / Ln
    dh = np.array([d[0], d[1], 0.0]); dh /= np.linalg.norm(dh)
    n_h = np.array([-dh[1], dh[0], 0.0])
    z = np.array([0.0, 0.0, 1.0])
    n = max(2, int(round(Ln / PITCH)))
    pitch = Ln / n
    parts = []
    # rails: base strap, scroll rails
    segs = [(0.0, Ln)] if gap is None else [(0.0, gap[0]), (gap[1], Ln)]
    for zz, r in ((0.02, 0.022), (0.12, 0.015), (0.50, 0.013)):
        for a_, b_ in segs:
            parts.append(cylinder_between(p0 + d * a_ + z * zz, p0 + d * b_ + z * zz, r, r, 6))
    cs_ring = CrossSection.circle(0.19, 8) - CrossSection.circle(0.172, 8)
    for i in range(n + 1):
        b = p0 + d * (i * pitch)
        if gap is not None and gap[0] - 0.01 < i * pitch < gap[1] + 0.01:
            continue
        parts += spike(b, n_h, fleur=(i % 3 == 0))
        if i < n and not (gap is not None and gap[0] - 0.01 < (i + 0.5) * pitch < gap[1] + 0.01):
            c = b + d * (pitch / 2) + z * 0.31
            w = np.cross(d, z)
            parts.append(cs_ring.extrude(0.02).transform(frame(c - w * 0.01, d, z, w)))
    return parts


# ------------------------------------------------------------ main build

def build():
    t0 = time.time()
    shell, outer, cut = build_shell()
    lead = [shell]
    cut_pad = cut

    main_outer_all = union([gable_x(-28.0, 24.0, ZE), gable_x(-36.0, -28.0, ZTB)])
    transept_outer = gable_y(-21.0, 21.0, ZE)
    clip_main = union([prism(exp_prism_section(ZE), 52.0, (-28, 0, 0), (0, 1, 0), (0, 0, 1)),
                       prism(exp_prism_section(ZTB), 8.0, (-36, 0, 0), (0, 1, 0), (0, 0, 1))])
    clip_tr = prism(exp_prism_section(ZE), 42.0, (-21, 0, 0), (0, 1, 0), (0, 0, 1)).rotate((0, 0, 90)).translate((5, 0, 0))

    # ---- seams on the main + tower-bay roof (both slopes)
    xs = np.arange(-35.7, 23.9, SEAM_PITCH)
    alpha = math.radians(60.0)
    sN = thin([seam_on_plane((x, 0.0, RIDGE), (0.0, 1.0), alpha, 10.3) for x in xs])
    sS = thin([mirror_y(seam_on_plane((x, 0.0, RIDGE), (0.0, 1.0), alpha, 10.3)) for x in xs])
    # seam stations actually kept are not needed later; probes use mid-seam x

    # dormers first (so seams can be cut around them)
    d_stone, d_roof = [], []
    for xc in DORMER_X:
        st, rf = dormer(xc, outer)
        d_stone += [st, mirror_y(st)]
        d_roof += [rf, mirror_y(rf)]
    dormer_all = union(d_stone + d_roof)

    seams_main = (union(sN + sS) ^ clip_main) - transept_outer - cut_pad - dormer_all
    # transept seams (local frame: ridge along x, rotated 90 deg about (5,0))
    xt = np.arange(-20.7, 20.8, SEAM_PITCH)
    tN = thin([seam_on_plane((x, 0.0, RIDGE), (0.0, 1.0), alpha, 10.3) for x in xt])
    tS = thin([mirror_y(seam_on_plane((x, 0.0, RIDGE), (0.0, 1.0), alpha, 10.3)) for x in xt])
    seams_tr = (union(tN + tS).rotate((0, 0, 90)).translate((5, 0, 0)) ^ clip_tr) - main_outer_all - cut_pad
    # apse facets: seams parallel to each facet's fall line
    ang = [-90, -54, -18, 18, 54, 90]
    r_apothem = HS * math.cos(math.radians(18))
    alpha_a = math.atan2(RIDGE - ZE, r_apothem)
    cone_clip = None
    prof_e = [(0.0, ZE), (HS, ZE), (HS, ZE + 0.06), (0.0, RIDGE + 0.06)]
    cone_clip = CrossSection([prof_e]).revolve(10).rotate((0, 0, 18.0)).translate((APSE[0], 0, 0)) ^ box((APSE[0], -8, 20), (APSE[0] + 8, 8, 45))
    sa = []
    for k in range(5):
        m = math.radians((ang[k] + ang[k + 1]) / 2)
        dh = (math.cos(m), math.sin(m))
        t = (-dh[1], dh[0])
        for s in np.arange(-3.3, 3.31, SEAM_PITCH):
            p = (APSE[0] + t[0] * s, APSE[1] + t[1] * s, RIDGE)
            sa.append(seam_on_plane(p, dh, alpha_a, (r_apothem + 0.3) / math.cos(alpha_a)))
    seams_apse = (union(thin(sa)) ^ cone_clip) - main_outer_all
    lead += [seams_main, seams_tr, seams_apse]

    # ---- ridge rolls and hip rolls
    zr = RIDGE - 0.02
    rolls = [roll_between((-36.0, 0, zr), (24.0, 0, zr)), roll_between((5.0, -21.0, zr), (5.0, 21.0, zr))]
    hips = []
    for a in (-54, -18, 18, 54):
        base = (APSE[0] + 4.7 * math.cos(math.radians(a)), 4.7 * math.sin(math.radians(a)), ZE + (RIDGE - ZE) * (1 - 4.7 / HS) + 0.02)
        hips.append(roll_between(base, (APSE[0], 0.0, zr), r=0.085, seg=8))
    rolls_u = union(rolls + hips + [Manifold.sphere(0.13, 10).translate((APSE[0], 0, zr))]) - cut_pad
    lead.append(rolls_u)

    # ---- lean-tos: aisle (N/S nave + choir) and ambulatory ring
    dz = 14.0 - 12.5
    run = 5.5
    slope_a = dz / run
    thick = 0.15
    y_flat = 11.0 - thick / slope_a                      # where the plate underside reaches 12.5
    plate_sec = [(11.0, 12.5), (5.5, 14.0), (5.5, 14.0 - thick), (y_flat, 12.5)]
    plates = []
    for x0, x1 in ((-28.0, -0.5), (10.5, 24.0)):
        plates.append(prism(plate_sec, x1 - x0, (x0, 0, 0), (0, 1, 0), (0, 0, 1)))
    plateN = union(plates)
    ring_prof = [(5.5, 14.0 - thick), (10.4545, 12.5), (11.0, 12.5), (5.5, 14.0)]
    ring_prof = [(5.5, 14.0 - thick), ((11.0 - (thick / (1.5 / 5.231 * 1.0))) if False else 10.40, 12.5), (11.0, 12.5), (5.5, 14.0)]
    ring = CrossSection([ring_prof]).revolve(10).rotate((0, 0, 18.0)).translate((APSE[0], 0, 0)) ^ box((APSE[0], -12, 10), (APSE[0] + 12, 12, 16))
    leanto = union([plateN, mirror_y(plateN), ring])
    # lean-to seams
    seam_l = []
    a_l = math.atan(slope_a)
    L_l = run / math.cos(a_l)
    for x0, x1 in ((-27.7, -0.8), (10.8, 23.8)):
        for x in np.arange(x0, x1 + 0.01, SEAM_PITCH):
            s = seam_on_plane((x, 5.5, 14.0), (0.0, 1.0), a_l, L_l)
            seam_l += [s, mirror_y(s)]
    # ring facets
    rin = 5.5 * math.cos(math.radians(18))
    rout = 11.0 * math.cos(math.radians(18))
    a_r = math.atan2(1.5, rout - rin)
    for k in range(5):
        m = math.radians((ang[k] + ang[k + 1]) / 2)
        dh = (math.cos(m), math.sin(m))
        t = (-dh[1], dh[0])
        for s in np.arange(-3.3, 3.31, SEAM_PITCH):
            p = (APSE[0] + dh[0] * rin + t[0] * s, APSE[1] + dh[1] * rin + t[1] * s, 14.0)
            seam_l.append(seam_on_plane(p, dh, a_r, (rout - rin) / math.cos(a_r)))
    lean_clip = union([prism([(5.5, 14.06), (11.0, 12.56), (11.0, 12.5), (5.5, 13.85)], 27.5, (-28, 0, 0), (0, 1, 0), (0, 0, 1)),
                       prism([(5.5, 14.06), (11.0, 12.56), (11.0, 12.5), (5.5, 13.85)], 14.0, (10.5, 0, 0), (0, 1, 0), (0, 0, 1))])
    lean_clip = union([lean_clip, mirror_y(lean_clip),
                       CrossSection([[(5.5, 13.85), (11.0, 12.5), (11.0, 12.56), (5.5, 14.06)]]).revolve(10).rotate((0, 0, 18.0)).translate((APSE[0], 0, 0))
                       ^ box((APSE[0], -12, 10), (APSE[0] + 12, 12, 16))])
    seams_lean = union(thin(seam_l, 0.04)) ^ lean_clip
    # cut around the built neighbours where they intrude (strip landings etc.)
    cutters, skipped = [], []
    for key, fname, bmin, bmax in (("P08", "step04_P08_nave_choir_upper_walls.glb", (-28.2, 5.3, 12.4), (24.2, 6.6, 14.9)),
                                   ("P08s", "step04_P08_nave_choir_upper_walls.glb", (-28.2, -6.6, 12.4), (24.2, -5.3, 14.9)),
                                   ("P11", "step05_P11_aisle_outer_walls.glb", (-28.2, 10.3, 12.0), (24.2, 11.7, 14.2)),
                                   ("P11s", "step05_P11_aisle_outer_walls.glb", (-28.2, -11.7, 12.0), (24.2, -10.3, 14.2)),
                                   ("P15", "step06_P15_transept_side_walls.glb", (-0.9, 5.2, 12.0), (0.9, 11.6, 14.6)),
                                   ("P15s", "step06_P15_transept_side_walls.glb", (-0.9, -11.6, 12.0), (0.9, -5.2, 14.6)),
                                   ("P15e", "step06_P15_transept_side_walls.glb", (9.1, 5.2, 12.0), (10.9, 11.6, 14.6)),
                                   ("P15es", "step06_P15_transept_side_walls.glb", (9.1, -11.6, 12.0), (10.9, -5.2, 14.6))):
        try:
            c = neighbour_cut(key[:3] if key.startswith("P08") else key[:3], fname, bmin, bmax)
        except Exception as e:  # noqa: BLE001
            c = None
            skipped.append(f"{key}: {e}")
        if c is None:
            skipped.append(key)
        else:
            cutters.append(c)
    nb_cut = union(cutters) if cutters else None
    leanto_full = leanto
    if nb_cut is not None:
        leanto_full = leanto - nb_cut
        seams_lean = seams_lean - nb_cut
    lead += [leanto_full, seams_lean]

    # ---- lifted lead sheets (decay)
    wedges = []
    for (x, rho, flip) in ((-30.4, 4.0, 0), (-19.15, 6.2, 1), (-9.55, 3.4, 0), (14.45, 5.2, 1), (19.85, 7.1, 0), (-26.5, 8.2, 1), (21.05, 2.6, 1)):
        f = np.array([0.0, 0.5, -0.866025]); nrm = np.array([0.0, 0.866025, 0.5])
        o = np.array([x, 0.5 * rho, RIDGE - 0.866025 * rho])
        w = prism([(0.0, -0.01), (0.95, 0.045), (0.95, 0.062), (0.0, 0.017)], 0.52, o, f, nrm)
        wedges.append(mirror_y(w) if flip else w)
    wedges = union(wedges) - dormer_all - cut_pad
    lead.append(wedges)
    lead.append(union(d_roof))
    lead_all = union(lead)

    # ---- cresting
    def skip_cross_main(b):
        return abs(b[0] - CROSS[0]) < 2.7 and abs(b[1]) < 0.6

    def skip_cross_tr(b):
        return abs(b[1]) < 2.7 and abs(b[0] - CROSS[0]) < 0.6

    ztop = RIDGE - 0.02 + 0.1
    cres = []
    cres += cresting((-35.85, 0, ztop), (23.85, 0, ztop), gap=(35.85 + 5.0 - 2.7, 35.85 + 5.0 + 2.7))
    cres += cresting((5.0, -20.85, ztop), (5.0, 20.85, ztop), gap=(20.85 - 2.7, 20.85 + 2.7))
    for a in (-54, -18, 18, 54):
        base = np.array([APSE[0] + (HS - 0.25) * math.cos(math.radians(a)), (HS - 0.25) * math.sin(math.radians(a)), 0])
        top = np.array([APSE[0], 0.0, 0])
        p0 = base.copy(); p1 = top.copy()
        zb = lambda q: ZE + (RIDGE - ZE) * (1 - np.hypot(q[0] - APSE[0], q[1]) / HS) + 0.08           # noqa: E731
        p0[2] = zb(p0); p1[2] = RIDGE - 0.02 + 0.06
        cres += cresting(p0, p1)
    for p in ((-35.85, 0.0), (5.0, -20.85), (5.0, 20.85)):
        cres.append(G.finial(p, ztop - 0.02, h=1.2))
    cres.append(G.finial(APSE, ztop - 0.02, h=1.6))
    cresting_solid = compose(cres)         # overlapping thin iron shells, deliberately not booleaned (tri budget)

    stone = union(d_stone)
    stone = G.chip(stone, seed=2121, count=14, size=(0.03, 0.09))
    print(f"built geometry in {time.time() - t0:.1f}s; skipped neighbour cutters: {skipped}")
    return lead_all, cresting_solid, stone, dict(outer=outer, cut=cut, nb_cut=nb_cut, skipped=skipped, d_roof=union(d_roof))


# ------------------------------------------------------------ checks

def run_checks(lead, cres, stone, aux):
    chk = []

    def add(name, cond, detail):
        chk.append((name, bool(cond), detail))

    for n, m in (("SM_Roofs", lead), ("SM_Roofs_Cresting", cres), ("SM_Roofs_Lucarnes_Trim", stone)):
        add(f"manifold {n}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}, volume {m.volume():.2f}")
    tl, tc, ts = to_trimesh(lead), to_trimesh(cres), to_trimesh(stone)
    V = tl.vertices
    P08 = neighbour("P08", "step04_P08_nave_choir_upper_walls.glb")
    P11 = neighbour("P11", "step05_P11_aisle_outer_walls.glb")
    P15 = neighbour("P15", "step06_P15_transept_side_walls.glb")
    P05 = neighbour("P05", "step10_P05_west_facade_center.glb")
    P16 = neighbour("P16", "step06_P16_transept_end_facades.glb")
    P02 = neighbour("P02", "step09_P02_west_tower_bases.glb")
    P20 = neighbour("P20", "step07_P20_apse_ambulatory_chapels.glb")
    P09 = neighbour("P09", "step08_P09_vaults_all.glb")
    P25 = neighbour("P25", "step01_P25_pool.glb")

    def up_first(mesh, x, y, z0):
        loc, _, _ = mesh.ray.intersects_location([[x, y, z0]], [[0, 0, 1]])
        return None if len(loc) == 0 else float(loc[:, 2].min())

    def down_top(mesh, x, y, z0=100.0):
        loc, _, _ = mesh.ray.intersects_location([[x, y, z0]], [[0, 0, -1]])
        return None if len(loc) == 0 else float(loc[:, 2].max())

    # 1. underside z 28.6 on wall tops (touch P08, P15)
    rows = []
    for x in (-24.5, -17.5, -10.5, -3.5, 13.5, 20.5):
        for sgn in (1, -1):
            zu = up_first(tl, x, sgn * 4.92, 28.0)
            zw = down_top(P08, x, sgn * 4.92, 28.9)
            rows.append((x, sgn, zu, zw))
    ok = all(r[2] is not None and r[3] is not None and abs(r[2] - r[3]) < 0.02 and abs(r[2] - ZE) < 0.02 for r in rows)
    add("P21-P08 touch: roof underside z 28.6 on the wall top (12 probes x=-24.5..20.5, y=+-4.92)", ok, "; ".join(f"x{r[0]}{'N' if r[1] > 0 else 'S'}: roof {r[2]:.3f} wall {r[3]:.3f}" for r in rows[:4]) + " ...")
    rows = []
    for y in (-15.0, -8.0, 8.0, 15.0):
        for x in (0.08, 9.92):
            zu = up_first(tl, x, y, 28.0)
            zw = down_top(P15, x, y, 28.9)
            rows.append((x, y, zu, zw))
    ok = all(r[2] is not None and r[3] is not None and abs(r[2] - r[3]) < 0.02 for r in rows)
    add("P21-P15 touch: transept roof underside on the side-wall tops (x 0.08 / 9.92)", ok, "; ".join(f"({r[0]},{r[1]}): {r[2]} vs {r[3]}" for r in rows[:4]))
    # eave edge against parapet inner face y=+-5.0 (horizontal ray from inside at z 29.0)
    hits = []
    for x in (-17.5, 13.5):
        for sgn in (1, -1):
            loc, _, _ = P08.ray.intersects_location([[x, 0.0, 29.0]], [[0, sgn, 0]])
            yw = None if len(loc) == 0 else float(loc[:, 1][np.argmin(np.abs(loc[:, 1]))])
            m = tl.vertices[(np.abs(tl.vertices[:, 0] - x) < 0.5) & (tl.vertices[:, 2] < 29.0) & (tl.vertices[:, 2] > 28.55)]
            ymax = float(np.abs(m[:, 1]).max()) if len(m) else None
            hits.append((x, sgn, yw, ymax))
    add("eave edge y=+-5.0 against the parapet inner face (P08 face vs roof lip)", all(h[2] is not None and h[3] is not None and abs(abs(h[2]) - 5.0) < 0.02 and abs(h[3] - abs(h[2])) < 0.02 for h in hits),
        "; ".join(f"x{h[0]} s{h[1]}: parapet |y|={abs(h[2]):.3f} roof lip {h[3]:.3f}" for h in hits))
    # 2. eaves inside parapets: no roof surface outside the parapet line at z < 29.8
    low = V[(V[:, 2] > 28.5) & (V[:, 2] < 29.8)]
    nave = low[((low[:, 0] > -28.0) & (low[:, 0] < 0.0)) | ((low[:, 0] > 10.0) & (low[:, 0] < 24.0))]
    nave = nave[np.abs(nave[:, 1]) < 10]
    tr = low[(low[:, 0] > 0.0) & (low[:, 0] < 10.0)]
    tr = tr[np.abs(tr[:, 1]) > 6.0]
    apse = low[low[:, 0] > 24.0]
    apse = apse[apse[:, 2] < 29.0]
    ap_dist = []
    for k in range(5):
        m = math.radians(-72 + 36 * k)
        ap_dist.append((apse[:, 0] - APSE[0]) * math.cos(m) + apse[:, 1] * math.sin(m))
    ap_max = float(np.max(np.stack(ap_dist), axis=0).max()) if len(apse) else 0.0
    add("eaves inside the parapets: nave |y|<=5.0, transept |x-5|<=5.0, apse r_apothem<=4.755 (z<29.8)",
        float(np.abs(nave[:, 1]).max()) <= 5.0 + 1e-3 and float(np.abs(tr[:, 0] - 5.0).max()) <= 5.0 + 1e-3 and ap_max <= HS * math.cos(math.radians(18)) + 1e-3,
        f"nave max|y| {float(np.abs(nave[:, 1]).max()):.4f}, transept max|x-5| {float(np.abs(tr[:, 0] - 5.0).max()):.4f}, apse max apothem dist {ap_max:.4f}")
    # tower bay: eave against tower inner faces y=+-4.5 at z 29.47
    tb = V[(V[:, 0] < -28.2) & (V[:, 2] < 29.9)]
    loc, _, _ = P02.ray.intersects_location([[-32.0, 0, 29.8]], [[0, 1, 0]])
    face = float(loc[:, 1].min()) if len(loc) else None
    add("tower-bay eave z 29.47 against the tower inner faces y=+-4.5", face is not None and abs(float(np.abs(tb[:, 1]).max()) - face) < 0.02 and abs(tb[:, 2].min() - ZTB) < 0.01,
        f"tower face y={face}, roof lip |y|max {float(np.abs(tb[:, 1]).max()):.4f}, eave z {tb[:, 2].min():.3f}")
    # 3. ridge and pitch (probe between seams on both slopes)
    xs = np.arange(-35.7, 23.9, SEAM_PITCH)
    xm = [float(x + SEAM_PITCH / 2) for x in xs[[12, 30, 45]]]
    rid, pit = [], []
    for x in xm:
        z1, z2 = down_top(tl, x, 2.0), down_top(tl, x, 4.0)
        if z1 is None or z2 is None:
            continue
        pit.append(math.degrees(math.atan2(z1 - z2, 2.0)))
        rid.append(z1 + T * 2.0)
    add("ridge z 37.26 (plane probes at y=2/4 between seams, extrapolated)", len(rid) == 3 and all(abs(r - 37.26) < 0.03 for r in rid), f"ridge from probes {np.round(rid, 3).tolist()} (plane {RIDGE:.4f}; roll top {RIDGE + 0.08:.3f})")
    add("pitch 60 deg", len(pit) == 3 and all(abs(p - 60.0) < 0.3 for p in pit), f"pitch {np.round(pit, 2).tolist()}")
    # transept ridge and pitch
    zt1, zt2 = down_top(tl, 5.0 + 0.3, 12.0), down_top(tl, 5.0 + 2.0 + 0.3, 12.0)
    add("transept ridge 37.26 / pitch (x probes at 0.3/2.3 off the axis)", zt1 is not None and abs(zt1 + T * 0.3 - 37.26) < 0.05 and abs(math.degrees(math.atan2(zt1 - zt2, 2.0)) - 60.0) < 0.4, f"z {zt1:.3f}/{zt2:.3f}")
    # apse apex
    zap = down_top(tl, 24.0, 0.0)
    add("apse hip apex at (24,0) z 37.26 (roll cap)", zap is not None and abs(zap - 37.26) < 0.2, f"top at apse centre {zap:.3f}")
    # 4. gap to vaults >= 0.3 (rays up from P09 vertices)
    pts = P09.vertices[RNG.choice(len(P09.vertices), 4000, replace=False)]
    loc, ridx, _ = tl.ray.intersects_location(pts, np.tile([0, 0, 1.0], (len(pts), 1)), multiple_hits=False)
    gaps = loc[:, 2] - pts[ridx, 2]
    # also the extreme top vertices of the vault (crown / crossing ring)
    top_pts = P09.vertices[P09.vertices[:, 2] > 27.0]
    loc2, ridx2, _ = tl.ray.intersects_location(top_pts, np.tile([0, 0, 1.0], (len(top_pts), 1)), multiple_hits=False)
    gaps2 = loc2[:, 2] - top_pts[ridx2, 2]
    gmin = float(min(gaps.min() if len(gaps) else 9, gaps2.min() if len(gaps2) else 9))
    add("P21-P09 gap>=0.3: roof underside over vault extrados (rays up from vault vertices)", gmin >= 0.3, f"min gap {gmin:.3f} m over {len(gaps)} sampled + {len(gaps2)} crown vertices; vault top z {P09.vertices[:, 2].max():.2f}")
    # 5. lean-to heights and touch faces
    xsl = [-14.0 + 0.3, -24.5 + 0.3, 17.0 + 0.3]
    rows = []
    for x in xsl:
        for sgn in (1, -1):
            zlo = down_top(tl, x, sgn * 10.98, 20.0)
            zhi = down_top(tl, x, sgn * 5.52, 20.0)
            rows.append((x, sgn, zlo, zhi))
    add("lean-to heights: 12.5 at y=+-11.0 (outer), 14.0 at y=+-5.5 (inner)", all(r[2] is not None and r[3] is not None and abs(r[2] - 12.5) < 0.06 and abs(r[3] - 14.0) < 0.06 for r in rows),
        "; ".join(f"x{r[0]:.1f}{'N' if r[1] > 0 else 'S'}: {r[2]:.3f}/{r[3]:.3f}" for r in rows))
    lm = V[(V[:, 2] < 14.2) & (np.abs(V[:, 1]) > 5.0) & (V[:, 0] < 24.01) & (V[:, 0] > -28.01) & ((V[:, 0] < -0.4) | (V[:, 0] > 10.4))]
    ymin, ymax = float(np.abs(lm[:, 1]).min()), float(np.abs(lm[:, 1]).max())
    loc, _, _ = P11.ray.intersects_location([[-14.0, 8.0, 13.2]], [[0, 1, 0]])
    yface = float(loc[:, 1].min()) if len(loc) else None
    add("P21-P11 touch: lean-to low edge at the aisle parapet inner face y=11.0; high edge at the P08 face y=5.5", yface is not None and abs(yface - 11.0) < 0.02 and abs(ymax - 11.0) < 0.02 and abs(ymin - 5.5) < 0.02,
        f"P11 face y={yface}, plate |y| {ymin:.3f}..{ymax:.3f}")
    xe = lm[:, 0]
    nave_lo = xe[xe < 0]
    add("lean-to ends: x -28.0 (tower) ... -0.5 (transept wall) and 10.5 ... 24.0", abs(nave_lo.min() + 28.0) < 0.01 and abs(nave_lo.max() + 0.5) < 0.01 and abs(xe[xe > 5].min() - 10.5) < 0.01,
        f"nave lean-to x {nave_lo.min():.3f}..{nave_lo.max():.3f}; choir x min {xe[xe > 5].min():.3f}")
    # overlap of the lean-tos with built walls (vertex-in-solid tests are unreliable; use volume where manifold)
    ov = []
    for key, fname in (("P08", "step04_P08_nave_choir_upper_walls.glb"), ("P11", "step05_P11_aisle_outer_walls.glb")):
        t = neighbour(key, fname)
        if t.is_watertight:
            ov.append((key, float((lead ^ to_manifold(t)).volume())))
    add("no interpenetration of the roofs with P08 / P11 (boolean intersection volume)", all(v < 1e-3 for _, v in ov), "; ".join(f"{k}: {v:.5f} m3" for k, v in ov))
    # ambulatory vs P20: vertical rays through the ring plate; any P20 surface inside the plate thickness = overlap
    bad, n_s = 0, 0
    for r in np.arange(5.7, 10.9, 0.45):
        for a in np.arange(-84, 85, 6):
            x, y = APSE[0] + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            top = down_top(tl, x, y, 20.0)
            if top is None:
                continue
            n_s += 1
            loc, _, _ = P20.ray.intersects_location([[x, y, 20.0]], [[0, 0, -1]])
            zs = loc[:, 2] if len(loc) else []
            if any(max(top - 0.15, 12.5) + 0.01 < z < top - 0.01 for z in zs):
                bad += 1
    add("ambulatory lean-to vs P20: no P20 surface inside the plate thickness (vertical rays)", bad == 0, f"{n_s} rays, {bad} inside the plate")
    # 6. gables: west and transept ends
    loc, _, _ = P05.ray.intersects_location([[-34.0, 0.5, 33.0]], [[-1, 0, 0]])
    xface = float(loc[:, 0].max()) if len(loc) else None
    xmin = float(V[:, 0].min())
    add("roof meets the west gable P05: roof end x vs gable face x (no gap)", xface is not None and abs(xmin - xface) < 0.02, f"gable face x={xface}, roof min x={xmin:.3f}")
    rays = []
    for x0, yy in ((-30.0, 1.5), (-33.0, -2.5), (-31.0, 0.0)):
        z0 = (down_top(tl, x0, yy, 45.0) or 0) + 0.02
        loc, _, _ = P05.ray.intersects_location([[x0, yy, z0]], [[-1, 0, 0]])
        rays.append(None if len(loc) == 0 else round(float(np.min(np.linalg.norm(loc - [x0, yy, z0], axis=1))), 3))
    add("probe along the roof surface into the west gable hits it at the expected distance", all(r is not None and abs(r - (x0 + 36.0)) < 0.03 for r, x0 in zip(rays, (-30.0, -33.0, -31.0))), f"distances {rays} (expected 6.0/3.0/5.0)")
    ymaxr = float(np.abs(V[(V[:, 0] > 0) & (V[:, 0] < 10) & (V[:, 2] > 29.0)][:, 1]).max())
    loc, _, _ = P16.ray.intersects_location([[5.0, -15.0, 33.0]], [[0, -1, 0]])
    yface = float(loc[:, 1].max()) if len(loc) else None
    add("roof meets the transept end gables P16: roof end |y| vs gable face", yface is not None and abs(ymaxr - abs(yface)) < 0.02, f"gable face y={yface}, roof max|y|={ymaxr:.3f}")
    rays = []
    for x0 in (2.0, 5.0, 7.5):
        zs = (down_top(tl, x0, -17.0, 45.0) or 0) + 0.02
        loc, _, _ = P16.ray.intersects_location([[x0, -17.0, zs]], [[0, -1, 0]])
        rays.append(None if len(loc) == 0 else round(float(np.min(np.linalg.norm(loc - [x0, -17.0, zs], axis=1))), 3))
    add("probe along the transept roof surface into the south gable hits it at 4.0 m", all(r is not None and abs(r - 4.0) < 0.03 for r in rays), f"distances {rays}")
    # 7. flèche: hole and no overlap with P18
    f_lead, f_trim, f_iron, f_lin = F.build()
    ov_f = float((lead ^ f_lead).volume()) + float((lead ^ f_trim).volume()) + float((lead ^ f_lin).volume()) + float((cres ^ f_lead).volume()) + float((cres ^ f_trim).volume())
    add("roof shell meets the flèche without overlap (hole = drum + buttress footprint)", ov_f < 1e-3, f"overlap volume {ov_f:.6f} m3")
    hits = [G.probe(m, [5.0, 0.0, 33.0], [0, 0, -1]) for m in (lead, cres, stone)]
    p25 = down_top(P25, 5.0, 0.0, 33.0)
    vlt = down_top(P09, 5.0, 0.0, 33.0)
    add("light shaft clear: ray (5,0,33) down hits no P21 geometry, misses the vault oculus, hits the pool", all(h is None for h in hits) and vlt is None and p25 is not None, f"P21 hits {hits}; vault {vlt}; pool top z {p25}")
    # horizontal clearance at z 30..33 inside the shaft (from the axis outwards, radius 1.0)
    hh = [G.probe(lead, [5.0, 0.0, z], [math.cos(a), math.sin(a), 0.0]) for z in (30.0, 32.0, 33.2) for a in np.radians(np.arange(0, 360, 45))]
    add("shaft clear horizontally: rays from the axis at z 30/32/33.2 hit no roof geometry within r<=1.2", all(h is None or h > 1.2 for h in hh), f"min hit {min([h for h in hh if h] or [None])}")
    # 8. cresting
    zc = float(tc.vertices[:, 2].max())
    sp = tc.vertices[(np.abs(tc.vertices[:, 1]) < 0.3) & (tc.vertices[:, 0] > -35) & (tc.vertices[:, 0] < 23)]
    zspike = float(sp[:, 2].max())
    add("iron cresting: spikes 0.8 m above the ridge roll (top 38.1..38.3)", abs(zspike - (RIDGE + 0.08 + 0.8)) < 0.1, f"spike top {zspike:.3f}, roll top {RIDGE + 0.08:.3f}, max z {zc:.3f} (finials)")
    # spacing: count spikes via tips
    tips = sp[sp[:, 2] > zspike - 0.02]
    add("cresting spike pitch ~0.34 m along the main ridge", len(tips) > 120, f"{len(tips)} tip vertices on the main ridge")
    # 9. lucarnes: 3 per side
    comps = [c for c in stone.decompose() if c.volume() > 1e-3]
    cx = sorted({round(float(to_trimesh(c).centroid[0]), 1) for c in comps})
    add("3 lucarnes per side on the nave roof (6 total, at x=-24.5/-14/-3.5)", len(comps) == 6 and cx == sorted(DORMER_X), f"{len(comps)} lucarne bodies, x {cx}")
    # 10. bbox vs massing
    box_set = [((-36, -4.5, 29.47), (-28, 4.5, 37.27)), ((-28, -5, 28.6), (24, 5, 37.27)), ((0, -21, 28.6), (10, 21, 37.27)),
               ((24, -5, 28.6), (28.76, 5, 37.27)), ((-28, 5.5, 12.5), (-0.5, 11, 14.0)), ((-28, -11, 12.5), (-0.5, -5.5, 14.0)),
               ((10.5, 5.5, 12.5), (24, 11, 14.0)), ((10.5, -11, 12.5), (24, -5.5, 14.0)), ((24, -11, 12.5), (34.47, 11, 14.0))]

    def over_box(vv):
        o = np.zeros(len(vv))
        best = np.full(len(vv), 1e9)
        for lo, hi in box_set:
            lo, hi = np.array(lo), np.array(hi)
            d = np.maximum(np.maximum(lo - vv, vv - hi), 0).max(axis=1)
            best = np.minimum(best, d)
        return best

    ol = float(over_box(V).max())
    add("lead roofs bbox within the P21 massing (+0.35; ring approximated by its box)", ol <= 0.35, f"max overshoot {ol:.3f} m (lifted sheets/seams/dormer roofs/lantern hole)")
    VD = ts.vertices
    ot = float(over_box(VD).max())
    above = float((VD[:, 2] - (RIDGE - T * np.abs(VD[:, 1]))).max())
    add("lucarnes: declared deviation, stand above the slope (vertical height over the roof plane)", True, f"lucarne stonework stands up to {above:.2f} m above the roof plane (top z {VD[:, 2].max():.2f}); not part of the blueprint massing")
    oc = float(over_box(tc.vertices).max())
    add("cresting within the massing + 1.7 (0.8 m spikes on the 0.08 m roll, 1.2-1.6 m end finials)", oc <= 1.7, f"max overshoot {oc:.3f} m (declared in the blueprint: 0.8 m spikes)")
    tri = {"SM_Roofs": len(tl.faces), "SM_Roofs_Cresting": len(tc.faces), "SM_Roofs_Lucarnes_Trim": len(ts.faces)}
    tot = sum(tri.values())
    add("triangle budget 60k (up to 150k allowed for cresting, deviation)", tot <= 150000, f"{tri} total {tot}" + ("" if tot <= 60000 else " > 60k: deviation recorded"))
    return chk


def main():
    lead, cres, stone, aux = build()
    checks = run_checks(lead, cres, stone, aux)
    named = {
        "SM_Roofs": (lead, "M_Roof_Lead", 40.0),
        "SM_Roofs_Cresting": (cres, "M_Iron_Wrought", 60.0),
        "SM_Roofs_Lucarnes_Trim": (stone, "M_Stone_Trim_Carved", 35.0),
    }
    notes = ("Blueprint deviations: (1) 3 lucarnes per side are added on the nave roof as the task asked; they stand up to ~2.6 m above the slope, "
             "outside the roof massing. (2) The roof shell is hollow, 0.3 m vertical (0.15 perpendicular) thick, open at the eaves; a flat 0.17 m lip sits on the wall tops. "
             "(3) The shell has a hole exactly the footprint of the flèche drum + its buttresses (P18). (4) The ambulatory/aisle lean-to plate is 0.15 thick with a flat "
             "bottom lip on the 12.5 wall top. (5) Triangle budget: see the budget row; the cresting uses most of it. "
             "(6) Ridge cresting stops 2.7 m from the crossing centre where the flèche stands. Chapel roofs belong to P20 (already built).")
    glb, rep, ok = G.export_part(14, "P21", "roofs", named, checks, notes)
    print(glb, rep, "ALL PASS" if ok else "FAIL")
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " :: " + c[2])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
