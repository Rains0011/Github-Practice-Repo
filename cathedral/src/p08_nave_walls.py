"""Step 4 - P08 nave + choir upper walls (north built, mirrored to south).

Wall on the pier line y 4.5..5.5: pointed arcade arches with moulded archivolts, blind trefoil
triforium (interior), clerestory windows with splayed reveals + hood moulds, string courses, flyer
landing strips with weathered offsets, eaves cornice with corbel table, pierced quatrefoil parapet,
pinnacles and sculpture sockets.

Also exports the shared helpers used by p11_aisle_walls.py (same author).
Run from cathedral/:  python3 src/p08_nave_walls.py
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, to_trimesh, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

Z = np.array([0.0, 0.0, 1.0])
TAU = 2 * math.pi

# ------------------------------------------------------------------ helpers (shared with P11)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def uax(n):
    """u axis so that cross(u, z) = n (hood moulds then have their drip on the outside)."""
    return np.cross(Z, unit(n))


def round_prof(r, k=8):
    return [(r * math.cos(TAU * i / k + math.pi / k), r * math.sin(TAU * i / k + math.pi / k)) for i in range(k)]


def arch_roll(xc, yc, n, w, spring, apex, offset_n, r, sill=None, k=8, npts=14):
    """Roll moulding following a pointed arch on the wall plane through (xc, yc), offset along n."""
    path = G.arch_path(w, spring, apex, (xc, yc), uax(n), offset_n, tuple(unit(n)), n=npts, sill=sill)
    return G.sweep(round_prof(r, k), path, nvec=unit(n))


def course(xa, xb, y, z, n, prof=G.PROFILE_STRING_COURSE):
    """Horizontal moulded course between x=xa..xb on the plane y with outward normal n (b = up)."""
    n = unit(n)
    lo, hi = min(xa, xb), max(xa, xb)
    if hi - lo < 0.05:
        return None
    p0, p1 = ((hi, y, z), (lo, y, z)) if n[1] > 0 else ((lo, y, z), (hi, y, z))
    return G.straight_course(p0, p1, tuple(n), prof)


def segments(lo, hi, cut_centres, half):
    """Split [lo, hi] around exclusion zones centred at cut_centres with half-width `half`."""
    out, cur = [], lo
    for c in sorted(cut_centres):
        if c + half <= lo or c - half >= hi:
            continue
        if c - half > cur:
            out.append((cur, c - half))
        cur = max(cur, c + half)
    if cur < hi:
        out.append((cur, hi))
    return out


def trefoil_light(w, sill, spring):
    """2D trefoil-headed light (u, v): rect body + three lobes + filler triangle."""
    r = w / 4.0
    pocket = CrossSection([[(-w / 4, spring), (w / 4, spring), (0.0, spring + 0.42 * w)]])
    return G.cs_union([G.rect(-w / 2, sill, w / 2, spring), G.circle(r, (-w / 4, spring), 20),
                       G.circle(r, (w / 4, spring), 20), G.circle(r, (0.0, spring + 0.42 * w), 20), pocket])


def cut_slab(cs, depth, mid, n, from_face_offset, thick):
    """Slab of 2D shape `cs` recessed `depth` into the wall from the face with outward normal n.
    mid = (x, y) wall mid-plane point, thick = wall thickness; overcut 0.2 beyond the face."""
    n = unit(n)
    o = np.array([mid[0], mid[1], 0.0]) + n * (thick / 2 - depth)
    return G.place(cs, depth + 0.2, tuple(o), uax(n), tuple(n), centered=False)


def splay_cutter(xc, yc, n, w, sill, spring, apex, thick, splay, rebate=0.35):
    """Window cutter: straight rebate at the outside (normal n), then splay widening toward the inside."""
    n = unit(n)
    u = uax(n)
    mid = np.array([xc, yc, 0.0])
    o_out = mid + n * (thick / 2 - rebate)
    straight = G.place(G.arch(w, spring, apex, sill), rebate + 0.25, tuple(o_out), u, tuple(n), centered=False)
    run = thick - rebate
    s_over = splay * (run + 0.2) / run
    a = G.place(G.arch(w, spring, apex, sill), 0.01, tuple(o_out), u, tuple(n))
    inner_at = mid - n * (thick / 2 + 0.2)
    b = G.place(G.arch(w + 2 * s_over, spring, apex + 1.1 * s_over, sill), 0.01, tuple(inner_at), u, tuple(n))
    return union([straight, Manifold.batch_hull([a, b])])


def quatrefoil_cutter_row(xs, zc, y0, y1, r, seg=12):
    """Quatrefoil piercings through y0..y1 at each x in xs (cutter solids)."""
    cs = G.foil(r, 4, (0.0, 0.0), seg and 0.42, 0.0, seg)
    base = cs.extrude(abs(y1 - y0)).rotate((90, 0, 0))   # extruded along z -> rotate so it runs along -y
    # after rotate(90 about x): (x, y, z) -> (x, -z, y): extrusion height goes to -y
    base = base.translate((0, max(y0, y1), zc))
    return [base.translate((x, 0, 0)) for x in xs]


def pierced_parapet(x0, x1, y_in, y_out, z0, z1, solid_at, solid_half=0.95, pitch=0.62, r=0.2):
    """Solid coping + quatrefoil-pierced band + coping.  solid_at: x centres where the band stays solid."""
    h = z1 - z0
    body = box((x0, y_in, z0), (x1, y_out, z1))
    zc = z0 + h / 2
    n = int((x1 - x0) // pitch)
    x_start = x0 + ((x1 - x0) - (n - 1) * pitch) / 2
    xs = [x_start + i * pitch for i in range(n)]
    xs = [x for x in xs if all(abs(x - s) > solid_half for s in solid_at) and x - x0 > 0.3 and x1 - x > 0.3]
    cut = quatrefoil_cutter_row(xs, zc, y_in - 0.1, y_out + 0.1, r)
    return body - union(cut) if cut else body


def corbel_table(x0, x1, y_face, z_top, n_sign, pitch=0.6, w=0.26, proj=0.2, drop=0.55, skip=()):
    """Row of tapering corbels under a cornice.  y_face = wall face y; n_sign = +1 outward is +y."""
    out = []
    k = int((x1 - x0) // pitch)
    x_start = x0 + ((x1 - x0) - (k - 1) * pitch) / 2
    s = n_sign
    prof = [(y_face - s * 0.05, z_top), (y_face + s * proj, z_top), (y_face + s * proj, z_top - drop * 0.35),
            (y_face + s * proj * 0.55, z_top - drop * 0.8), (y_face + s * 0.03, z_top - drop), (y_face - s * 0.05, z_top - drop)]
    for i in range(k):
        x = x_start + i * pitch
        if any(abs(x - c) < h for c, h in skip):
            continue
        out.append(prof_solid(prof, w, x))
    return out


def poly_cs(pts):
    cs = CrossSection([[tuple(p) for p in pts]])
    if cs.area() < 0 or cs.is_empty():
        cs = CrossSection([[tuple(p) for p in reversed(pts)]])
    return cs


def prof_solid(pts, width, x_centre):
    """Extrude a (y, z) profile `width` along x, centred on x_centre."""
    m = poly_cs(pts).extrude(width).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    return m.translate((x_centre - width / 2, 0, 0))


def tag(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ P08 geometry

PID, STEP, SLUG = "P08", 4, "nave_choir_upper_walls"
Y0, Y1, YM = 4.5, 5.5, 5.0           # north wall faces (inside / outside) and mid-plane
TOP = 28.6
FOUND = -0.5
N_OUT = np.array([0.0, 1.0, 0.0])    # outward (aisle / exterior) normal of the north wall
N_IN = -N_OUT                        # nave-interior normal
SPRING, APEX = 6.0, 10.7
CL_W, CL_SILL, CL_SPRING, CL_APEX = 4.6, 14.5, 21.2, 25.5
STRIPS = [-21.0, -14.0, -7.0, 17.0]
RUNS = [(-28.0, 0.0), (10.0, 24.0)]
# (xa, xb, half-width of pier at xa, at xb)
BAYS = [(-28, -21, 0.8, 0.8), (-21, -14, 0.8, 0.8), (-14, -7, 0.8, 0.8), (-7, 0, 0.8, 1.2),
        (10, 17, 1.2, 0.8), (17, 24, 0.8, 0.8)]


def bay_geom():
    out = []
    for xa, xb, ha, hb in BAYS:
        x0, x1 = xa + ha, xb - hb
        out.append(dict(xa=xa, xb=xb, x0=x0, x1=x1, xc=(x0 + x1) / 2, w=x1 - x0))
    return out


def build_north():
    bays = bay_geom()
    wall, trim, pinn, iron = [], [], [], []
    sockets = []
    cut = []

    # ---- wall bodies (one per run, 0.5 m foundation)
    for xa, xb in RUNS:
        wall.append(box((xa, Y0, FOUND), (xb, Y1, TOP)))

    for b in bays:
        xc, w = b["xc"], b["w"]
        # arcade opening from the floor, apex 10.7 (opening_cutter sill 0)
        cut.append(G.opening_cutter(w, 0.0, SPRING, APEX, 1.0, (xc, YM), uax(N_OUT), tuple(N_OUT)))
        # stepped recess (first order) on both faces
        for nf in (N_OUT, N_IN):
            cut.append(cut_slab(G.arch(w + 0.5, SPRING, APEX + 0.28), 0.18, (xc, YM), nf, 0, 1.0))
            trim.append(arch_roll(xc, YM, nf, w + 0.18, SPRING, APEX + 0.1, 0.5 - 0.18 + 0.02, 0.08))
            trim.append(arch_roll(xc, YM, nf, w + 0.68, SPRING, APEX + 0.38, 0.5 + 0.0, 0.10))
        # ---- clerestory window: rebate outside, deep splay inside, hood mould outside, edge roll inside
        cut.append(splay_cutter(xc, YM, N_OUT, CL_W, CL_SILL, CL_SPRING, CL_APEX, 1.0, 0.28))
        trim.append(G.hood_mould(CL_W, CL_SPRING, CL_APEX, (xc, YM), uax(N_OUT), tuple(N_OUT), 0.5))
        trim.append(arch_roll(xc, YM, N_IN, CL_W + 2 * 0.28 + 0.1, CL_SPRING + 0.1, CL_APEX + 0.45, 0.5 + 0.0, 0.07,
                              sill=CL_SILL))
        # blind quatrefoil roundel above the window, exterior face
        cut.append(cut_slab(G.foil(0.5, 4, (0.0, 26.9), 0.42, 0.0, 16), 0.14, (xc, YM), N_OUT, 0, 1.0))
        # ---- triforium: four blind trefoil lights per bay (interior face), slender shafts between
        pitch = (w - 0.2) / 4.0
        lw = pitch - 0.35
        lights = []
        for i in range(4):
            cx = xc + (i - 1.5) * pitch
            lights.append(cut_slab(trefoil_light(lw, 11.72, 13.05).translate((cx - xc, 0)), 0.4, (xc, YM), N_IN, 0, 1.0))
        cut += lights
        # shafts between lights
        for i in range(5):
            sx = xc + (i - 2.0) * pitch
            if i in (0, 4):
                continue
            ys = Y0 - 0.02
            trim.append(cylinder_between((sx, ys, 11.62), (sx, ys, 13.28), 0.065, 0.065, 10))
            trim.append(cylinder_between((sx, ys, 13.0), (sx, ys, 13.14), 0.095, 0.095, 10))   # capital ring
            trim.append(box((sx - 0.11, ys - 0.1, 11.5), (sx + 0.11, ys + 0.1, 11.7)))          # base block
        # heads between lights: small hood arches over each light (tracery hood on trefoil tops)
        # corbel seats under the 11.5 string course (interior)
        for sgn in (-1, 1):
            cxs = xc + sgn * 1.55
            prof = [(Y0 + 0.02, 11.42), (Y0 - 0.26, 11.42), (Y0 - 0.26, 11.18), (Y0 - 0.1, 10.88), (Y0 + 0.02, 10.88)]
            trim.append(prof_solid(prof, 0.34, cxs))
            sockets.append(dict(name=f"P08_corbel_N_{b['xa']}_{sgn}", kind="corbel", pos=[round(cxs, 3), Y0 - 0.26, 11.2],
                                facing=[0.0, -1.0, 0.0], scale=0.3))

    # ---- interior string courses (nave face) at 11.5, 14.0, 14.5 (top = sill)
    for xa, xb in RUNS:
        for z in (11.44, 14.0, 14.44):
            trim.append(course(xa, xb, Y0, z, N_IN))
        # exterior sill course at 14.5 (above the aisle roof), broken at strips
        for a, b_ in segments(xa, xb, [s for s in STRIPS if xa < s < xb], 0.8):
            trim.append(course(a, b_, Y1, 14.44, N_OUT))

    # ---- eaves cornice + corbel table (exterior), broken at the strips
    for xa, xb in RUNS:
        segs = segments(xa, xb, [s for s in STRIPS if xa < s < xb], 0.62)
        for a, b_ in segs:
            trim.append(course(a, b_, Y1, TOP - 0.15, N_OUT, G.PROFILE_CORNICE))
        trim += corbel_table(xa + 0.3, xb - 0.3, Y1, TOP - 0.3, +1, skip=[(s, 0.85) for s in STRIPS])

    # ---- strips (mass), head blocks, pinnacles, gargoyle seats
    mass_extra = []
    for sx in STRIPS:
        def slab(z0, z1, hw, y0=5.45):
            return box((sx - hw, y0, z0), (sx + hw, 6.3, z1))
        mass_extra += [slab(14.0, 19.0, 0.78), slab(19.5, 24.0, 0.68), slab(24.5, TOP, 0.6)]
        for zl, zh, wl, wh in ((19.0, 19.5, 0.78, 0.68), (24.0, 24.5, 0.68, 0.6)):
            a = box((sx - wl, 5.45, zl - 0.001), (sx + wl, 6.3, zl))
            b2 = box((sx - wh, 5.45, zh), (sx + wh, 6.3, zh + 0.001))
            mass_extra.append(Manifold.batch_hull([a, b2]))
        mass_extra.append(box((sx - 0.45, 5.0, TOP), (sx + 0.45, 6.1, 29.6)))      # head block through the parapet
        trim.append(box((sx - 0.52, 5.0, 29.6), (sx + 0.52, 6.17, 29.8)))          # coping cap
        pinn.append(G.pinnacle((sx, 5.585), 29.8, 0.8, 1.3, 2.0))
        # gargoyle seat: stepped corbel projecting 0.35 beyond the flyer landing face
        prof = [(6.25, 28.52), (6.65, 28.52), (6.65, 28.22), (6.45, 27.95), (6.25, 27.78)]
        trim.append(prof_solid(prof, 0.5, sx))
        sockets.append(dict(name=f"P08_gargoyle_N_{sx:g}", kind="gargoyle", pos=[sx, 6.5, 28.52],
                            facing=[0.0, 1.0, 0.0], scale=1.1))

    # ---- openwork parapet (outer half of the wall top)
    par = []
    for xa, xb in RUNS:
        par.append(pierced_parapet(xa, xb, 5.0, 5.5, TOP, 29.8, [s for s in STRIPS if xa < s < xb]))
        trim.append(course(xa, xb, Y1, 29.62, N_OUT))
    parapet = union(par)

    wall_solid = union(wall + mass_extra + [parapet]) - union(cut)
    trim = [t for t in trim if t is not None]
    return dict(trim_list=trim, pinn_list=pinn, wall=wall_solid, trim=union(trim), pinn=union(pinn), sockets=sockets, bays=bays)


def mirror_y(m):
    return m.mirror((0.0, 1.0, 0.0))


def mirror_sockets(socks):
    out = []
    for s in socks:
        t = dict(s)
        t["name"] = s["name"].replace("_N_", "_S_")
        t["pos"] = [s["pos"][0], -s["pos"][1], s["pos"][2]]
        t["facing"] = [s["facing"][0], -s["facing"][1], 0.0]
        out.append(t)
    return out


# ------------------------------------------------------------------ checks


class Prober:
    def __init__(self, m):
        self.t = to_trimesh(m)

    def hit(self, o, d):
        loc, _, _ = self.t.ray.intersects_location([o], [d])
        if len(loc) == 0:
            return None
        dist = np.linalg.norm(loc - np.asarray(o), axis=1)
        return float(dist.min())

    def first_point(self, o, d):
        loc, _, _ = self.t.ray.intersects_location([o], [d])
        if len(loc) == 0:
            return None
        dist = np.linalg.norm(loc - np.asarray(o), axis=1)
        return loc[int(dist.argmin())]


def glb_solids(path):
    """Geometry of a built GLB in church (Z-up) coordinates as a list of trimesh meshes (None if missing)."""
    import trimesh
    if not os.path.exists(path):
        return None
    sc = trimesh.load(path)
    out = []
    for g in sc.geometry.values():
        t = g.copy()
        t.merge_vertices(merge_tex=True, merge_norm=True)
        out.append(t)
    return out


def glb_overlap(wall, path):
    """Overlap volume (m3) between a Manifold and a built GLB (union of its nodes); None if GLB is missing."""
    from geom import from_trimesh
    ms = glb_solids(path)
    if ms is None:
        return None
    tot = 0.0
    for t in ms:
        try:
            tot += float((wall ^ from_trimesh(t)).volume())
        except Exception:
            pass
    return tot


def prism16(cx, cy, af, z0, z1):
    R = af / 2 / math.cos(math.pi / 16)
    return CrossSection.circle(R, 16).extrude(z1 - z0).translate((cx, cy, z0))


def main():
    N = build_north()
    wall = N["wall"]
    wall = union([wall, mirror_y(wall)])
    trim = union([N["trim"], mirror_y(N["trim"])])
    pinn = union([N["pinn"], mirror_y(N["pinn"])])
    tag(f"built: wall {len(to_trimesh(wall).faces)} trim {len(to_trimesh(trim).faces)} pinn {len(to_trimesh(pinn).faces)}")

    # decay: chips on wall + trim, broken pinnacle tops
    wall = G.chip(wall, seed=801, count=240, size=(0.08, 0.3), keep_above=0.4)
    trim = G.chip(trim, seed=802, count=90, size=(0.06, 0.2), keep_above=0.4)
    # break off 1 pinnacle tip in 8 (the 3rd north one): leave a stub
    pt = to_trimesh(pinn)
    stub = box((-21.6, 5.0, 32.2), (-20.4, 6.2, 36.0))
    pinn = pinn - stub
    pinn = G.chip(pinn, seed=803, count=30, size=(0.05, 0.15))

    sockets = N["sockets"] + mirror_sockets(N["sockets"])
    os.makedirs(os.path.join(ROOT, "builds", "sockets"), exist_ok=True)
    with open(os.path.join(ROOT, "builds", "sockets", f"{PID}.json"), "w") as fh:
        json.dump(sockets, fh, indent=1)

    # ---- openings registry
    openings = []
    for sgn in (1, -1):
        n = np.array([0.0, sgn])
        u = np.cross([0, 0, 1.0], [n[0], n[1], 0.0])[:2]
        for b in N["bays"]:
            openings.append(dict(family="W_clerestory", center=[round(b["xc"], 3), sgn * YM], u_axis=[round(float(u[0]), 3), round(float(u[1]), 3)],
                                 normal=[0.0, float(sgn)], width=CL_W, sill=CL_SILL, spring=CL_SPRING, apex=CL_APEX, depth=1.0,
                                 lights=4, splay_inside=0.28))
    G.write_openings(PID, openings)

    checks = run_checks(wall, trim, pinn, N, openings)
    named = {"SM_NaveChoirWalls": (wall, "M_Stone_Sandstone_Soot", 35),
             "SM_NaveChoirWalls_Trim": (trim, "M_Stone_Trim_Carved", 35),
             "SM_NaveChoirWalls_Pinnacles_Trim": (pinn, "M_Stone_Trim_Carved", 35)}
    notes = ("Blueprint deviations: pinnacles (assignment) rise to z ~33.8, above the parapet massing top 29.8 (bbox check allows this "
             "for the pinnacle node only). Arcade widths follow the real pier faces: 5.4 m in most bays, 5.0 m where the bay ends at a "
             "crossing pier (af 2.4). Clerestory/triforium are centred on the arcade opening of each bay. Gargoyle seats project 0.35 m "
             "beyond the strip landing face y=6.3 at z 27.8..28.5 (above the expected flyer heads).")
    glb, rep, ok = G.export_part(STEP, PID, SLUG, named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " | " + c[2])
    print(glb, rep, "ALL PASS" if ok else "SOME FAIL")
    return 0 if ok else 1


def run_checks(wall, trim, pinn, N, openings):
    ck = []

    def add(name, ok, det):
        ck.append((name, bool(ok), det))

    for nm, m in (("wall", wall), ("trim", trim), ("pinnacles", pinn)):
        add(f"manifold {nm}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    # bbox vs massing
    mn, mx = G.massing_bbox(PID)
    allow = 0.35
    for nm, m, ztop in (("wall", wall, mx[2] + allow), ("trim", trim, mx[2] + allow), ("pinnacles", pinn, 34.5)):
        bb = to_trimesh(m).bounds
        over = max(mn[0] - bb[0][0], bb[1][0] - mx[0], mn[1] - bb[0][1], bb[1][1] - mx[1], 0.0)
        # massing is the north half; mirrored south: y limits symmetric
        over_y = max(bb[1][1] - mx[1], -(bb[0][1]) - mx[1], 0.0)
        over_x = max(mn[0] - bb[0][0], bb[1][0] - mx[0], 0.0)
        over_z = max(bb[1][2] - mx[2], 0.0)
        under_z = max(-0.5 - bb[0][2], 0.0)
        okb = over_x <= allow and over_y <= allow + 1e-6 and (over_z <= allow or nm == "pinnacles") and under_z <= 1e-6 and \
            (bb[1][2] <= ztop)
        add(f"bbox {nm} within massing +0.35", okb,
            f"x {bb[0][0]:.2f}..{bb[1][0]:.2f} y {bb[0][1]:.2f}..{bb[1][1]:.2f} z {bb[0][2]:.2f}..{bb[1][2]:.2f}; max overshoot x{over_x:.3f} y{over_y:.3f} z{over_z:.3f}")
    P = Prober(wall)
    bays = N["bays"]
    # arcade clear + widths + springing/apex
    for b in bays:
        xc, w = b["xc"], b["w"]
        for sg in (1, -1):
            o = lambda z, y0=0.0: (xc, sg * 2.5, z)   # noqa: E731
            d = (0.0, float(sg), 0.0)
            hits = [P.hit(o(z), d) for z in (1.0, 2.0, 6.0, 9.0)]
            add(f"arcade clear x={xc:.2f} {'N' if sg > 0 else 'S'}: rays z1/2/6/9", all(h is None for h in hits), f"hits {hits}")
        # springing: opening half-width at z=6.0 (mid-wall plane)
        hw = P.hit((xc, YM, 6.0), (1.0, 0.0, 0.0))
        add(f"arcade width x={xc:.2f}", hw is not None and abs(2 * hw - w) < 0.02, f"{2 * hw:.3f} m vs {w:.3f} (bay minus piers)")
        up = P.hit((xc, YM, 9.0), (0.0, 0.0, 1.0))
        add(f"arcade apex x={xc:.2f}", up is not None and abs(9.0 + up - APEX) < 0.02, f"apex {9.0 + up:.3f} (want {APEX})")
        # clerestory sill / apex / pierce
        dn = P.hit((xc, 5.3, 20.0), (0.0, 0.0, -1.0))
        upc = P.hit((xc, 5.3, 20.0), (0.0, 0.0, 1.0))
        add(f"clerestory sill/apex x={xc:.2f}", dn is not None and upc is not None and abs(20 - dn - CL_SILL) < 0.02 and abs(20 + upc - CL_APEX) < 0.02,
            f"sill {20 - dn:.3f} apex {20 + upc:.3f}")
        for sg in (1, -1):
            h = P.hit((xc, sg * 2.5, 18.0), (0.0, float(sg), 0.0))
            add(f"clerestory pierced x={xc:.2f} {'N' if sg > 0 else 'S'}", h is None, f"ray hit {h}")
        # triforium: ray at mid light sits in recess (hits at 0.4 deep) ; string courses
        pitch = (w - 0.2) / 4.0
        tr = P.hit((xc + 0.5 * pitch, 2.5, 12.6), (0.0, 1.0, 0.0))
        add(f"triforium recess depth x={xc:.2f}", tr is not None and abs((2.5 + tr) - 4.9) < 0.02, f"recess back at y={2.5 + tr if tr else None} (want 4.9)")
    # key heights
    top = P.hit((-24.5, 4.75, 40.0), (0.0, 0.0, -1.0))
    add("wall top z=28.6 (roof seat, y=4.75)", top is not None and abs(40 - top - TOP) < 0.01, f"z={40 - top:.3f}")
    ptop = P.hit((-24.5, 5.25, 40.0), (0.0, 0.0, -1.0))
    add("parapet top z=29.8", ptop is not None and abs(40 - ptop - 29.8) < 0.01, f"z={40 - ptop:.3f}")
    pin = P.hit((-24.5, 5.25, 40.0), (0.0, 0.0, -1.0))
    pt_hit = to_trimesh(pinn)
    pz = pt_hit.bounds[1][2]
    add("pinnacle top ~3-4 m above parapet", 29.8 + 2.5 <= pz <= 29.8 + 4.5, f"top z={pz:.2f} (stub of broken one lower)")
    inner = Prober(trim).hit((-24.5, 3.0, 14.45), (0.0, 1.0, 0.0))
    add("interior sill course z=14.5 present", inner is not None and abs((3.0 + inner) - (Y0 - 0.16)) < 0.02, f"face at y={3.0 + inner if inner else None}")
    # parapet inner face (roof eave) and strip face
    inner_par = P.hit((-18.5, 4.8, 28.9), (0.0, 1.0, 0.0))
    add("P21 touch: parapet inner face y=5.0", inner_par is not None and abs(4.8 + inner_par - 5.0) < 0.02, f"y={4.8 + inner_par if inner_par else None}")
    for sx in STRIPS:
        h = P.hit((sx, 8.0, 21.0), (0.0, -1.0, 0.0))
        add(f"P14 touch: strip landing face y=6.3 at x={sx:g}", h is not None and abs(8.0 - h - 6.3) < 0.02, f"y={8.0 - h if h else None}")
    # embeds
    for cx in (0.0, 10.0):
        pr = prism16(cx, 5.0, 2.4, 0, 19)
        v = float((to_trimesh(wall).bounds is not None) and (wall ^ pr).volume())
        add(f"P07 embed: wall overlaps crossing pier at x={cx:g}", v > 0, f"overlap {v:.3f} m3")
    for cx in (-21.0, -14.0, -7.0, 17.0, 24.0):
        pr = prism16(cx, 5.0, 1.6, 0, 19)
        v = float((wall ^ pr).volume())
        add(f"P06 embed: wall overlaps pier at x={cx:g}", v > 0, f"overlap {v:.3f} m3")
    for nm, fn in (("P07 crossing piers", "step03_P07_piers_crossing.glb"), ("P06 nave/choir piers", "step03_P06_piers_nave_choir_apse.glb")):
        v = glb_overlap(wall, os.path.join(ROOT, "builds", fn))
        if v is not None:
            add(f"{nm} (built GLB): wall embeds, overlap > 0", v > 0.5, f"overlap {v:.2f} m3")
    add("wall ends at x=-28 (tower butt) and x=24", abs(to_trimesh(wall).bounds[0][0] + 28.0) < 0.02 and abs(to_trimesh(wall).bounds[1][0] - 24.0) < 0.02,
        f"x {to_trimesh(wall).bounds[0][0]:.3f}..{to_trimesh(wall).bounds[1][0]:.3f}")
    add("openings registered: 12 W_clerestory", len(openings) == 12 and all(o["family"] == "W_clerestory" for o in openings), f"{len(openings)} openings")
    tri = {k: len(to_trimesh(v).faces) for k, v in (("wall", wall), ("trim", trim), ("pinnacles", pinn))}
    add("triangle budget 240k", sum(tri.values()) <= 240000, f"{tri} total {sum(tri.values())}")
    return ck


if __name__ == "__main__":
    sys.exit(main())
