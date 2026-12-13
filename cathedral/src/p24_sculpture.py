"""Step 17 - P24 procedural sculpture stand-ins (gargoyle, chimera, saint, angel, corbel) on every socket.

Run from cathedral/:  python3 src/p24_sculpture.py
Masters are built once per (kind, variant, mirror, damage) in unit space, then instanced per socket
(scaled to socket scale, yawed to the facing vector, fitted to the host surface by ray probes, and
given an embedded mounting spigot). One exported node per socket: SM_P24_<kind>_<socket name>.
"""
import glob
import json
import math
import os
import re
import sys
import zlib

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import ROOT, to_trimesh, union  # noqa: E402
import gothic  # noqa: E402
from manifold3d import Manifold  # noqa: E402
from p24_figs import gargoyle, chimera, saint, angel, corbel  # noqa: E402
from p24_kit import cube  # noqa: E402
import p24_kit as K  # noqa: E402

BUILD = {"gargoyle": gargoyle, "chimera": chimera, "saint": saint, "angel": angel, "corbel": corbel}
NVAR = {"gargoyle": 4, "chimera": 4, "saint": 4, "angel": 2, "corbel": 4}
DMG = {"gargoyle": ["head", "wing"], "chimera": ["head", "wing"], "saint": ["head", "arm"], "angel": ["wing", "head"],
       "corbel": ["face"]}
LATERAL = {"saint": 0.82, "angel": 0.9}          # gaunt: squeeze statue width (y) a little
CHIPS = {"gargoyle": 4, "chimera": 4, "saint": 5, "angel": 5, "corbel": 3}


def san(s):
    return re.sub(r"[^A-Za-z0-9_]", "_", s.replace("-", "m").replace(".", "p").replace("+", "P"))


def load_sockets():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "builds", "sockets", "*.json"))):
        pid = os.path.basename(f)[:-5]
        d = json.load(open(f))
        if isinstance(d, dict):
            d = d["sockets"]
        for s in d:
            if s.get("kind") not in BUILD:   # other parts' socket kinds (e.g. lights) are not statues
                continue
            s = dict(s); s["host"] = pid
            out.append(s)
    return out


def load_mesh(pattern, only=None):
    ms = []
    for f in sorted(glob.glob(os.path.join(ROOT, "builds", pattern))):
        sc = trimesh.load(f)
        for name, g in sc.geometry.items():
            if only and only not in name:
                continue
            for t in sc.graph.nodes_geometry:
                nm, gn = sc.graph[t]
                if gn == name:
                    gg = g.copy(); gg.apply_transform(nm)
                    v = gg.vertices.copy(); gg.vertices = np.c_[v[:, 0], -v[:, 2], v[:, 1]]   # glTF Y-up -> Z-up
                    ms.append(gg)
    return trimesh.util.concatenate(ms) if ms else None


# ------------------------------------------------------------------ masters
_masters = {}


def master(kind, var, mirror, dmg):
    key = (kind, var, mirror, dmg)
    if key not in _masters:
        K.SEGF[0] = 0.55 if kind in ("gargoyle", "chimera") else 0.8
        m = BUILD[kind](var, dmg)
        if kind == "chimera":
            m = m.translate((-0.28, 0, 0))
        if mirror:
            m = m.mirror((0, 1, 0))
        if kind in LATERAL:
            m = m.scale((1, LATERAL[kind], 1))
        seed = zlib.crc32(repr(key).encode())
        m = gothic.chip(m, seed=seed % 10000, count=CHIPS[kind], size=(0.015, 0.05), keep_above=0.03)
        _masters[key] = m
    return _masters[key]


# ------------------------------------------------------------------ fitting
class Fit:
    pass


