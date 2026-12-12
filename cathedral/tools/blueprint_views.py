"""Blueprint checker + orthographic massing views for parts.json.

No mesh output: this turns the massing primitives in parts.json into convex solids,
runs the spatial sanity checks (bounding boxes, attachments, pool clearance, roof
pitch rule) and draws SVG views (plan, south and west elevations, SW axonometric,
pool detail).

    python3 tools/blueprint_views.py            # from cathedral/
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "refs")
EPS = 1e-6

# ----------------------------------------------------------------- geometry

def reg_poly(cx, cy, sides, af, rot_deg):
    if af <= 0:
        return [(cx, cy)] * sides
    r = (af / 2.0) / math.cos(math.pi / sides)
    return [(cx + r * math.cos(math.radians(rot_deg + 360.0 * k / sides)),
             cy + r * math.sin(math.radians(rot_deg + 360.0 * k / sides))) for k in range(sides)]


def loft(bottom, top, z0, z1):
    """Solid between a bottom polygon at z0 and a top polygon at z1 (same vertex count)."""
    n = len(bottom)
    v = [(x, y, z0) for x, y in bottom] + [(x, y, z1) for x, y in top]
    faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    return v, faces


def box(mn, mx):
    b = [(mn[0], mn[1]), (mx[0], mn[1]), (mx[0], mx[1]), (mn[0], mx[1])]
    return loft(b, b, mn[2], mx[2])


def polar(c, r, a_deg):
    return (c[0] + r * math.cos(math.radians(a_deg)), c[1] + r * math.sin(math.radians(a_deg)))


def solids_for(m):
    """Yield (vertices, faces) for one massing primitive."""
    t = m["type"]
    if t == "box":
        yield box(m["min"], m["max"])
    elif t == "prism":
        for cx, cy in m["centers"]:
            p = reg_poly(cx, cy, m["sides"], m["across_flats"], m.get("rot_deg", 0))
            if m.get("inner_af"):  # hollow ring: one convex segment per side
                q = reg_poly(cx, cy, m["sides"], m["inner_af"], m.get("rot_deg", 0))
                for i in range(m["sides"]):
                    j = (i + 1) % m["sides"]
                    seg = [q[i], p[i], p[j], q[j]]
                    yield loft(seg, seg, *m["z"])
            else:
                yield loft(p, p, *m["z"])
    elif t == "spire":
        for cx, cy in m["centers"]:
            yield loft(reg_poly(cx, cy, m["sides"], m["base_af"], m.get("rot_deg", 0)),
                       reg_poly(cx, cy, m["sides"], m["top_af"], m.get("rot_deg", 0)), *m["z"])
    elif t == "gable":
        (x0, y0), (x1, y1) = m["min"], m["max"]
        e, r = m["eave_z"], m["ridge_z"]
        if m["ridge_axis"] == "x":
            ym = (y0 + y1) / 2
            v = [(x0, y0, e), (x1, y0, e), (x1, y1, e), (x0, y1, e), (x0, ym, r), (x1, ym, r)]
        else:
            xm = (x0 + x1) / 2
            v = [(x0, y0, e), (x1, y0, e), (x1, y1, e), (x0, y1, e), (xm, y0, r), (xm, y1, r)]
        if m["ridge_axis"] == "x":
            faces = [[3, 2, 1, 0], [0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5]]
        else:
            faces = [[3, 2, 1, 0], [1, 2, 5, 4], [3, 0, 4, 5], [0, 1, 4], [2, 3, 5]]
        yield v, faces
    elif t == "shed":
        (x0, y0), (x1, y1) = m["min"], m["max"]
        zl, zh = m["z_low"], m["z_high"]
        b = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        hz = {"+y": [zh, zh, zl, zl], "-y": [zl, zl, zh, zh], "+x": [zh, zl, zl, zh], "-x": [zl, zh, zh, zl]}[m["low_side"]]
        v = [(x, y, zl) for x, y in b] + [(x, y, z) for (x, y), z in zip(b, hz)]
        yield v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    elif t == "ring_poly":
        c, A = m["center"], m["angles_deg"]
        z0, z1 = m["z"]
        for a, b_ in zip(A, A[1:]):
            if m["r_in"] <= 0:
                poly = [tuple(c), polar(c, m["r_out"], a), polar(c, m["r_out"], b_)]
            else:
                poly = [polar(c, m["r_in"], a), polar(c, m["r_out"], a), polar(c, m["r_out"], b_), polar(c, m["r_in"], b_)]
            top = [tuple(c)] * len(poly) if m.get("taper_to_center") else poly
            yield loft(poly, top, z0, z1)
    elif t == "chapel":
        c, w, r0, r1 = m["center"], m["width"], m["r0"], m["r1"]
        s = w * math.tan(math.pi / 8)
        uc = r1 - w / 2
        local = [(r0, -w / 2), (uc + s / 2, -w / 2), (r1, -s / 2), (r1, s / 2), (uc + s / 2, w / 2), (r0, w / 2)]
        for a in m["angles_deg"]:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            poly = [(c[0] + u * ca - v * sa, c[1] + u * sa + v * ca) for u, v in local]
            yield loft(poly, poly, *m["z"])
    elif t == "radial_box":
        c, w = m["center"], m["width"]
        for a in m["angles_deg"]:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            poly = [(c[0] + u * ca - v * sa, c[1] + u * sa + v * ca)
                    for u, v in [(m["r0"], -w / 2), (m["r1"], -w / 2), (m["r1"], w / 2), (m["r0"], w / 2)]]
            yield loft(poly, poly, *m["z"])
    elif t == "radial_spire":
        for a in m["angles_deg"]:
            cx, cy = polar(m["center"], m["r"], a)
            yield from solids_for({"type": "spire", "sides": m["sides"], "rot_deg": 22.5, "base_af": m["base_af"],
                                   "top_af": m["top_af"], "z": m["z"], "centers": [[cx, cy]]})
    elif t == "strut":
        p0, p1, w, dpt = m["p0"], m["p1"], m["width"] / 2, m["depth"] / 2
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1.0
        px, py = -dy / L * w, dx / L * w  # horizontal perpendicular
        v = []
        for p in (p0, p1):
            v += [(p[0] - px, p[1] - py, p[2] - dpt), (p[0] + px, p[1] + py, p[2] - dpt),
                  (p[0] + px, p[1] + py, p[2] + dpt), (p[0] - px, p[1] - py, p[2] + dpt)]
        yield v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
    else:
        raise ValueError(f"unknown massing type {t}")


def radial_flyers(spec):
    c = spec["center"]
    for a in spec["angles_deg"]:
        x0, y0 = polar(c, spec["r0"], a)
        x1, y1 = polar(c, spec["r1"], a)
        yield {"type": "strut", "p0": [x0, y0, spec["z0"]], "p1": [x1, y1, spec["z1"]], "width": 0.7, "depth": 1.1,
               "role": "radial apse flyer"}


def build(parts):
    """-> list of dict(part, role, v, f)"""
    out = []
    for p in parts:
        prims = list(p.get("massing", []))
        if "radial_apse_flyers" in p:
            prims += list(radial_flyers(p["radial_apse_flyers"]))
        for m in prims:
            for v, f in solids_for(m):
                out.append({"part": p["id"], "role": m.get("role", ""), "v": v, "f": f})
                if p.get("mirror_y"):
                    vm = [(x, -y, z) for x, y, z in v]
                    out.append({"part": p["id"], "role": m.get("role", "") + " (mirror)", "v": vm,
                                "f": [list(reversed(face)) for face in f]})
    return out

# ------------------------------------------------------------------- checks

def bbox(vs):
    xs, ys, zs = zip(*vs)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def solid_bearing(s, c):
    """Plan bearing (deg) of a solid's vertex centroid around center c."""
    n = len(s["v"])
    return math.degrees(math.atan2(sum(v[1] for v in s["v"]) / n - c[1], sum(v[0] for v in s["v"]) / n - c[0]))


