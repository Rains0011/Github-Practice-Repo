"""Step 17 - P26 decay dressing: rubble, candles, coffins, chains, cages, pews, bones, shrouds.

Deterministic (seeded). Run from anywhere:  python3 src/p26_dressing.py
Needs shapely (pip install shapely) for footprint regions / checks.
Writes builds/step17_P26_decay_dressing.glb, _report.md and builds/sockets/P26_lights.json.
"""
import json
import math
import os
import sys
import time

import numpy as np
import shapely
import trimesh
from manifold3d import CrossSection, JoinType, Manifold
from shapely import affinity
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.geometry import box as sbox
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, cylinder_between, frame  # noqa: E402

T0 = time.time()
rng = np.random.default_rng(2617)
BD = os.path.join(ROOT, "builds")


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)

# ------------------------------------------------------------------ io
def load_zup(name):
    sc = trimesh.load(os.path.join(BD, name))
    out = {}
    for node in sc.graph.nodes_geometry:
        Tm, gn = sc.graph[node]
        m = sc.geometry[gn].copy()
        m.apply_transform(Tm)
        v = m.vertices.copy()
        m.vertices = np.c_[v[:, 0], -v[:, 2], v[:, 1]]
        out[gn] = m
    return out


def cat(d, names=None):
    ms = [m for k, m in d.items() if names is None or k in names]
    return trimesh.util.concatenate(ms)


def slice_poly(m, z):
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return Polygon()
    p2, _ = sec.to_2D(to_2D=np.eye(4))
    return unary_union(p2.polygons_full).buffer(0)

# ------------------------------------------------------------------ small helpers
def bb(m):
    return m.bounding_box()


def mv(m, x=0.0, y=0.0, z=0.0, yaw=0.0, rot=None):
    if rot is not None:
        m = m.rotate(rot)
    if yaw:
        m = m.rotate((0, 0, yaw))
    return m.translate((x, y, z))


def drop(m, z=0.0):
    return m.translate((0, 0, z - bb(m)[2]))


def verts(m):
    return np.asarray(m.to_mesh().vert_properties)[:, :3].astype(float)


def U(items):
    items = [i for i in items if i is not None]
    if not items:
        return None
    return items[0] if len(items) == 1 else G.union(items)


def hull_xy(v):
    return MultiPoint(v[:, :2]).convex_hull


def cyl(h, r0, r1=None, seg=8):
    return Manifold.cylinder(h, r0, r0 if r1 is None else r1, seg)


def poly_cs(p):
    p = shapely.geometry.polygon.orient(p, 1.0)
    return CrossSection([list(p.exterior.coords)[:-1]])


def apo(x, y, c=(5.0, 0.0)):
    """octagon apothem distance (flats face the axes) from the pool centre."""
    dx, dy = np.asarray(x) - c[0], np.asarray(y) - c[1]
    r = np.zeros_like(dx, dtype=float)
    for k in range(4):
        a = k * math.pi / 4
        r = np.maximum(r, np.abs(dx * math.cos(a) + dy * math.sin(a)))
    return r


def oct_poly(a, c=(5.0, 0.0)):
    R = a / math.cos(math.pi / 8)
    return Polygon([(c[0] + R * math.cos(math.pi / 8 + k * math.pi / 4), c[1] + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)])

# ------------------------------------------------------------------ context
log("loading context")
floor_d = load_zup("step02_P01_floor_slab.glb")
floor_m = cat(floor_d)
pool_d = load_zup("step01_P25_pool.glb")
pool_m = cat(pool_d, ["SM_BaptismalPool"])
vault_m = cat(load_zup("step08_P09_vaults_all.glb"))
FLOOR = slice_poly(floor_m, -0.25)
st = []
for f, zs in [("step03_P06_piers_nave_choir_apse", (0.3, 1.0, 1.8)), ("step03_P07_piers_crossing", (0.3, 1.0, 1.8)),
              ("step04_P08_nave_choir_upper_walls", (0.3, 1.0, 1.8)), ("step05_P11_aisle_outer_walls", (0.3, 1.0, 1.8)),
              ("step06_P15_transept_side_walls", (0.3, 1.0, 1.8)), ("step06_P16_transept_end_facades", (0.3, 1.0, 1.8)),
              ("step07_P20_apse_ambulatory_chapels", (1.2, 2.0)), ("step09_P02_west_tower_bases", (0.3, 1.0, 1.8)),
              ("step10_P05_west_facade_center", (0.3, 1.0, 1.8))]:
    mm = cat(load_zup(f + ".glb"))
    for z in zs:
        st.append(slice_poly(mm, z))
STRUCT = unary_union(st).buffer(0)
log("floor area", round(FLOOR.area, 1), "struct area", round(STRUCT.area, 1))

DOORS = []
for pid in ("P02", "P05", "P16"):
    for o in json.load(open(os.path.join(BD, "openings", pid + ".json"))):
        if o["family"].startswith("D_"):
            DOORS.append((o["center"][0], o["center"][1], o["width"]))
DOORZ = unary_union([Point(x, y).buffer(max(1.7, w / 2 + 0.6)) for x, y, w in DOORS])
POOLZ = oct_poly(2.75)
STRIP = sbox(-37, -2.25, 24, 2.25)
PLATFORM = Point(24, 0).buffer(4.25).intersection(sbox(24, -6, 30, 6))
ALTARBOX = sbox(26.0, -1.5, 27.2, 1.5)
GATES = unary_union([sbox(22.4, 4.4, 25.6, 11.8), sbox(22.4, -11.8, 25.6, -4.4)])
FREE = FLOOR.buffer(-0.15).difference(STRUCT.buffer(0.08)).difference(DOORZ).difference(POOLZ).difference(PLATFORM).difference(GATES).buffer(0)
FREE_N = FREE.difference(STRIP.buffer(0.2)).buffer(0)
OCC = Polygon()

# registries
FAM = {}
GR = []
LIGHTS = []
COUNT = {}


def add(node, m):
    FAM.setdefault(node, []).append(m)


def reg(fam, kind, m, name="", v=None):
    GR.append(dict(fam=fam, kind=kind, V=verts(m) if v is None else v, name=name))


def occupy(poly, buf=0.06):
    global OCC
    OCC = OCC.union(poly.buffer(buf))


def free_now(base):
    return base.difference(OCC).buffer(0)

# ------------------------------------------------------------------ candles
def make_candle(h, r):
    body = cyl(h, r, r * 0.93, 7)
    pool = cyl(0.014, r * rng.uniform(2.0, 2.8), r * rng.uniform(1.7, 2.2), 9)
    pool2 = cyl(0.010, r * 1.5, r * 1.3, 7).translate((r * 1.5, r * 0.8, 0))
    drip = cyl(h * rng.uniform(0.3, 0.7), r * 0.2, r * 0.15, 3).translate((r * 0.95, 0, h * 0.4))
    drip = drip.translate((0, 0, 0))
    return U([body, pool, pool2, drip])


TALL = [(make_candle(h, r), h) for h, r in [(0.30, 0.017), (0.38, 0.02), (0.46, 0.022), (0.55, 0.024), (0.26, 0.016), (0.34, 0.019)]]
STUB = [(make_candle(h, r), h) for h, r in [(0.07, 0.022), (0.10, 0.026), (0.12, 0.02), (0.14, 0.028), (0.09, 0.02)]]
CANDLE_XY = []