def _line_hits(host, origins, d, normal_test, reach=0.6):
    """For each origin, rays along +d and -d; among hit faces satisfying normal_test, the signed distance
    (along d) of the one nearest to the origin within reach, else None."""
    d = np.asarray(d, float)
    O = np.asarray(origins, float)
    res = [None] * len(O)
    for sgn in (1.0, -1.0):
        loc, ri, ti = host.ray.intersects_location(O, np.tile(sgn * d, (len(O), 1)), multiple_hits=True)
        for p, i, t in zip(loc, ri, ti):
            x = float(np.dot(p - O[i], d))
            if abs(x) > reach or not normal_test(host.face_normals[t]):
                continue
            if res[i] is None or abs(x) < abs(res[i]):
                res[i] = x
    return res


def surface_along(host, pos, f, lat, ys, zs, reach=0.6, **kw):
    """Outward-facing host surface offsets along f (relative to pos) at footprint samples (y, z)."""
    left = np.array([-f[1], f[0], 0.0])
    org = [pos + left * y + np.array([0, 0, 1.0]) * z for y in ys for z in zs]
    hits = _line_hits(host, org, f, lambda n: np.dot(n, f) > 0.3, reach)
    xs = [h for h in hits if h is not None]
    if not xs and reach < 2.5:
        return surface_along(host, pos, f, lat, ys, zs, reach=reach + 1.0)
    return xs


def surface_below(host, pos, f, ys, xs, lo=-0.6, hi=0.6, reach=0.6):
    """Upward-facing host surface heights (relative to pos) near the plinth footprint."""
    left = np.array([-f[1], f[0], 0.0])
    org = [pos + f * x + left * y for y in ys for x in xs]
    hits = _line_hits(host, org, (0, 0, 1.0), lambda n: n[2] > 0.3, reach)
    zs = [h for h in hits if h is not None]
    if not zs and reach < 2.5:
        return surface_below(host, pos, f, ys, xs, reach=reach + 1.0)
    return zs


def place(kind, S, mirror_unused, f, pos, host, rng):
    """Return (transform params) for a statue: yaw, origin, scale, spigot description, fit info."""
    fit = Fit()
    yaw = math.degrees(math.atan2(f[1], f[0])) + rng.uniform(-3, 3)
    fit.yaw = yaw
    fit.S = S * rng.uniform(0.97, 1.04)
    org = np.array(pos, float)
    s = fit.S
    fit.info = {}
    if kind in ("gargoyle", "corbel"):
        ys = [-0.15 * s, 0, 0.15 * s] if kind == "gargoyle" else [-0.3 * s, 0, 0.3 * s]
        zs = [-0.04 * s, 0.04 * s] if kind == "gargoyle" else [-0.15 * s, 0.1 * s]
        if kind == "gargoyle":  # first sit the slab on anything below it
            zb = surface_below(host, org, f, [0], [0.1 * s, 0.25 * s], reach=0.45)
            fit.info["zhits"] = len(zb)
            if zb:
                dz = float(np.median(zb)) - (-0.1 * s) - 0.01
                if -0.5 < dz < 0.5:
                    org[2] += dz
        tot = 0.0
        for _ in range(4):
            xs_ = surface_along(host, org, f, 0, ys, zs)
            fit.info["hits"] = len(xs_)
            if not xs_:
                break
            dx = float(np.median(xs_)) - 0.02
            org = org + f * dx
            tot += dx
            if abs(dx) < 0.005:
                break
        fit.info["xsurf"] = tot
    else:
        ys = [-0.1 * s, 0, 0.1 * s]
        for _ in range(4):
            zb = surface_below(host, org, f, ys, [-0.08 * s, 0.0, 0.08 * s], reach=0.5)
            fit.info["zhits"] = len(zb)
            if not zb:
                break
            dz = float(np.median(zb)) - 0.02
            org[2] += dz
            if abs(dz) < 0.005:
                break
    fit.org = org
    return fit