def angle_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def separation(a, b):
    """Signed bbox separation: >0 gap, 0 touching, <0 overlap depth (smallest axis)."""
    (amn, amx), (bmn, bmx) = a, b
    seps = [max(bmn[i] - amx[i], amn[i] - bmx[i]) for i in range(3)]
    return max(seps)


def run_checks(data, solids):
    lines, ok = [], True
    parts = {p["id"]: p for p in data["parts"]}
    sb = [dict(s, bb=bbox(s["v"])) for s in solids]

    lines.append("## Part bounding boxes (m, mirrored copies included)\n")
    lines.append("| id | name | step | min (x, y, z) | max (x, y, z) | size (w, d, h) |")
    lines.append("|---|---|---|---|---|---|")
    allv = []
    for pid, p in parts.items():
        vs = [v for s in solids if s["part"] == pid for v in s["v"]]
        if not vs:
            continue
        allv += vs
        mn, mx = bbox(vs)
        f = lambda t: ", ".join(f"{c:.2f}" for c in t)
        size = tuple(mx[i] - mn[i] for i in range(3))
        lines.append(f"| {pid} | {p['name']} | {p['build_step']} | {f(mn)} | {f(mx)} | {f(size)} |")
    gmn, gmx = bbox(allv)
    decl = data["meta"]["global_bbox"]
    g_ok = all(abs(gmn[i] - decl["min"][i]) < 0.05 and abs(gmx[i] - decl["max"][i]) < 0.05 for i in range(3))
    ok &= g_ok
    lines.append(f"\n**Global bbox** computed min {tuple(round(c, 2) for c in gmn)} max {tuple(round(c, 2) for c in gmx)}"
                 f" vs declared {decl['min']} / {decl['max']}: {'PASS' if g_ok else 'FAIL'}")
    cx, cy = (gmn[0] + gmx[0]) / 2, (gmn[1] + gmx[1]) / 2
    c_ok = abs(cx) < 0.05 and abs(cy) < 0.05
    ok &= c_ok
    lines.append(f"\n**Origin at footprint bbox center**: center = ({cx:.2f}, {cy:.2f}) {'PASS' if c_ok else 'FAIL'}")

    lines.append("\n## Attachments (closest solid pair, signed bbox separation)\n")
    lines.append("| a | b | expect | measured | result | note |")
    lines.append("|---|---|---|---|---|---|")
    def rot_bb(vs, c, a):
        ca, sa = math.cos(math.radians(-a)), math.sin(math.radians(-a))
        return bbox([((x - c[0]) * ca - (y - c[1]) * sa, (x - c[0]) * sa + (y - c[1]) * ca, z) for x, y, z in vs])

    for at in data["attachments"]:
        A = [s for s in sb if s["part"] == at["a"] and at.get("a_role", "") in s["role"]]
        B = [s for s in sb if s["part"] == at["b"] and at.get("b_role", "") in s["role"]]
        if "frame" in at:  # radial parts: measure in each rotated local frame, only solids lying on that ray
            fr = at["frame"]
            on_ray = lambda s_, a: angle_diff(solid_bearing(s_, fr["center"]), a) < 2.0
            best = min(separation(rot_bb(x["v"], fr["center"], a), rot_bb(y["v"], fr["center"], a))
                       for a in fr["angles_deg"] for x in A if on_ray(x, a) for y in B if on_ray(y, a))
        else:
            best = min(separation(x["bb"], y["bb"]) for x in A for y in B)
        e = at["expect"]
        if e == "touch":
            res = abs(best) <= 0.01
        elif e == "embed":
            res = best < -0.01
        elif e.startswith("gap>="):
            res = best >= float(e[5:]) - 1e-9
        else:
            res = False
        ok &= res
        lines.append(f"| {at['a']} | {at['b']} | {e} | {best:+.3f} m | {'PASS' if res else 'FAIL'} | {at['note']} |")

    # Vault extrados vs roof underside (vault boxes are intrados crowns, +0.3 shell)
    lines.append("\n## Pool and human-scale checks\n")
    pool = parts["P25"]["dims"]
    cxp, cyp = parts["P25"]["center"]
    inner_half = pool["rim_inner_across_flats"] / 2
    diag = inner_half * math.sqrt(2)  # |dx|+|dy| <= af/2*sqrt2 for a regular octagon with axis-facing flats

    def in_oct(x, y):
        dx, dy = abs(x - cxp), abs(y - cyp)
        return dx <= inner_half + EPS and dy <= inner_half + EPS and dx + dy <= diag + EPS

    for chk in data["clearance_checks"]:
        if chk["id"] == "human_in_pool_standing":
            fx, fy, fz = chk["feet_at"]
            r, h = chk["capsule"]["radius"], chk["capsule"]["height"]
            depth = pool["water_surface_z"] - fz
            inside = all(in_oct(fx + r * math.cos(a), fy + r * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)])
            res = inside and 1.1 <= depth <= 1.4 and fz + h > pool["rim_top_z"]
            ok &= res
            lines.append(f"- Standing adult (capsule r {r}, h {h}) at {chk['feet_at']}: water {depth:.2f} m above feet "
                         f"(chest), head top z {fz + h:.2f} > rim {pool['rim_top_z']}; footprint inside basin: {inside} → {'PASS' if res else 'FAIL'}")
        elif chk["id"] == "human_in_pool_lying":
            (x0, x1), (y0, y1) = chk["rect_on_floor"]["x"], chk["rect_on_floor"]["y"]
            corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            inside = all(in_oct(x, y) for x, y in corners)
            steps_end = max(s["x"][1] for s in pool["steps"])
            ledge_start = cxp + inner_half - pool["seat_ledge"]["depth"]
            clear = x0 >= steps_end - EPS and x1 <= ledge_start + EPS
            res = inside and clear
            ok &= res
            lines.append(f"- Lying/floating adult footprint {x1 - x0:.2f} × {y1 - y0:.2f} m on basin floor: inside octagon {inside}, "
                         f"clear of steps (end x {steps_end}) and ledge (start x {ledge_start:.2f}) {clear} → {'PASS' if res else 'FAIL'}")
        elif chk["id"] == "pier_to_pool_walkway":
            A = [s for s in sb if s["part"] == "P07"]
            B = [s for s in sb if s["part"] == "P25"]
            best = min(separation(x["bb"], y["bb"]) for x in A for y in B)
            res = best >= 1.0
            ok &= res
            lines.append(f"- Crossing pier ↔ pool rim walkway: ≥ {best:.2f} m (bbox lower bound) → {'PASS' if res else 'FAIL'}")
    clear_floor_x = (pool["rim_inner_across_flats"] - (max(s['x'][1] for s in pool['steps']) - (cxp - inner_half)) - pool["seat_ledge"]["depth"])
    lines.append(f"- Clear basin floor along X between steps and ledge: {clear_floor_x:.2f} m; across Y at center: {2 * inner_half:.2f} m")
    lines.append(f"- Step rises from floor/rim: rim {pool['rim_top_z']} m above floor, then "
                 + ", ".join(f"{a - b:.2f}" for a, b in zip([s['top_z'] for s in pool['steps']], [s['top_z'] for s in pool['steps']][1:] + [pool['basin_floor_z']])) + " m")

    lines.append("\n## Roof pitch rule (60°)\n")
    t60 = math.tan(math.radians(data["meta"]["roof_pitch_deg"]))
    for m in parts["P21"]["massing"]:
        if m["type"] != "gable":
            continue
        (x0, y0), (x1, y1) = m["min"], m["max"]
        half = (y1 - y0) / 2 if m["ridge_axis"] == "x" else (x1 - x0) / 2
        want = m["eave_z"] + half * t60
        res = abs(want - m["ridge_z"]) < 0.02
        ok &= res
        lines.append(f"- {m['role']}: half-span {half:.2f}, eave {m['eave_z']} → ridge {want:.2f} (declared {m['ridge_z']}) {'PASS' if res else 'FAIL'}")
    lines.append(f"\n**Overall: {'ALL CHECKS PASS' if ok else 'SOME CHECKS FAIL'}**")
    return ok, "\n".join(lines)