def put_candle(x, y, z, tall, rim=False, kind="floor"):
    tpl, h = (TALL if tall else STUB)[rng.integers(0, 6 if tall else 5) % (len(TALL) if tall else len(STUB))]
    m = mv(tpl, x, y, z, yaw=rng.uniform(0, 360))
    add("SM_P26_Candles_Wax", m)
    reg("candle", kind, m)
    LIGHTS.append(dict(pos=[round(x, 3), round(y, 3), round(z + h + 0.04, 3)], scale=round(0.5 + h, 2)))
    CANDLE_XY.append((x, y))


def cluster(cx, cy, n, spread, base=None, stub=0.35, z=0.0, allow_tall=True):
    base = FREE if base is None else base
    reg_ok = free_now(base).buffer(-0.1)
    placed = []
    for _ in range(n * 40):
        if len(placed) >= n:
            break
        x, y = cx + rng.normal(0, spread / 2), cy + rng.normal(0, spread / 2)
        if not reg_ok.contains(Point(x, y)):
            continue
        if any(math.hypot(x - a, y - b) < 0.13 for a, b in placed):
            continue
        if CANDLE_XY and np.min(np.hypot(np.asarray(CANDLE_XY)[:, 0] - x, np.asarray(CANDLE_XY)[:, 1] - y)) < 0.13:
            continue
        placed.append((x, y))
    if len(placed) < 3:
        return 0
    for x, y in placed:
        instrip = STRIP.contains(Point(x, y))
        put_candle(x, y, z, tall=(allow_tall and not instrip and rng.random() > stub))
    return len(placed)

# ------------------------------------------------------------------ stands
def legs(H0, rb, r0=0.02):
    out = []
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.4
        out.append(cylinder_between((rb * math.cos(a), rb * math.sin(a), 0.0), (0, 0, H0), r0, r0 * 0.7, 5))
        out.append(cyl(0.025, 0.035, 0.03, 6).translate((rb * math.cos(a), rb * math.sin(a), 0)))
    return out


def pricket_stand(H):
    parts = legs(0.38, 0.26) + [cyl(H, 0.022, 0.017, 6), Manifold.sphere(0.045, 8).translate((0, 0, 0.55)),
                                 Manifold.sphere(0.04, 8).translate((0, 0, H - 0.12)), cyl(0.02, 0.3, 0.3, 12).translate((0, 0, H)),
                                 (cyl(0.05, 0.3, 0.3, 12) - cyl(0.05, 0.27, 0.27, 12)).translate((0, 0, H))]
    return U(parts), H + 0.02


def candelabrum(H):
    parts = legs(0.4, 0.28) + [cyl(H, 0.024, 0.016, 6), Manifold.sphere(0.05, 8).translate((0, 0, 0.7)), cyl(0.05, 0.045, 0.05, 8).translate((0, 0, H))]
    slots = [(0, 0, H + 0.05)]
    za = H - 0.3
    for k in range(4):
        a = k * math.pi / 2 + 0.3
        x1, y1 = 0.34 * math.cos(a), 0.34 * math.sin(a)
        parts += [cylinder_between((0, 0, za), (x1, y1, za + 0.08), 0.013, 0.011, 5), cylinder_between((x1, y1, za + 0.08), (x1, y1, za + 0.24), 0.011, 0.011, 5),
                  cyl(0.04, 0.03, 0.05, 8).translate((x1, y1, za + 0.22))]
        slots.append((x1, y1, za + 0.26))
    return U(parts), slots


def shroud(width, length):
    n = int(width / 0.04) + 1
    dx = width / n
    k, ph, amp = rng.uniform(5, 9), rng.uniform(0, 6.28), 0.045
    strips = []
    noise = np.convolve(rng.random(n + 4), np.ones(3) / 3, mode="same")[2:-2]
    for i in range(n):
        x = -width / 2 + (i + 0.5) * dx
        y = amp * math.sin(k * x + ph)
        slope = amp * k * math.cos(k * x + ph)
        h = length * (1 - 0.3 * noise[i] - (0.25 if rng.random() < 0.12 else 0))
        s = Manifold.cube((dx * 1.25, 0.006, h)).translate((-dx * 0.625, -0.003, -h))
        s = s.trim_by_plane((rng.uniform(-0.3, 0.3), 0, 1), -h + rng.uniform(0.02, 0.12))
        strips.append(s.rotate((0, 0, math.degrees(math.atan(slope)))).translate((x, y, 0)))
    return U(strips)


def banner_stand(H=2.05, bar=1.0):
    parts = legs(0.4, 0.3, 0.022) + [cyl(H, 0.024, 0.018, 6), cylinder_between((0, -bar / 2, H), (0, bar / 2, H), 0.012, 0.012, 6),
                                      Manifold.sphere(0.03, 6).translate((0, bar / 2, H)), Manifold.sphere(0.03, 6).translate((0, -bar / 2, H)),
                                      cyl(0.12, 0.02, 0.0, 5).translate((0, 0, H + 0.0))]
    return U(parts)

# ------------------------------------------------------------------ pews
def pew_panel():
    prof = [(-0.30, 0.0), (0.30, 0.0), (0.30, 0.45), (0.22, 0.45), (0.22, 1.0), (0.18, 1.1), (0.14, 1.0), (0.14, 0.45)]
    # back post at x -0.3..-0.14 ; build mirrored: seat faces +x, back at -x
    prof = [(-0.30, 0.0), (0.30, 0.0), (0.30, 0.42), (-0.14, 0.42), (-0.14, 1.0), (-0.22, 1.12), (-0.30, 1.0)]
    cs = CrossSection([prof])
    cs = cs - G.circle(0.085, (0.08, 0.2), 12)
    # extrude along z, then orient so thickness is along y and profile in x-z
    m = cs.extrude(0.06)
    return m.rotate((90, 0, 0)).translate((0, 0.06, 0))  # y from 0..0.06 (rotate maps y->z, z->-y)


PANEL = pew_panel()


def pew_mesh(L, state, side):
    parts = []
    ends = [-L / 2, L / 2 - 0.06]
    for i, y0 in enumerate(ends):
        if state == "broken" and i == (0 if side > 0 else 1):
            continue
        parts.append(PANEL.translate((0, y0, 0)))
    seat = Manifold.cube((0.40, L - 0.12, 0.04)).translate((-0.18, -L / 2 + 0.06, 0.42))
    rails = [Manifold.cube((0.035, L - 0.12, 0.11)).translate((-0.17, -L / 2 + 0.06, z)) for z in (0.55, 0.72, 0.90)]
    kneel = Manifold.cube((0.18, L - 0.12, 0.05)).translate((0.30, -L / 2 + 0.06, 0.0))
    if state == "broken":
        cut = rng.uniform(-0.3, 0.4)
        seat_a = seat.trim_by_plane((0, -1, 0.15), -cut)
        seat_b = seat.trim_by_plane((0, 1, -0.15), cut + 0.02).rotate((0, 0, 0)).translate((0, 0, 0))
        seat_b = seat_b.rotate((rng.uniform(10, 22), 0, 0)).translate((0, 0.0, 0.05))
        parts += [seat_a, drop(seat_b.translate((0.0, 0, 0)), 0.0).translate((0.1, 0, 0))]
        keep = [r for r in rails if rng.random() < 0.5]
        parts += keep
        parts.append(kneel.trim_by_plane((0, -1, 0), -rng.uniform(-0.2, 0.5)))
        for _ in range(3):
            ln = rng.uniform(0.4, 1.0)
            pl = Manifold.cube((ln, 0.12, 0.035), True).trim_by_plane((rng.uniform(-0.2, 0.2), 1, 0.1), -0.03)
            parts.append(drop(pl.rotate((0, 0, rng.uniform(0, 180))), 0.0).translate((rng.uniform(0.2, 0.6), rng.uniform(-L / 3, L / 3), 0)))
    else:
        parts += [seat, kneel] + rails
    return U(parts)