def spigot(kind, s):
    """Embedded mounting block behind / under the figure (absolute metres)."""
    if kind == "gargoyle":
        return cube((-0.05, 0, -0.05 * s), (0.14, 0.38 * s, 0.5 * s))
    if kind == "corbel":
        return cube((-0.045, 0, 0.08 * s), (0.15, 0.74 * s, 0.62 * s))
    if kind == "chimera":
        return cube((0, 0, -0.06), (0.5 * s, 0.5 * s, 0.14))
    return Manifold.cylinder(0.14, 0.15 * s, 0.15 * s, 8).translate((0, 0, -0.12))


def instance(kind, mst, fit):
    s = fit.S
    m = mst.scale((s, s, s))
    sp = spigot(kind, s)
    m = union([m, sp])
    return m.rotate((0, 0, fit.yaw)).translate(tuple(fit.org))


# ------------------------------------------------------------------ checks
def attach_probe(kind, s, f, fit, host):
    """Independent probe of the placed statue: returns (gap, embed, ok_samples) measured on the final transform."""
    org = fit.org; S = fit.S
    if kind in ("gargoyle", "corbel"):
        ys = [-0.15 * S, 0, 0.15 * S] if kind == "gargoyle" else [-0.3 * S, 0, 0.3 * S]
        zs = [-0.04 * S, 0.04 * S] if kind == "gargoyle" else [-0.15 * S, 0.1 * S]
        xs_ = surface_along(host, org, f, 0, ys, zs, reach=0.5)
        if not xs_:
            return None, None, 0
        # statue back-face is at local x=0 (world origin), spigot tail at -0.14
        mx = float(np.median(xs_))
        return max(0.0, -mx), mx + 0.14, len(xs_)
    ys = [-0.1 * S, 0, 0.1 * S]
    zb = surface_below(host, org, f, ys, [-0.08 * S, 0.0, 0.08 * S], reach=0.5)
    if not zb:
        return None, None, 0
    mz = float(np.median(zb))
    return max(0.0, -mz), mz + 0.12, len(zb)


def door_regions():
    regs = []
    for f in glob.glob(os.path.join(ROOT, "builds", "openings", "*.json")):
        for o in json.load(open(f)):
            if o["family"].startswith("D_"):
                regs.append(o)
    return regs


def in_door(P, o):
    c = np.array(o["center"]); u = np.array(o["u_axis"]); n = np.array(o["normal"])
    rel = P[:, :2] - c
    uu = rel @ u; nn = rel @ n; z = P[:, 2]
    hw = o["width"] / 2.0
    spring, apex = o["spring"], o["apex"]
    frac = np.clip((z - spring) / max(apex - spring, 1e-6), 0, 1)
    hwz = np.where(z < spring, hw, hw * (1 - frac))
    top = o.get("lintel_z", [apex])[0]   # above a lintel the opening is solid (tympanum)
    ins = (z >= o.get("sill", 0.0)) & (z <= top) & (np.abs(uu) < hwz) & (nn > -o["depth"]) & (nn < 0.5)
    if o.get("trumeau"):
        ins &= ~((z >= 3.9) & (np.abs(uu) < 0.45))
    return ins, uu, hwz


def door_push(tm, doors):
    """Sideways nudge (metres, world xy) that clears any door region the statue vertices fall in."""
    P = tm.vertices
    for o in doors:
        ins, uu, hwz = in_door(P, o)
        if ins.any():
            u = np.array(o["u_axis"])
            sgn = 1.0 if np.mean(uu[ins]) >= 0 else -1.0
            need = float(np.max(hwz[ins] - np.abs(uu[ins]))) + 0.04
            return np.array([u[0], u[1], 0.0]) * sgn * need
    return None


ALL = [None]