# ------------------------------------------------------------------ drawing

PALETTE = {
    "P01": "#8d877c", "P25": "#3f7f8f", "P06": "#b9a98e", "P07": "#a8946f", "P08": "#c9bda5",
    "P11": "#bfb39b", "P15": "#c4b59a", "P16": "#d2c4a6", "P20": "#b8aa90", "P09": "#e2d8c4",
    "P02": "#9e927c", "P05": "#cbbd9e", "P03": "#8f8471", "P04": "#7d7262", "P13": "#a99c84",
    "P14": "#b3a68d", "P21": "#5b6670", "P18": "#4d5862", "P22": "#7aa0c4", "P23": "#7b5a40",
}
WATER = "#2f8fb0"


def shade(hexcol, k):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    k = max(0.25, min(1.15, k))
    return "#%02x%02x%02x" % tuple(min(255, int(c * k)) for c in (r, g, b))


def normal(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % len(pts)]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / L, ny / L, nz / L


def project_faces(solids, proj, view_dir, light=(-0.4, -0.6, 0.7), filt=None, cull=True):
    """proj(x,y,z)->(u,v,depth); larger depth = farther. Returns faces sorted far→near."""
    Ll = math.sqrt(sum(c * c for c in light))
    light = tuple(c / Ll for c in light)
    faces = []
    for s in solids:
        if filt and not filt(s):
            continue
        col = WATER if "water" in s["role"] else PALETTE.get(s["part"], "#999999")
        for f in s["f"]:
            pts = [s["v"][i] for i in f]
            n = normal(pts)
            facing = -(n[0] * view_dir[0] + n[1] * view_dir[1] + n[2] * view_dir[2])
            if cull and facing <= 1e-9:
                continue
            uvd = [proj(*p) for p in pts]
            depth = sum(d for _, _, d in uvd) / len(uvd)
            lam = 0.55 + 0.5 * max(0.0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])
            faces.append((depth, [(u, v) for u, v, _ in uvd], shade(col, lam), s["part"]))
    faces.sort(key=lambda t: -t[0])
    return faces