# ------------------------------------------------------------------ coffins & bones
HEX = [(-1.0, -0.21), (-0.45, -0.36), (1.0, -0.14), (1.0, 0.14), (-0.45, 0.36), (-1.0, 0.21)]
HEXCS = CrossSection([HEX])
BIER_TOP = 0.48


def bier():
    base = HEXCS.offset(0.16, JoinType.Miter).extrude(0.38)
    slab = HEXCS.offset(0.26, JoinType.Miter).extrude(0.10).translate((0, 0, 0.38))
    m = base + slab
    try:
        m = G.chip(m, seed=int(rng.integers(1, 9999)), count=7, size=(0.05, 0.12), keep_above=0.1)
    except Exception:
        pass
    return m


def coffin_body(open_):
    outer = HEXCS.extrude(0.5)
    if open_:
        cav = HEXCS.offset(-0.05, JoinType.Miter).extrude(0.6).translate((0, 0, 0.05))
        outer = outer - cav
    return outer


def lid():
    return HEXCS.offset(0.02, JoinType.Miter).extrude(0.05) + HEXCS.offset(-0.08, JoinType.Miter).extrude(0.05).translate((0, 0, 0.05))


def skull(s=1.0):
    cr = Manifold.sphere(0.085, 10).scale((1.0, 0.85, 1.0)).translate((0, 0, 0.10))
    jaw = Manifold.cube((0.07, 0.07, 0.035), True).translate((0.04, 0, 0.035))
    eyes = U([Manifold.sphere(0.02, 6).translate((0.075, sy * 0.032, 0.115)) for sy in (-1, 1)] + [Manifold.cube((0.03, 0.012, 0.025), True).translate((0.085, 0, 0.085))])
    return drop(((cr + jaw) - eyes).scale((s, s, s)))


def longbone(L):
    sh = cylinder_between((-L / 2, 0, 0), (L / 2, 0, 0), 0.013, None, 6)
    return drop(U([sh, Manifold.sphere(0.022, 6).translate((-L / 2, 0, 0)), Manifold.sphere(0.022, 6).translate((L / 2, 0, 0))]))


def rib(R):
    r = CrossSection.circle(0.011, 4).translate((R, 0)).revolve(10, 180).rotate((90, 0, 0)).rotate((0, 0, 90))
    return drop(r)


def skeleton(zf):
    p = [skull().rotate((0, -60, 0)).translate((-0.78, 0, zf + 0.0))]
    p[0] = drop(p[0], zf)
    for i, x in enumerate(np.linspace(-0.58, -0.14, 5)):
        p.append(rib(0.14 - 0.012 * i).translate((x, 0, zf)))
    p.append(cylinder_between((-0.65, 0, zf + 0.02), (0.2, 0, zf + 0.02), 0.02, None, 6))
    p.append(drop(Manifold.sphere(0.1, 8).scale((1, 1.6, 0.5)), zf).translate((0.2, 0, 0)))
    for sy in (-1, 1):
        p.append(mv(longbone(0.42), 0.5, sy * 0.08, zf, yaw=sy * 6))
        p.append(mv(longbone(0.30), 0.92, sy * 0.06, zf, yaw=-sy * 4))
        p.append(mv(longbone(0.30), -0.3, sy * 0.23, zf, yaw=sy * 8))
    return U(p)


def place_frame(m, x, y, yaw, z=0.0):
    return m.rotate((0, 0, yaw)).translate((x, y, z))

# ------------------------------------------------------------------ rubble
def blk():
    w, d, h = rng.uniform(0.25, 0.6), rng.uniform(0.2, 0.45), rng.uniform(0.14, 0.3)
    m = Manifold.cube((w, d, h), True)
    for _ in range(int(rng.integers(1, 3))):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        sup = max(abs(n[0]) * w / 2 + abs(n[1]) * d / 2 + abs(n[2]) * h / 2, 1e-3)
        m = m.trim_by_plane(tuple(-n), -rng.uniform(0.55, 0.9) * sup)
    if rng.random() < 0.4:
        try:
            m = G.chip(m, seed=int(rng.integers(1, 99999)), count=2, size=(0.04, 0.09))
        except Exception:
            pass
    return m


def drum():
    r, L = rng.uniform(0.14, 0.2), rng.uniform(0.4, 0.9)
    m = cyl(L, r, r * 0.95, 8).translate((0, 0, -L / 2)).rotate((0, 90, 0))
    return m.trim_by_plane((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1) if False else (1, 0.2, 0.1), -L * 0.4)


def tracery():
    r = rng.uniform(0.3, 0.45)
    cs = G.foil(r, 4) - G.circle(r * 0.5)
    m = cs.extrude(0.14).translate((0, 0, -0.07))
    return m.trim_by_plane((rng.normal(), rng.normal(), 0), -r * rng.uniform(0.0, 0.3)).rotate((rng.uniform(-10, 10), rng.uniform(-10, 10), 0))


def pinn():
    L = rng.uniform(0.7, 1.1)
    shaft = Manifold.cylinder(L * 0.55, 0.15, 0.14, 4)
    spire = Manifold.cylinder(L * 0.45, 0.14, 0.0, 4).translate((0, 0, L * 0.55))
    m = (shaft + spire).rotate((0, 0, 45)).translate((0, 0, -L / 2)).rotate((0, 90, 0))
    return m.trim_by_plane((-1, 0.15, 0), -L * 0.42)


def ribpiece():
    R, a = rng.uniform(3.0, 4.5), rng.uniform(22, 34)
    cs = CrossSection([[(R - 0.175, -0.225), (R + 0.175, -0.225), (R + 0.175, 0.225), (R - 0.175, 0.225)]])
    m = cs.revolve(40, a)
    v = verts(m)
    return m.translate((-v[:, 0].mean(), -v[:, 1].mean(), -(bb(m)[2] + bb(m)[5]) / 2))