def main():
    socks = load_sockets()
    n_sock = len(socks)
    hosts = {}
    for pid in sorted({s["host"] for s in socks}):
        hosts[pid] = load_mesh(f"step*_{pid}_*.glb")
    glass = load_mesh("step15_P22_*.glb", only="Glass")
    doors = door_regions()
    named, fits = {}, {}
    fallback = []
    nudges = []
    for s in socks:
        kind = s["kind"]
        h = zlib.crc32(s["name"].encode())
        var = h % NVAR[kind]
        mirror = (h >> 4) & 1
        dmg = None
        if (h >> 8) % 8 == 0:
            dmg = DMG[kind][(h >> 12) % len(DMG[kind])]
        f = np.array(s["facing"], float); f[2] = 0; f /= np.linalg.norm(f)
        rng = np.random.default_rng(h)
        spos = list(s["pos"])
        if "trumeau" in s["name"]:   # stands on the trumeau top / lintel ledge, clear of the door leaves
            spos[2] = 4.0
        hostm = hosts[s["host"]]
        fit = place(kind, s["scale"], mirror, f, spos, hostm, rng)
        if not (fit.info.get("hits") if kind in ("gargoyle", "corbel") else fit.info.get("zhits")):
            if ALL[0] is None:
                ALL[0] = load_mesh("step*.glb")
            hostm = ALL[0]
            rng = np.random.default_rng(h)
            fit = place(kind, s["scale"], mirror, f, spos, hostm, rng)
            fallback.append(s["name"])
        fit.host = hostm
        mst = master(kind, var, mirror, dmg)
        m = instance(kind, mst, fit)
        push = door_push(to_trimesh(m), doors)
        if push is not None and np.linalg.norm(push) < 0.6:
            nudges.append((s["name"], round(float(np.linalg.norm(push)), 3)))
            spos2 = np.array(spos, float) + push
            spos2[:2] += (fit.org - np.array(spos, float))[:2] * 0.0
            fit = place(kind, s["scale"], mirror, f, spos2, hostm, np.random.default_rng(h))
            fit.host = hostm
            m = instance(kind, mst, fit)
        nm = f"SM_P24_{kind}_{san(s['name'])}"
        assert nm not in named, nm
        named[nm] = (m, "M_Stone_Trim_Carved", 35)
        fits[nm] = (s, fit, f, dmg, var, mirror)

    # ------------------------------------------------------------- checks
    checks = []
    used = {fits[n][0]["name"] for n in named}
    checks.append(("1 one node per socket, every socket used once", len(named) == n_sock and len(used) == n_sock,
                   f"{len(named)} nodes / {n_sock} sockets; kinds " + ", ".join(
                       f"{k} {sum(1 for x in socks if x['kind'] == k)}" for k in BUILD)))
    bad_man = [n for n, (m, _, _) in named.items() if m.status().name != "NoError" or m.is_empty()]
    checks.append(("0 every node a valid manifold", not bad_man, f"{len(named) - len(bad_man)}/{len(named)} NoError"))

    att, miss = [], []
    for n, (m, _, _) in named.items():
        s, fit, f, dmg, var, mirror = fits[n]
        g, e, k = attach_probe(s["kind"], s["scale"], f, fit, fit.host)
        if g is None:
            miss.append(n)
        else:
            att.append((n, g, e, k))
    worst_gap = sorted(att, key=lambda a: -a[1])[:5]
    worst_emb = sorted(att, key=lambda a: -a[2])[:3]
    bad_att = [a for a in att if a[1] > 0.03 or a[2] > 0.25]
    checks.append(("2 attachment (gap <= 0.03 m, embed <= 0.25 m, from median host-surface offset over probe samples; stepped mouldings give per-sample scatter, spigot covers it)", not bad_att and not miss,
                   f"{len(att)} probed, {len(bad_att)} out of tolerance, {len(miss)} without host hit; worst gaps "
                   + "; ".join(f"{a[0][8:]} {a[1]:.3f}" for a in worst_gap) + "; max embed "
                   + "; ".join(f"{a[0][8:]} {a[2]:.3f}" for a in worst_emb)
                   + (f"; MISS {miss[:6]}" if miss else "") + (f"; BAD {[(a[0][8:], round(a[1], 3), round(a[2], 3)) for a in bad_att[:6]]}" if bad_att else "")))
    # glass + doors
    gl_hit, door_hit = [], []
    gb = glass.bounds
    for n, (m, _, _) in named.items():
        tm = to_trimesh(m)
        P = tm.vertices
        if np.all(P.max(0) > gb[0] - 0.5) and np.all(P.min(0) < gb[1] + 0.5):
            near = glass.vertices
            sel = np.all((near > P.min(0) - 1.0) & (near < P.max(0) + 1.0), axis=1)
            if sel.any():
                sub = glass.submesh([np.where(np.any(sel[glass.faces], axis=1))[0]], append=True) if np.any(sel[glass.faces]) else None
                if sub is not None:
                    q = trimesh.proximity.ProximityQuery(sub)
                    sd = q.signed_distance(P[:: max(1, len(P) // 400)])
                    if (sd > -0.02).any() if False else (np.abs(sd) < 0.02).any() or (sd > 0).any():
                        gl_hit.append((n, float(np.abs(sd).min())))
        for o in doors:
            if in_door(P, o)[0].any():
                door_hit.append(n)
    checks.append(("3 no statue meets window glass or a door opening", not gl_hit and not door_hit,
                   f"glass contacts {len(gl_hit)} {gl_hit[:4]}; door-opening intrusions {len(door_hit)} {door_hit[:4]}; "
                   f"{len(nudges)} statues nudged sideways out of door openings (max {max([x[1] for x in nudges] or [0]):.2f} m)"))
    sz_bad = []
    ratios = []
    for n, (m, _, _) in named.items():
        s, fit, f, dmg, var, mirror = fits[n]
        P = to_trimesh(m).vertices
        if s["kind"] == "gargoyle":
            ext = float((P @ f).max() - (P @ f).min())
        else:
            ext = float((P.max(0) - P.min(0)).max())
        r = ext / s["scale"]
        ratios.append(r)
        if not 0.7 <= r <= 1.4:
            sz_bad.append((n[8:], round(r, 2)))
    checks.append(("4 size (longest dim 0.7-1.4 x socket scale; gargoyle = length along facing)", not sz_bad,
                   f"ratio range {min(ratios):.2f}-{max(ratios):.2f}; out of range {sz_bad[:6]}"))
    tri = {n: len(to_trimesh(m).faces) for n, (m, _, _) in named.items()}
    tot = sum(tri.values())
    checks.append(("5 triangle budget <= 400000", tot <= 400000, f"{tot} tris total, avg {tot / len(tri):.0f}"))
    bykind = {}
    for n, t in tri.items():
        k = fits[n][0]["kind"]; bykind.setdefault(k, []).append(t)
    kinds_txt = "; ".join(f"{k}: n={len(v)} avg={sum(v) / len(v):.0f} max={max(v)} sum={sum(v)}" for k, v in bykind.items())
    ndmg = sum(1 for v in fits.values() if v[3])
    notes = (f"Masters: {len(_masters)} (kind x variant x mirror x damage), chip-weathered, instanced per socket. "
             f"{ndmg} statues damaged (head/wing/arm/face cut). Tris by kind: {kinds_txt}.\n\n"
             "Fit: gargoyle/corbel back plane slid along -facing to the median host surface seen from outside, with a "
             "0.14 m embedded spigot; saint/angel/chimera sit on the host top found by a downward probe, spigot 0.12 m below. "
             "Saints/angels are squeezed to 82-90 % width; statues overlapping a door's clear opening are nudged sideways. "
             f"{len(fallback)} sockets found no surface on their own host GLB and were fitted against the union of all built parts: {fallback}. Trumeau saint raised from z=1.15 onto the top of the trumeau post (z=4.02 probed in the P05 GLB; the lintel slot at y=0 is open); the door check ignores the trumeau post column (|u|<0.45 above z=3.9). Helper modules: src/p24_kit.py, src/p24_figs.py.")
    glb, rep, ok = gothic.export_part(17, "P24", "sculpture_standins", named, checks, notes)
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " :: " + c[2])
    print(glb, rep, ok, tot)
    return named, fits, ok


if __name__ == "__main__":
    main()