def svg_view(faces, title, scale, grid=None, labels=None, extra="", pad=60, flip_v=True, stroke=0.6, axes_note="", min_w=0):
    us = [u for f in faces for u, _ in f[1]]
    vs = [v for f in faces for _, v in f[1]]
    umin, umax, vmin, vmax = min(us), max(us), min(vs), max(vs)
    W = (umax - umin) * scale + 2 * pad
    W = max(W, min_w)
    H = (vmax - vmin) * scale + 2 * pad + 70
    X = lambda u: pad + (u - umin) * scale
    Y = (lambda v: pad + 70 + (vmax - v) * scale) if flip_v else (lambda v: pad + 70 + (v - vmin) * scale)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" font-family="Helvetica,Arial,sans-serif">',
         f'<rect width="100%" height="100%" fill="#f6f3ec"/>',
         f'<text x="{pad}" y="34" font-size="20" font-weight="bold" fill="#222">{title}</text>',
         f'<text x="{pad}" y="56" font-size="13" fill="#555">{axes_note}</text>']
    if grid:
        step, ulab, vlab = grid
        u0 = math.floor(umin / step) * step
        while u0 <= umax + EPS:
            o.append(f'<line x1="{X(u0):.1f}" y1="{Y(vmin):.1f}" x2="{X(u0):.1f}" y2="{Y(vmax):.1f}" stroke="#d9d2c3" stroke-width="{1.2 if abs(u0) < EPS else 0.5}"/>')
            o.append(f'<text x="{X(u0):.1f}" y="{Y(vmin) + 14 if flip_v else Y(vmax) + 14:.1f}" font-size="9" text-anchor="middle" fill="#888">{u0:g}</text>')
            u0 += step
        v0 = math.floor(vmin / step) * step
        while v0 <= vmax + EPS:
            o.append(f'<line x1="{X(umin):.1f}" y1="{Y(v0):.1f}" x2="{X(umax):.1f}" y2="{Y(v0):.1f}" stroke="#d9d2c3" stroke-width="{1.2 if abs(v0) < EPS else 0.5}"/>')
            o.append(f'<text x="{X(umin) - 6:.1f}" y="{Y(v0) + 3:.1f}" font-size="9" text-anchor="end" fill="#888">{v0:g}</text>')
            v0 += step
        o.append(f'<text x="{X(umax):.1f}" y="{H - 8:.1f}" font-size="11" text-anchor="end" fill="#666">{ulab} (m)</text>')
        o.append(f'<text x="8" y="{pad + 60:.1f}" font-size="11" fill="#666">{vlab} (m)</text>')
    for _, pts, col, _ in faces:
        d = " ".join(f"{X(u):.1f},{Y(v):.1f}" for u, v in pts)
        o.append(f'<polygon points="{d}" fill="{col}" stroke="#2a2622" stroke-width="{stroke}" stroke-linejoin="round"/>')
    if labels:
        for u, v, txt in labels:
            o.append(f'<text x="{X(u):.1f}" y="{Y(v):.1f}" font-size="11" font-weight="bold" text-anchor="middle" fill="#7a1010" stroke="#f6f3ec" stroke-width="3" paint-order="stroke">{txt}</text>')
    if extra:
        o.append(extra(X, Y))
    o.append("</svg>")
    return "\n".join(o)