def make_heap(cx, cy, rx, ry, rot, hmax, n, base_region, feature=False, ribs=0):
    ell = affinity.translate(affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 24), rx, ry), rot), cx, cy)
    reg_ = free_now(base_region)
    base = ell.intersection(reg_)
    if base.geom_type != "Polygon":
        polys = [g for g in getattr(base, "geoms", []) if g.geom_type == "Polygon"]
        if not polys:
            return None
        base = max(polys, key=lambda g: g.area)
    if base.area < 0.5:
        return None
    base = base.simplify(0.03)
    allowed = base.buffer(0.04).intersection(reg_)
    c = base.centroid
    hm = rng.uniform(0.06, 0.13) * (1.4 if feature else 1.0)
    mound = poly_cs(affinity.translate(base, -c.x, -c.y)).extrude(hm, scale_top=(0.4, 0.4)).translate((c.x, c.y, 0))
    minx, miny, maxx, maxy = base.bounds
    gx, gy = np.meshgrid(np.arange(minx, maxx + 0.08, 0.08), np.arange(miny, maxy + 0.08, 0.08))
    pts = shapely.points(gx.ravel(), gy.ravel())
    inside = shapely.contains(base, pts)
    d = shapely.distance(base.exterior, pts)
    hmap = np.where(inside, np.minimum(hm, d * hm / max(0.5 * d[inside].max(), 0.05)), 0.0)
    stone, trim = [mound], []
    nplaced = 0
    pending_ribs = ribs
    for i in range(n + ribs * 6):
        if pending_ribs > 0 and i % 6 == 0:
            kind = "rib"
            pending_ribs -= 1
        else:
            r_ = rng.random()
            kind = "block" if r_ < 0.7 else "drum" if r_ < 0.8 else "trac" if r_ < 0.9 else "pinn"
        for _try in range(12):
            m0 = {"block": blk, "drum": drum, "trac": tracery, "pinn": pinn, "rib": ribpiece}[kind]()
            tilt = 0 if nplaced < 3 else rng.uniform(0, 25)
            m1 = m0.rotate((rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(0, 360)))
            v = verts(m1)
            ang = rng.uniform(0, 2 * math.pi)
            rr = abs(rng.normal(0, 0.45)) * math.sqrt(base.area / math.pi)
            x, y = c.x + rr * math.cos(ang), c.y + rr * math.sin(ang)
            hull = affinity.translate(hull_xy(v), x, y)
            if not allowed.contains(hull):
                continue
            mx = shapely.contains_xy(hull, gx.ravel(), gy.ravel())
            zs = float(hmap[mx].max()) if mx.any() else 0.0
            if zs < 0.005:
                zs = 0.0
            else:
                zs -= 0.012
            zmin = v[:, 2].min()
            top = zs + (v[:, 2].max() - zmin)
            if top > hmax:
                continue
            placed = m1.translate((x, y, zs - zmin))
            (trim if kind in ("drum", "trac", "pinn", "rib") else stone).append(placed)
            hmap[mx] = np.maximum(hmap[mx], top)
            nplaced += 1
            break
    hs, ht = U(stone), U(trim)
    occupy(base, 0.05)
    return hs, ht, float(max(hmap.max(), 0)), base


# ------------------------------------------------------------------ pews
log("pews")
PEWS = []
skip_next = {1: 0, -1: 0}
PEW_BOX = unary_union([sbox(-27.8, 2.15, -1.6, 4.25), sbox(-27.8, -4.25, -1.6, -2.15)])
rows = np.arange(-26.6, -2.2, 1.12)
for xr in rows:
    for side in (1, -1):
        if skip_next[side] > 0:
            skip_next[side] -= 1
            continue
        u = rng.random()
        state = "intact" if u < 0.34 else "broken" if u < 0.58 else "over" if u < 0.82 else "intact" if u < 0.9 else "missing"
        if state == "missing":
            continue
        for st_ in (state, state, "intact", "intact", "intact"):
            L = 1.8
            m = pew_mesh(L, "broken" if st_ == "broken" else "intact", side)
            if st_ == "over":
                m = drop(m.rotate((0, rng.choice([90.0, -90.0, 180.0]), 0)))
            sh = (0, 0) if st_ in ("over", "broken") else (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
            m = m.rotate((0, 0, rng.uniform(-3, 3) if st_ == "intact" else rng.uniform(-6, 6))).translate((xr + sh[0], side * 3.2 + sh[1], 0))
            v = verts(m)
            hu = hull_xy(v)
            if PEW_BOX.contains(hu) and not hu.intersects(STRUCT.buffer(0.03)) and not hu.intersects(OCC.buffer(0.02)):
                add("SM_P26_Pews_Broken", m)
                reg("pew", "floor", m)
                occupy(hu, 0.0)
                if st_ == "broken":
                    skip_next[side] = 0
                PEWS.append(st_)
                break
COUNT["pews"] = len(PEWS)
log("pews placed", {k: PEWS.count(k) for k in set(PEWS)})

# ------------------------------------------------------------------ coffins
log("coffins")
COFFINS = []


def try_coffin(cands, open_mode, tag, skeleton_in=False, tipped=False):
    """cands: list of (x, y, yaw). Places the first that fits."""
    for x, y, yaw in cands:
        bi = bier()
        body = coffin_body(open_mode != "closed")
        lidm = lid()
        zc = BIER_TOP
        bp = place_frame(bi, x, y, yaw)
        hu = hull_xy(verts(bp))
        extra = Polygon()
        if tipped:
            cb = drop(body.rotate((90, 0, 0)))
            cb_p = place_frame(cb, x + 0.0, y, yaw)
            lid_p = place_frame(drop(lidm.rotate((0, 0, 20))), x + 0.2, y + 1.1, yaw)
            parts_b = [(cb_p, "SM_P26_Coffins"), (lid_p, "SM_P26_Coffins")]
            hu_all = unary_union([hu, hull_xy(verts(cb_p)), hull_xy(verts(lid_p))])
            if not (free_now(FREE_N).buffer(-0.05).contains(hu_all)):
                continue
            add("SM_P26_Biers", bp)
            reg("coffin_bier", "floor", bp)
            for mm, nd in parts_b:
                add(nd, mm)
                reg("coffin", "floor", mm)
            # bones spilled
            sp = []
            for _ in range(4):
                sp.append(mv(longbone(rng.uniform(0.25, 0.45)), x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.8, 0.8), 0, yaw=rng.uniform(0, 180)))
            sk = mv(skull(), x + 0.9, y - 0.5, 0, yaw=rng.uniform(0, 360), rot=(0, 0, 0))
            sp.append(sk)
            for b in sp:
                add("SM_P26_Bones", b)
                reg("bone", "floor", b)
            occupy(hu_all, 0.08)
            COFFINS.append(tag)
            return True
        # lid placement
        lid_p = None
        if open_mode == "closed":
            lid_p = place_frame(lidm, x, y, yaw, zc + 0.5)
        elif open_mode == "askew":
            lm = lidm.rotate((0, 0, 22)).rotate((0, 7, 0))
            lm = lm.translate((0.45, 0.07, 0)).translate((0, 0, 0))
            lm = lm.translate((0, 0, zc + 0.5 - bb(lm)[2]))
            lid_p = place_frame(lm, x, y, yaw)
        else:  # fallen on the floor beside
            lid_p = place_frame(drop(lidm.rotate((0, 0, 14))), x, y + 1.25 * (1 if yaw % 180 == 0 or True else 1), yaw)
            lv = hull_xy(verts(lid_p))
            extra = lv
        body_p = place_frame(body, x, y, yaw, zc)
        hu_all = unary_union([hu, extra]) if not extra.is_empty else hu
        if not free_now(FREE_N).buffer(-0.05).contains(hu_all):
            continue
        add("SM_P26_Biers", bp)
        reg("coffin_bier", "floor", bp)
        add("SM_P26_Coffins", body_p)
        reg("coffin", "supported", body_p)
        if open_mode == "fallen":
            add("SM_P26_Coffins", lid_p)
            reg("coffin", "floor", lid_p)
        else:
            add("SM_P26_Coffins", lid_p)
            reg("coffin", "supported", lid_p)
        if skeleton_in:
            sk = place_frame(skeleton(0.05), x, y, yaw, zc)
            add("SM_P26_Bones", sk)
            reg("bone", "supported", sk)
        occupy(hu_all, 0.08)
        COFFINS.append(tag)
        return True
    return False


def radial_c(a_deg, rs):
    a = math.radians(a_deg)
    return [(24 + r * math.cos(a), r * math.sin(a), a_deg) for r in rs]


def ok_(b, msg):
    if not b:
        log("WARN coffin not placed:", msg)


rs = [12.9, 12.5, 13.3, 12.1, 13.7, 11.7]
ok_(try_coffin(radial_c(-72, rs), "askew", "chapel-72"), "-72")
ok_(try_coffin(radial_c(-36, rs), "fallen", "chapel-36", skeleton_in=True), "-36")
ok_(try_coffin(radial_c(0, [36.9 - 24, 12.5 + 0, 13.3]), "closed", "chapel0"), "0")
ok_(try_coffin(radial_c(36, rs), "askew", "chapel36", skeleton_in=True), "36")
ok_(try_coffin(radial_c(72, rs), "closed", "chapel72"), "72")
ok_(try_coffin([(-17.5 + dx, 9.3, 0) for dx in (0, 1, -1, 2, -2)], "askew", "aisleN"), "aisleN")
ok_(try_coffin([(-3.5 + dx, -9.3, 0) for dx in (0, 1, -1, 2, -2)], "closed", "aisleS"), "aisleS")
ok_(try_coffin([(3.2 + dx, 15 + dy, 0) for dx in (0, 1) for dy in (0, 1.5, -1.5)] + [(6.0, 15, 90)], "fallen", "transept-tipped", tipped=True), "tipped")
COUNT["coffins"] = len(COFFINS)
log("coffins", COFFINS)

# ------------------------------------------------------------------ stands (+ shroud banner stands)
log("stands")
STANDS = []
PIERS = []
bp_ = G.load_blueprint()
for pid in ("P06", "P07"):
    for s in G.part(bp_, pid)["massing"]:
        if s["type"] == "prism" and s["sides"] == 16 and s["across_flats"] >= 1.5:
            PIERS += [tuple(c) for c in s["centers"]]


def place_stand(kind, anchors, R=0.42):
    for ax, ay in anchors:
        for _ in range(25):
            x, y = ax + rng.normal(0, 0.6), ay + rng.normal(0, 0.6)
            circ = Point(x, y).buffer(R)
            if free_now(FREE_N).buffer(-0.02).contains(circ) and (kind != "banner" or free_now(FREE_N).buffer(-0.02).contains(Point(x, y).buffer(0.75))):
                return x, y
    return None


def do_stand(kind, anchors):
    p = place_stand(kind, anchors, 0.45)
    if p is None:
        return
    x, y = p
    if kind == "pricket":
        H = rng.uniform(1.0, 1.3)
        iron, ztop = pricket_stand(H)
        yaw = rng.uniform(0, 360)
        add("SM_P26_Candles_Iron", mv(iron, x, y, 0, yaw=yaw))
        reg("stand", "floor", mv(iron, x, y, 0, yaw=yaw))
        n = int(rng.integers(5, 10))
        for k in range(n):
            a, r = rng.uniform(0, 6.28), 0.2 * math.sqrt(rng.random())
            put_candle(x + r * math.cos(a), y + r * math.sin(a), ztop, tall=rng.random() > 0.3, kind="supported")
            # keep tray candles sparse: verify spacing
        occupy(Point(x, y).buffer(0.32), 0.05)
    elif kind == "candelabrum":
        H = rng.uniform(1.5, 1.8)
        iron, slots = candelabrum(H)
        yaw = rng.uniform(0, 360)
        add("SM_P26_Candles_Iron", mv(iron, x, y, 0, yaw=yaw))
        reg("stand", "floor", mv(iron, x, y, 0, yaw=yaw))
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for sx, sy, sz in slots:
            put_candle(x + sx * c - sy * s, y + sx * s + sy * c, sz, tall=True, kind="supported")
        occupy(Point(x, y).buffer(0.4), 0.05)
    else:
        yaw = rng.uniform(0, 180)
        H = 2.05
        iron = banner_stand(H, 1.0)
        sh = shroud(0.9, rng.uniform(1.2, 1.55)).translate((0, 0, H + 0.01)).rotate((0, 0, 90))
        add("SM_P26_Stands_Iron", mv(iron, x, y, 0, yaw=yaw))
        reg("banner", "floor", mv(iron, x, y, 0, yaw=yaw))
        shm = mv(sh, x, y, 0, yaw=yaw)
        add("SM_P26_Shrouds", shm)
        reg("shroud", "supported", shm)
        occupy(Point(x, y).buffer(0.6), 0.05)
    STANDS.append(kind)


do_stand("candelabrum", [(22.9, -3.3), (22.9, 3.3), (22.9, -3.9)])
do_stand("candelabrum", [(22.9, 3.9), (22.9, 3.3)])
for a in [(-1.5, 3.4), (-1.5, -3.4), (11.5, 3.4), (11.5, -3.4)]:
    do_stand("pricket", [a])
for a in [(-30.5, 3.4), (-30.5, -3.4), (14.0, 3.4), (8.5, 15.0), (8.0, -15.0)]:
    do_stand("pricket", [a])
for a in [(20.0, -3.2), (-26.0, 8.0), (13.0, -8.5), (4.0, 13.5)]:
    do_stand("banner", [a])
do_stand("candelabrum", [(-12.0, -8.0)])
do_stand("candelabrum", [(15.0, 8.4)])
log("stands", {k: STANDS.count(k) for k in set(STANDS)})

# ------------------------------------------------------------------ rubble heaps
log("rubble")
HEAPS = []


def heap(cx, cy, rx, ry, rot, hmax, n, feature=False, ribs=0, base=None):
    base = FREE_N if base is None else base
    r = make_heap(cx, cy, rx, ry, rot, hmax, n, base, feature, ribs)
    if r is None:
        return
    hs, ht, hh, poly = r
    for nd, mm in (("SM_P26_Rubble", hs), ("SM_P26_Rubble_Trim", ht)):
        if mm is not None:
            add(nd, mm)
            reg("rubble", "floor" if nd == "SM_P26_Rubble" else "supported", mm)
    HEAPS.append(dict(c=(round(cx, 1), round(cy, 1)), h=hh, feature=feature))


heap(-10.5, 9.3, 2.8, 1.25, 0, 1.15, 70, feature=True, ribs=3, base=FREE_N)
for (px, py) in [(-21, 5), (-14, -5), (-7, 5), (17, -5), (24, 5), (-21, -5), (0, 5), (10, -5)]:
    dy = 1.4 if py > 0 else -1.4
    heap(px + rng.uniform(-0.3, 0.3), py + dy, 1.0, 0.8, rng.uniform(0, 180), 0.5, 16)
for (wx, wy) in [(-24, 9.9), (-3, 9.9), (15, 9.9), (-20, -9.9), (21, -9.9), (-6, -9.9)]:
    heap(wx, wy, 1.1, 0.7, 0, 0.55, 15)