def write(name, s):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(s)


def main():
    data = json.load(open(os.path.join(ROOT, "parts.json")))
    solids = build(data["parts"])
    ok, report = run_checks(data, solids)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "checks.md"), "w") as fh:
        fh.write("# Blueprint sanity checks (generated by tools/blueprint_views.py)\n\n" + report + "\n")
    print(report)

    # label positions: plan centroid of each part's first solid (non-mirrored)
    plan_labels, seen = [], set()
    for s in solids:
        if s["part"] in seen or "mirror" in s["role"]:
            continue
        seen.add(s["part"])
        xs, ys, _ = zip(*s["v"])
        plan_labels.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, s["part"]))

    # TOP / PLAN: look down -Z. u = x, v = y. Depth = -z (higher is nearer).
    f = project_faces(solids, lambda x, y, z: (x, y, -z), (0, 0, -1))
    write("blueprint_plan_top.svg", svg_view(f, "PLAN (top view) — massing from parts.json", 9, grid=(5, "X east", "Y north"),
                                             labels=plan_labels, axes_note="X → east (altar), Y ↑ north, origin = bbox bottom-center"))

    # SOUTH ELEVATION: viewer at -Y looking +Y. u = x, v = z, depth = y.
    f = project_faces(solids, lambda x, y, z: (x, z, y), (0, 1, 0))
    write("blueprint_elev_south.svg", svg_view(f, "SOUTH ELEVATION (looking north)", 9, grid=(5, "X east", "Z up"),
                                               axes_note="west façade at left, apse at right"))

    # WEST ELEVATION: viewer at -X looking +X. u = -y (north on the left), v = z, depth = x.
    f = project_faces(solids, lambda x, y, z: (-y, z, x), (1, 0, 0))
    write("blueprint_elev_west.svg", svg_view(f, "WEST ELEVATION (main façade, looking east)", 11, grid=(5, "−Y (north at left)", "Z up"),
                                              axes_note="twin towers 77 m, ridge 37.26 m"))

    # LONGITUDINAL SECTION at y = 0 (cut away y < 0): looking north.
    f = project_faces(solids, lambda x, y, z: (x, z, y), (0, 1, 0),
                      filt=lambda s: min(v[1] for v in s["v"]) >= -0.01 or s["part"] in ("P25",))
    write("blueprint_section_long.svg", svg_view(f, "LONGITUDINAL SECTION (south half removed) — interior volumes", 9,
                                                 grid=(5, "X east", "Z up"), axes_note="pool at crossing, x = 5"))

    # SW AXONOMETRIC: camera dir d = normalize(1, 1, -0.75)
    d = (1, 1, -0.75)
    L = math.sqrt(sum(c * c for c in d))
    d = tuple(c / L for c in d)
    ux = (1 / math.sqrt(2), -1 / math.sqrt(2), 0)
    vy = (d[1] * ux[2] - d[2] * ux[1], d[2] * ux[0] - d[0] * ux[2], d[0] * ux[1] - d[1] * ux[0])  # d × u
    vy = tuple(-c for c in vy) if vy[2] < 0 else vy
    proj = lambda x, y, z: (x * ux[0] + y * ux[1] + z * ux[2], x * vy[0] + y * vy[1] + z * vy[2], x * d[0] + y * d[1] + z * d[2])
    f = project_faces(solids, proj, d)
    write("blueprint_axo_sw.svg", svg_view(f, "AXONOMETRIC from south-west (massing only)", 8, axes_note="no tracery/ornament yet"))

    # POOL DETAIL: plan + section through y=0
    pool_parts = lambda s: s["part"] in ("P25", "P07") and "water" not in s["role"]
    f = project_faces(solids, lambda x, y, z: (x, y, -z), (0, 0, -1), filt=pool_parts)
    write("blueprint_pool_plan.svg", svg_view(f, "POOL DETAIL — plan (with crossing piers)", 60, grid=(1, "X", "Y"),
                                              axes_note="water hidden to show steps (west/nave side, x 3.0-4.2) and seat ledge (east, x 6.6-7.0); rim af 5.0, basin af 4.0", stroke=1))
    f = project_faces(solids, lambda x, y, z: (x, z, y), (0, 1, 0),
                      filt=lambda s: s["part"] == "P25" and min(v[1] for v in s["v"]) >= -0.85 and "water" not in s["role"], cull=False)
    # human figure + water line overlay (section)
    pool = data["parts"][0]["dims"]
    sc = 70

    def extra(X, Y):
        return (f'<line x1="{X(3.0):.1f}" y1="{Y(0.25):.1f}" x2="{X(7.0):.1f}" y2="{Y(0.25):.1f}" stroke="#1f7fa8" stroke-width="3" stroke-dasharray="8 4"/>'
                f'<text x="{X(7.05):.1f}" y="{Y(0.25) + 4:.1f}" font-size="12" fill="#1f7fa8">water z +0.25</text>'
                f'<rect x="{X(5.15):.1f}" y="{Y(0.8):.1f}" width="{0.5 * sc:.1f}" height="{1.8 * sc:.1f}" rx="14" fill="none" stroke="#b01010" stroke-width="2.5"/>'
                f'<text x="{X(5.75):.1f}" y="{Y(0.6):.1f}" font-size="12" fill="#b01010">1.80 m adult, feet z −1.0</text>'
                f'<line x1="{X(2.4):.1f}" y1="{Y(0.0):.1f}" x2="{X(7.6):.1f}" y2="{Y(0.0):.1f}" stroke="#555" stroke-width="1"/>'
                f'<text x="{X(2.4):.1f}" y="{Y(0.05):.1f}" font-size="11" fill="#555">floor z 0</text>')

    write("blueprint_pool_section.svg", svg_view(f, "POOL DETAIL — section at y = 0 (looking north)", sc, grid=(0.5, "X", "Z"),
                                                 extra=extra, stroke=1, min_w=760,
                                                 axes_note="rim top +0.45 · water +0.25 · basin floor −1.0 · water depth 1.25 m · steps 0.0/−0.35/−0.70"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