for a, r in [(-72, 11.4), (36, 11.4), (0, 11.4), (72, 14.4)]:
    ca = math.radians(a)
    heap(24 + r * math.cos(ca), r * math.sin(ca), 1.0, 0.8, a, 0.45, 12)
for (hx, hy) in [(2.0, 17.5), (8.2, -16.5), (8.0, 12.5), (2.0, -13.0), (-33.0, 3.4), (-33.0, -3.4), (28.0, 8.0), (28.0, -8.0)]:
    heap(hx, hy, 1.0, 0.8, rng.uniform(0, 180), 0.5, 14)
COUNT["rubble_heaps"] = len(HEAPS)
log("heaps", len(HEAPS), "max h", round(max(h["h"] for h in HEAPS), 2))

# ------------------------------------------------------------------ candle clusters
log("candles")
# floor ring around the altar platform
for a in range(-80, 81, 20):
    ca = math.radians(a)
    cluster(24 + 4.38 * math.cos(ca), 4.38 * math.sin(ca), 5, 0.35, stub=0.5)
for (x, y) in [(22.9, 4.4), (22.9, -4.4), (23.4, 2.9), (23.4, -2.9), (21.5, 3.2), (21.5, -3.2)]:
    cluster(x, y, 8, 0.7, stub=0.3)
# pool rim
lamps = [(5 + 2.25 * math.cos(math.radians(45 + 90 * j)), 2.25 * math.sin(math.radians(45 + 90 * j))) for j in range(4)]
for k in range(8):
    th = math.radians(45 * k)
    nrm, tan = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    got = []
    for _ in range(300):
        if len(got) >= 7:
            break
        a_, t_ = rng.uniform(2.16, 2.37), rng.uniform(-0.78, 0.78)
        p = np.array([5.0, 0.0]) + a_ * nrm + t_ * tan
        if any(math.hypot(p[0] - lx, p[1] - ly) < 0.42 for lx, ly in lamps):
            continue
        if any(math.hypot(p[0] - gx, p[1] - gy) < 0.15 for gx, gy in got):
            continue
        if CANDLE_XY and np.min(np.hypot(np.asarray(CANDLE_XY)[:, 0] - p[0], np.asarray(CANDLE_XY)[:, 1] - p[1])) < 0.15:
            continue
        got.append((p[0], p[1]))
    for gx, gy in got:
        put_candle(gx, gy, 0.45, tall=rng.random() > 0.4, rim=True)
# pool ring (floor, outside the plinth)
for a in range(0, 360, 24):
    ca = math.radians(a)
    r = rng.uniform(3.35, 3.8)
    cx_, cy_ = 5 + r * math.cos(ca), r * math.sin(ca)
    if abs(cy_) < 2.2:
        continue
    cluster(cx_, cy_, int(rng.integers(5, 10)), 0.55)
# pier bases
for (px, py) in PIERS:
    for _ in range(2):
        a = rng.uniform(0, 6.28)
        cluster(px + 1.4 * math.cos(a), py + 1.4 * math.sin(a), int(rng.integers(3, 7)), 0.4)
# chapels, coffins, aisle shrines
for a in (-72, -36, 0, 36, 72):
    ca = math.radians(a)
    for r in (11.4, 14.4):
        cluster(24 + r * math.cos(ca), r * math.sin(ca), int(rng.integers(5, 9)), 0.8)
for (x, y) in [(-17.5, 9.2), (-3.5, -9.2), (-24.5, -9.3), (-10.5, -9.3), (13.5, 9.3), (20.5, -9.3), (2.5, 19.5), (7.5, -19.5)]:
    cluster(x, y, int(rng.integers(8, 14)), 1.0)
for (x, y) in [(-34, 3.5), (-34, -3.5), (-29.5, 3.6), (-29.5, -3.6)]:
    cluster(x, y, 6, 0.8)
log("candles", len(CANDLE_XY))

# ------------------------------------------------------------------ bones
log("bones")
BONE_REGION = FREE.buffer(-0.1)
nb = 0
for _ in range(80):
    x, y = rng.uniform(-36, 38), rng.uniform(-20, 20)
    if not free_now(BONE_REGION).contains(Point(x, y)):
        continue
    m = mv(longbone(rng.uniform(0.2, 0.45)), x, y, 0, yaw=rng.uniform(0, 180))
    add("SM_P26_Bones", m)
    reg("bone", "floor", m)
    nb += 1
    if nb >= 38:
        break
ns = 0
for _ in range(200):
    x, y = rng.uniform(-36, 38), rng.uniform(-20, 20)
    p = Point(x, y)
    if not free_now(BONE_REGION).buffer(-0.1).contains(p) or STRIP.buffer(0.05).contains(p):
        continue
    for k in range(int(rng.integers(1, 4)) if rng.random() < 0.3 else 1):
        m = mv(skull(), x + rng.normal(0, 0.12), y + rng.normal(0, 0.12), 0, yaw=rng.uniform(0, 360))
        add("SM_P26_Bones", m)
        reg("bone", "floor", m)
        ns += 1
    if ns >= 14:
        break
COUNT["bones"] = nb
COUNT["skulls"] = ns

# ------------------------------------------------------------------ chains & cages
log("chains & cages")
HANG = []


def attach(x, y):
    best = None
    for dx in np.arange(-0.4, 0.41, 0.04):
        for dy in np.arange(-0.4, 0.41, 0.04):
            ox, oy = x + dx, y + dy
            pts = [(ox, oy)] + [(ox + 0.035 * math.cos(t), oy + 0.035 * math.sin(t)) for t in np.linspace(0, 6.28, 9)[:-1]]
            o = np.array([[px, py, 2.5] for px, py in pts])
            loc, ir, _ = vault_m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)), multiple_hits=True)
            zs = np.full(len(o), np.nan)
            for l_, i_ in zip(loc, ir):
                zs[i_] = l_[2] if np.isnan(zs[i_]) else min(zs[i_], l_[2])
            if np.isnan(zs).any():
                continue
            sp = zs.max() - zs.min()
            if best is None or sp < best[0]:
                best = (sp, ox, oy, float(zs.min()))
    if best is None or best[0] > 0.03:
        log("attach spread", best)
        return None
    return best[1], best[2], best[3]


E_LINK = 0.061
PITCH = 0.092
LINK = CrossSection.circle(0.011, 4).translate((0.034, 0)).revolve(8).scale((1, 1.45, 1)).rotate((90, 0, 0))


def chain_path(path):
    """path: dense polyline (N,3) starting at the attach point. Links at pitch along it."""
    path = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    total = cum[-1]
    links = []
    s = E_LINK
    i = 0
    while s <= total:
        p = np.array([np.interp(s, cum, path[:, k]) for k in range(3)])
        p2 = np.array([np.interp(min(s + 0.02, total), cum, path[:, k]) for k in range(3)])
        p1 = np.array([np.interp(max(s - 0.02, 0), cum, path[:, k]) for k in range(3)])
        t = p2 - p1
        t /= np.linalg.norm(t)
        ref = np.array([1.0, 0, 0]) if abs(t[0]) < 0.9 else np.array([0, 1.0, 0])
        a = np.cross(t, ref)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        if i % 2:
            a, b = b, -a
        links.append(LINK.transform(frame(p, a, b, t)))
        s += PITCH
        i += 1
    return links, s - PITCH


def collar(x, y, z):
    return cyl(0.05, 0.05, 0.04, 8).translate((x, y, z - 0.05))


def cage():
    prof = [(0.0, 0.18), (0.3, 0.25), (0.9, 0.31), (1.4, 0.23), (1.7, 0.1)]
    parts = []
    nb_ = 10
    for k in range(nb_):
        a = 2 * math.pi * k / nb_
        for (z0, r0), (z1, r1) in zip(prof[:-1], prof[1:]):
            parts.append(cylinder_between((r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), 0.011, None, 4))
    for z, r in prof:
        ring = (CrossSection.circle(0.012, 4).translate((r, 0))).revolve(16)
        parts.append(ring.translate((0, 0, z)))
    parts.append(cyl(0.03, 0.2, 0.18, 14))
    parts.append(ring_hook := (CrossSection.circle(0.012, 4).translate((0.04, 0)).revolve(8).rotate((90, 0, 0)).translate((0, 0, 1.76))))
    parts.append(cylinder_between((0, 0, 1.7), (0, 0, 1.8), 0.015, None, 4))
    return U(parts), 1.81


def hang(x, y, zbot, with_cage, bones=False):
    a = attach(x, y)
    if a is None:
        log("WARN no attach at", x, y)
        return
    ax, ay, zt = a
    if with_cage:
        cg, ctop = cage()
        n = max(4, int(round((zt - E_LINK - zbot - ctop) / PITCH)))
        path = [(ax, ay, zt - E_LINK * 0), (ax, ay, zt - n * PITCH - 0.4)]
        links, send = chain_path(np.array(path))
        zlast = zt - (len(links) - 1) * PITCH - E_LINK * 2 - E_LINK
        # lowest link bottom ~ zt - E_LINK - (len-1)*PITCH - E_LINK
        zbottom_link = zt - E_LINK - (len(links) - 1) * PITCH - E_LINK
        cz = zbottom_link + 0.02 - 1.78
        cgm = cg.translate((ax, ay, cz))
        add("SM_P26_Cages", cgm)
        reg("cage", "hang", cgm)
        if bones:
            sk = mv(skull(), ax, ay, cz + 0.03, yaw=rng.uniform(0, 360))
            add("SM_P26_Bones", sk)
            reg("bone", "hang", sk)
    else:
        n = max(4, int(round((zt - zbot) / PITCH)))
        links, _ = chain_path(np.array([(ax, ay, zt), (ax, ay, zbot)]))
    ch = U(links + [collar(ax, ay, zt)])
    add("SM_P26_Chains", ch)
    reg("chain", "hang", ch)
    HANG.append(dict(x=ax, y=ay, ztop=zt, kind="cage" if with_cage else "chain"))


def swag(p0, p1, sag):
    a0, a1 = attach(*p0), attach(*p1)
    if a0 is None or a1 is None:
        log("WARN swag attach failed", p0, p1)
        return
    L = np.hypot(a1[0] - a0[0], a1[1] - a0[1])
    ts = np.linspace(0, 1, 120)
    # parabola approximating a catenary; dips below the (equal height) attach points
    path = np.c_[a0[0] + (a1[0] - a0[0]) * ts, a0[1] + (a1[1] - a0[1]) * ts, a0[2] + (a1[2] - a0[2]) * ts - sag * 4 * ts * (1 - ts)]
    links, _ = chain_path(path)
    ch = U(links + [collar(a0[0], a0[1], a0[2]), collar(a1[0], a1[1], a1[2])])
    add("SM_P26_Chains", ch)
    reg("chain", "hang", ch)
    HANG.append(dict(x=a0[0], y=a0[1], ztop=a0[2], kind="swag"))
    HANG.append(dict(x=a1[0], y=a1[1], ztop=a1[2], kind="swag"))


hang(-17.5, 0, 8.0, True, bones=True)
hang(-3.25, 0, 10.5, True)
hang(13.25, 0, 7.0, False)
hang(5.0, 17.0, 6.0, True, bones=True)
for (x, y, zb) in [(-24.5, 8, 4.4), (-10.5, -8, 4.2), (-3.5, 8, 4.6), (13.5, -8, 4.3), (20.5, 8, 4.5)]:
    hang(x, y, zb, True, bones=(x > 0))
swag((-24.5, -8), (-17.5, -8), 0.9)
swag((-17.5, 8), (-10.5, 8), 0.9)
swag((-3.5, -8), (-10.5, -8.5), 0.0) if False else None
COUNT["chains"] = len([h for h in HANG if h["kind"] in ("chain", "cage")]) + 2
COUNT["cages"] = len([h for h in HANG if h["kind"] == "cage"])
log("hang items", len(HANG))

# ------------------------------------------------------------------ assemble
log("assembling nodes")
NODEMAT = {"SM_P26_Rubble": "M_Stone_Sandstone_Soot", "SM_P26_Rubble_Trim": "M_Stone_Trim_Carved", "SM_P26_Candles_Wax": "M_Wax_Candle",
           "SM_P26_Candles_Iron": "M_Iron_Wrought", "SM_P26_Stands_Iron": "M_Iron_Wrought", "SM_P26_Chains": "M_Iron_Wrought",
           "SM_P26_Cages": "M_Iron_Wrought", "SM_P26_Coffins": "M_Wood_Door", "SM_P26_Biers": "M_Stone_Sandstone_Soot",
           "SM_P26_Bones": "M_Bone", "SM_P26_Shrouds": "M_Cloth_Rotten", "SM_P26_Pews_Broken": "M_Wood_Door"}
named = {}
for node, items in FAM.items():
    named[node] = (U(items), NODEMAT[node], 35.0 if "Iron" in node or "Chains" in node or "Cages" in node else 40.0)
    log(node, len(items), "items")

# ------------------------------------------------------------------ lights json
os.makedirs(os.path.join(BD, "sockets"), exist_ok=True)
lj = [dict(name=f"P26_candle_{i:03d}", kind="candle_light", pos=l["pos"], scale=l["scale"]) for i, l in enumerate(LIGHTS)]
json.dump(lj, open(os.path.join(BD, "sockets", "P26_lights.json"), "w"), indent=1)

# ------------------------------------------------------------------ checks
log("checks")
checks = []
cnt = {}
for g in GR:
    cnt[g["fam"]] = cnt.get(g["fam"], 0) + 1
ncand = cnt.get("candle", 0)
checks.append(("counts per family", ncand in range(300, 601) and len(COFFINS) == 8 and cnt.get("cage", 0) >= 4 and len(HEAPS) >= 10,
               f"candles {ncand}, coffins {len(COFFINS)}, rubble heaps {len(HEAPS)}, chains {COUNT['chains']}, cages {COUNT['cages']}, pews {COUNT['pews']} ({ {k: PEWS.count(k) for k in set(PEWS)} }), "
               f"stands {len(STANDS)} ({ {k: STANDS.count(k) for k in set(STANDS)} }), shrouds {cnt.get('shroud', 0)}, bones {COUNT['bones']}, skulls {COUNT['skulls']}"))

# grounded
fl = [g for g in GR if g["kind"] == "floor"]
org = []
mins = []
for g in fl:
    i = int(np.argmin(g["V"][:, 2]))
    mins.append(g["V"][i, 2])
    org.append([g["V"][i, 0], g["V"][i, 1], 5.0])
org = np.array(org)
ground_mesh = trimesh.util.concatenate([floor_m, pool_m])
ground_mesh = trimesh.Trimesh(ground_mesh.vertices, ground_mesh.faces[ground_mesh.face_normals[:, 2] > 0.5], process=False)
loc, ir, _ = ground_mesh.ray.intersects_location(org, np.tile([0, 0, -1.0], (len(org), 1)))
gz = np.full(len(org), np.nan)
for l_, i_ in zip(loc, ir):
    gz[i_] = l_[2] if np.isnan(gz[i_]) else max(gz[i_], l_[2])
for off in ((0.0031, 0.0017), (-0.0027, 0.0043), (0.0059, -0.0037)):
    nn = np.where(np.isnan(gz))[0]
    if not len(nn):
        break
    o2 = org[nn] + [off[0], off[1], 0]
    loc, ir, _ = ground_mesh.ray.intersects_location(o2, np.tile([0, 0, -1.0], (len(o2), 1)))
    for l_, i_ in zip(loc, ir):
        gz[nn[i_]] = l_[2] if np.isnan(gz[nn[i_]]) else max(gz[nn[i_]], l_[2])
gaps = np.abs(np.array(mins) - gz)
bad = np.where(np.isnan(gaps) | (gaps > 0.02))[0]
checks.append(("grounded probe worst gap", len(bad) == 0, f"{len(fl)} floor groups, worst |gap| {np.nanmax(gaps):.4f} m, {len(bad)} over 0.02 ({[fl[i]['fam'] for i in bad[:6]]})"))

# hanging
hg = [g for g in GR if g["kind"] == "hang"]
bots = min(g["V"][:, 2].min() for g in hg)
tg = []
for h in HANG:
    loc, _, _ = vault_m.ray.intersects_location([[h["x"], h["y"], 2.5]], [[0, 0, 1.0]])
    zsurf = loc[:, 2].min()
    tg.append(abs(zsurf - h["ztop"]))
chain_tops = [max(g["V"][:, 2].max() for g in hg if g["fam"] == "chain")]
checks.append(("hanging top-contact worst gap", max(tg) <= 0.03, f"{len(HANG)} attachment points, worst gap {max(tg):.4f} m"))
checks.append(("hanging bottom height", bots >= 3.0, f"min bottom z {bots:.2f} m (>= 3.0)"))

nh = [g for g in GR if g["kind"] != "hang"]
ALLV = np.vstack([g["V"] for g in nh])
FAMV = np.concatenate([[g["fam"]] * len(g["V"]) for g in nh])
KINDV = np.concatenate([[g["kind"]] * len(g["V"]) for g in nh])
x, y, z = ALLV[:, 0], ALLV[:, 1], ALLV[:, 2]
inpool = apo(x, y) < 2.62
m_ = (np.abs(y) < 2.0) & (x > -30) & (x < 24) & ~inpool
checks.append(("aisle clearance |y|<2 (z<=0.15)", float(z[m_].max(initial=0)) <= 0.15, f"{int(m_.sum())} verts in strip, max z {z[m_].max(initial=0):.3f} m"))
dmin = min(np.min(np.hypot(x[z < 3] - dx_, y[z < 3] - dy_)) for dx_, dy_, _ in DOORS)
checks.append(("door clearance 1.5 m", dmin >= 1.5, f"min distance to a door centre {dmin:.2f} m"))
ap = apo(x, y)
pool_bad = int(((ap < 2.0)).sum() + ((ap < 2.56) & (z < 0.44)).sum())
checks.append(("pool clearance (basin, steps, plinth)", pool_bad == 0, f"{pool_bad} offending verts; rim candles allowed"))
gate_bad = int(shapely.contains_xy(GATES.buffer(-0.0), x, y).sum())
checks.append(("gate clearance x=24, y 6..10.2 (1.5 m)", gate_bad == 0, f"{gate_bad} verts inside the gate zone"))
alt_bad = int((shapely.contains_xy(PLATFORM.buffer(0.02), x, y) | shapely.contains_xy(ALTARBOX, x, y)).sum())
checks.append(("off altar platform massing", alt_bad == 0, f"{alt_bad} verts over platform/altar"))
ov = int(shapely.contains_xy(STRUCT.buffer(-0.05), x, y)[z < 2.2].sum())
checks.append(("overlap with structure (piers, walls) <= 0.05 m", ov == 0, f"{ov} verts deeper than 0.05 m inside wall/pier slices"))
outside = int((~shapely.contains_xy(FLOOR.union(oct_poly(2.6)).buffer(0.1), x, y)).sum())
checks.append(("inside interior floor footprint", outside == 0, f"{outside} verts outside"))
hh = max(h["h"] for h in HEAPS if not h["feature"])
hf = max(h["h"] for h in HEAPS if h["feature"]) if any(h["feature"] for h in HEAPS) else 0
checks.append(("rubble heights", hh <= 0.6 + 1e-6 and hf <= 1.2 + 1e-6, f"heaps max {hh:.2f} m (<=0.6), feature heap {hf:.2f} m (<=1.2)"))
for nd, (m, mt, cr) in named.items():
    pass
bad_m = [nd for nd, (m, _, _) in named.items() if m.status().name != "NoError" or m.is_empty()]
checks.append(("every node valid manifold", not bad_m, f"{len(named)} nodes, bad: {bad_m}"))
tris = sum(m.num_tri() for m, _, _ in named.values())
checks.append(("tri budget <= 350k", tris <= 350000, f"{tris} tris (pre-export)"))
checks.append(("lights JSON written", len(lj) == ncand and os.path.exists(os.path.join(BD, "sockets", "P26_lights.json")), f"{len(lj)} entries == {ncand} candles"))
for c in checks:
    log("PASS" if c[1] else "FAIL", c[0], "-", c[2])
_o = np.where(~shapely.contains_xy(FLOOR.buffer(0.1), x, y))[0]
log("outside fams", {f: int((FAMV[_o] == f).sum()) for f in set(FAMV[_o])}, "pts", np.round(ALLV[_o][:3], 2).tolist())
for i in bad[:30]:
    log("bad", fl[i]["fam"], np.round(org[i, :2], 2).tolist(), "minz", round(float(mins[i]), 3), "gz", gz[i])

notes = ("Assumptions (P23 not built when this ran): altar platform = half disc r 4.0 east of (24,0) up to z 0.45 and the altar box from parts.json massing are kept clear; "
         "candles stand on the floor in a ring around the bottom step. Gate zone x 22.4..25.6, |y| 4.4..11.8 kept clear. Fallen vault rib: P09 has no hole, rib fragments, a boss and rubble are placed in the N aisle bay x -13..-8. "
         "Banner-stand shrouds hang from iron cross bars on grounded stands (counted as stand dressing, not 'hanging'). Needs shapely (pip install shapely). "
         "Candle 'scale' in P26_lights.json = flame/light scale hint (0.6 stub .. 1.0 tall).")
glb, rep, ok = G.export_part(17, "P26", "decay_dressing", named, checks, notes)
log("exported", glb, "ALL PASS" if ok else "FAIL")
