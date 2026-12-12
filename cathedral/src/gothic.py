"""Gothic detailing kit shared by every part script.

All geometry is manifold3d solids in church coordinates (metres, Z-up, +X east, +Y north).
2D shapes live in a local (u, v) plane: u horizontal across an opening (0 = opening centre),
v vertical (absolute z when placed with `place`). See AGENT_GUIDE.md for usage rules.
"""
import math
import os
import json

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh, JoinType, triangulate

from geom import (ROOT, box, cylinder_between, union, frame, to_trimesh, textured, pbr, export_glb,
                  oct_lathe, oct_prism, load_blueprint, part)

TAU = 2 * math.pi
EPS = 1e-4

# ---------------------------------------------------------------- materials
# Preview colours only; Unreal materials replace them. Slot names are the contract.
MAT = {
    "M_Stone_Sandstone_Soot": pbr("M_Stone_Sandstone_Soot", "#4a4540", roughness=0.9),
    "M_Stone_Trim_Carved":    pbr("M_Stone_Trim_Carved", "#55504a", roughness=0.85),
    "M_Stone_Floor":          pbr("M_Stone_Floor", "#5a544d", roughness=0.8),
    "M_Stone_PoolMarble":     pbr("M_Stone_PoolMarble", "#2a2729", roughness=0.25),
    "M_Roof_Lead":            pbr("M_Roof_Lead", "#4d5359", metallic=0.6, roughness=0.55),
    "M_Iron_Wrought":         pbr("M_Iron_Wrought", "#1a1816", metallic=0.9, roughness=0.6),
    "M_Glass_Stained":        pbr("M_Glass_Stained", "#8a4b1e", roughness=0.15, alpha=0.6, emissive="#3a1a08"),
    "M_Wood_Door":            pbr("M_Wood_Door", "#2a1d15", roughness=0.85),
    "M_Water":                pbr("M_Water", "#0f2a2c", roughness=0.05, alpha=0.85),
    "M_Bone":                 pbr("M_Bone", "#b8ad96", roughness=0.7),
    "M_Wax_Candle":           pbr("M_Wax_Candle", "#d8cfb4", roughness=0.6, emissive="#000000"),
    "M_Cloth_Rotten":         pbr("M_Cloth_Rotten", "#2b2420", roughness=0.95),
}

# ---------------------------------------------------------------- 2D shapes

def arch_points(w, spring, apex, sill=None, n=20):
    """Closed (u, v) outline of a two-centred pointed arch opening of span w.

    Straight jambs from `sill` (default: spring) to `spring`, arcs meeting at (0, apex).
    Works for any rise > 0 (rise < w/2 gives a depressed pointed arch).
    """
    a = w / 2.0
    rise = apex - spring
    R = (a * a + rise * rise) / (2 * a)
    cx = a - R                                   # centre of the right-hand arc (on springing line)
    t1 = math.atan2(rise, -cx)
    right = [(cx + R * math.cos(t), spring + R * math.sin(t)) for t in np.linspace(0, t1, n)]
    right[-1] = (0.0, apex)
    left = [(-u, v) for u, v in reversed(right[:-1])]
    s = spring if sill is None else sill
    pts = ([(-a, s), (a, s)] if s < spring - EPS else []) + right + left
    return pts


def arch(w, spring, apex, sill=None, n=20):
    return CrossSection([arch_points(w, spring, apex, sill, n)])


def circle(r, c=(0.0, 0.0), n=32):
    return CrossSection.circle(r, n).translate(c)


def rect(u0, v0, u1, v1):
    return CrossSection([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])


def foil(r, lobes=4, c=(0.0, 0.0), lobe_ratio=0.42, rot=0.0, n=24):
    """Trefoil/quatrefoil/cinquefoil glass shape: ring of lobe circles plus the centre."""
    rl = r * lobe_ratio
    d = r - rl
    parts = [circle(d * 0.75 + EPS, c, n)]
    for k in range(lobes):
        t = rot + TAU * k / lobes + math.pi / 2
        parts.append(circle(rl, (c[0] + d * math.cos(t), c[1] + d * math.sin(t)), n))
    return CrossSection.batch_boolean(parts, _op("Add"))


def cusped_light(w, spring, apex, sill, cusp=0.22):
    """A lancet light with a trefoil-cusped head (the glass shape)."""
    body = arch(w, spring, apex, sill)
    r = w * cusp
    cuts = [circle(r, (-w / 2, spring + w * 0.12)), circle(r, (w / 2, spring + w * 0.12))]
    return body - CrossSection.batch_boolean(cuts, _op("Add"))


def _op(name):
    import manifold3d
    return getattr(manifold3d.OpType, name)


def cs_union(items):
    items = [i for i in items if i is not None and not i.is_empty()]
    return CrossSection.batch_boolean(items, _op("Add")) if items else CrossSection()

# ------------------------------------------------------------ placing 2D

def place(cs, depth, origin, u_axis, normal, centered=True):
    """Extrude a (u, v) CrossSection into a slab of thickness `depth` along `normal`.

    origin: world point for (u=0, v=0) on the slab mid-plane if centered, else on the back face.
    u_axis: world horizontal direction of +u. v maps to world +Z. normal: horizontal, out of the slab.
    """
    u = np.asarray(u_axis, float); u /= np.linalg.norm(u)
    w = np.asarray(normal, float); w /= np.linalg.norm(w)
    v = np.array([0.0, 0.0, 1.0])
    # local frame (u, v, w) must be right-handed for extrude orientation: if not, flip u side
    o = np.asarray(origin, float) - (w * depth / 2 if centered else 0)
    if np.dot(np.cross(u, v), w) < 0:
        cs = cs.mirror((1.0, 0.0))
        u = -u
    return cs.extrude(depth).transform(frame(o, u, v, w))


def place_flat(cs, z0, thickness, origin_xy=(0.0, 0.0)):
    """Extrude a plan (x, y) CrossSection upward from z0."""
    return cs.extrude(thickness).translate((origin_xy[0], origin_xy[1], z0))

# ------------------------------------------------------------ openings

def opening_cutter(w, sill, spring, apex, wall_depth, origin_xy, u_axis, normal, splay=0.0, overcut=0.2):
    """Solid that cuts a pointed-arch opening through a wall. `splay` widens the inner face (m/side)."""
    d = wall_depth + 2 * overcut
    o = (origin_xy[0], origin_xy[1], 0.0)
    if splay <= 0:
        return place(arch(w, spring, apex, sill), d, o, u_axis, normal)
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    outer = place(arch(w, spring, apex, sill), 0.01, tuple(np.array(o) + n * (d / 2 - 0.005)), u_axis, normal)
    inner = place(arch(w + 2 * splay, spring + splay * 0.5, apex + splay, sill), 0.01,
                  tuple(np.array(o) - n * (d / 2 - 0.005)), u_axis, normal)
    return Manifold.batch_hull([outer, inner])


def arch_orders(w, sill, spring, apex, orders, step, depth_each, origin_xy, u_axis, normal, face_offset,
                roll=0.0):
    """Recessed archivolt orders around an opening, stepping outward toward the wall face.

    Returns (solid_to_add, cutter): the cutter removes the stepped embrasure from the wall,
    the solid adds roll mouldings (round shafts in each re-entrant angle) if roll > 0.
    face_offset: distance from origin along `normal` to the outer wall face.
    """
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    cut, add = [], []
    for k in range(orders):
        wk = w + 2 * step * (k + 1)
        ak = apex + step * (k + 1) * 1.1
        z = face_offset - depth_each * (orders - k - 1)
        o = np.array([origin_xy[0], origin_xy[1], 0.0]) + n * (z - depth_each / 2 + 0.1)
        cut.append(place(arch(wk, spring, ak, sill), depth_each + 0.2, tuple(o), u_axis, normal))
        if roll > 0:
            ring = arch(wk - step, spring, ak - step * 0.55, sill).offset(roll, JoinType.Round) - \
                   arch(wk - step, spring, ak - step * 0.55, sill).offset(-roll, JoinType.Round)
            o2 = np.array([origin_xy[0], origin_xy[1], 0.0]) + n * (z - depth_each / 2)
            add.append(place(ring, depth_each * 0.8, tuple(o2), u_axis, normal))
    return (union(add) if add else None), union(cut)

# ------------------------------------------------------------ tracery

def tracery(w, sill, spring, apex, lights, frame_w=0.22, mullion=0.16, rose=None, cusps=True, head="auto"):
    """Parametric bar tracery for one window.

    Returns (stone_cs, glass_cs) in (u, v): stone = window outline minus glass, so mullions,
    sub-arches and head foils fall out of the glass layout. Use `tracery_solids` to extrude.
    rose: None or dict(d=diameter, cv=centre v, petals=12) for a rose head (great windows).
    """
    outer = arch(w, spring, apex, sill)
    a_in = w / 2 - frame_w
    glass = []
    lw = (2 * a_in - (lights - 1) * mullion) / lights
    sub_rise = lw * 1.05
    for i in range(lights):
        u0 = -a_in + i * (lw + mullion) + lw / 2
        lt = cusped_light(lw, spring, spring + sub_rise, sill + frame_w * 0.6, 0.2 if cusps else 0) \
            if cusps else arch(lw, spring, spring + sub_rise, sill + frame_w * 0.6)
        glass.append(lt.translate((u0, 0.0)))
    head_bottom = spring + sub_rise + mullion
    head_top = apex - frame_w * 1.1
    if rose:
        R = rose["d"] / 2
        cv = rose["cv"]
        petals = rose.get("petals", 12)
        ring_w = rose.get("ring", 0.22)
        Ri = R - ring_w
        pw = TAU * Ri * 0.62 / petals * 0.78
        petal = cusped_light(pw, Ri * 0.80, Ri * 0.97, Ri * 0.34, 0.2)
        rose_glass = [foil(Ri * 0.27, 6, (0.0, cv))]
        for k in range(petals):
            rose_glass.append(petal.rotate(360.0 * k / petals).translate((0.0, cv)))
        # small trefoils in the outer ring between petal tips
        for k in range(petals):
            t = TAU * (k + 0.5) / petals + math.pi / 2
            rose_glass.append(foil(pw * 0.32, 3, (Ri * 0.88 * math.cos(t), cv + Ri * 0.88 * math.sin(t)), rot=t - math.pi / 2))
        light_glass = cs_union(glass) - circle(R + mullion, (0.0, cv), 48)
        glass_cs = (light_glass + (cs_union(rose_glass) ^ circle(Ri, (0.0, cv), 48))) ^ \
            arch(w - 2 * frame_w, spring, apex - frame_w, sill)
    else:
        if lights >= 2 and head_top - head_bottom > 0.4:
            groups = 2 if lights in (4, 6) else 1
            if groups == 2:
                half = lights // 2
                gw = half * lw + (half - 1) * mullion
                for s in (-1, 1):
                    gc = s * (a_in - gw / 2)
                    oc_r = min(gw * 0.3, (head_top - head_bottom) * 0.3)
                    if half >= 2:
                        glass.append(foil(oc_r, 3, (gc, spring + sub_rise + mullion + oc_r * 1.1), rot=math.pi))
            r = min(a_in * 0.55, (head_top - head_bottom) * 0.42)
            cv = head_top - r * 1.25
            if r > 0.2:
                glass.append(foil(r, 4 if lights % 2 == 0 else 3, (0.0, cv)))
                if lights >= 3 and r > 0.5:
                    inner = arch(w - 2 * frame_w - 0.2, spring, apex - frame_w - 0.1, sill)
                    for sg in (-1, 1):
                        f_ = foil(r * 0.38, 3, (sg * r * 1.45, cv - r * 0.55))
                        if (f_ - inner).area() < 1e-4:
                            glass.append(f_)
        glass_cs = cs_union(glass) ^ arch(w - 2 * frame_w, spring, apex - frame_w, sill)
    stone = outer - glass_cs
    return stone, glass_cs


def tracery_solids(w, sill, spring, apex, lights, depth, origin_xy, u_axis, normal, glass_inset=0.0, **kw):
    """Extrude tracery as a two-step moulded bar (front fillet + deeper core) plus a glass pane.

    origin_xy is the opening centre on the wall mid-plane; normal points outside.
    Returns (stone_solid, glass_solid, glass_cs).
    """
    stone, glass = tracery(w, sill, spring, apex, lights, **kw)
    o = (origin_xy[0], origin_xy[1], 0.0)
    core = place(stone, depth, o, u_axis, normal)
    # chamfer step: a thinner, wider-reaching bar plane at the centre gives moulded depth
    fillet_cs = (CrossSection([p for p in stone.to_polygons()]).offset(0.03, JoinType.Round)) ^ arch(w, spring, apex, sill)
    fillet = place(fillet_cs, depth * 0.35, o, u_axis, normal)
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    go = tuple(np.array(o) - n * glass_inset)
    pane = place(glass.offset(0.02, JoinType.Miter), 0.02, go, u_axis, normal)
    return union([core, fillet]), pane, glass

# ------------------------------------------------------------ sweeps & mouldings

def sweep(profile, path, closed=False, nvec=None, up=(0.0, 0.0, 1.0)):
    """Sweep a closed 2D profile [(n, b), ...] along a 3D polyline. Returns a Manifold.

    n axis: `nvec` made perpendicular to the path (use the wall's outward normal for courses,
    hood moulds and ribs lying in a plane). If nvec is None, n = cross(tangent, up) (horizontal
    paths only). b axis = cross(n, tangent): 'up' for a horizontal course, toward the inside of an
    arch traversed from its right springer. Joints are mitred.
    """
    P = np.asarray(path, float)
    prof = np.asarray(profile, float)
    m = len(P)
    seg = [P[(i + 1) % m] - P[i] for i in range(m if closed else m - 1)]
    seg = [d / np.linalg.norm(d) for d in seg]
    rings = []
    for i in range(m):
        if closed:
            a_, c_ = seg[i - 1], seg[i % len(seg)]
        else:
            a_ = seg[max(i - 1, 0)]; c_ = seg[min(i, len(seg) - 1)]
        t = a_ + c_; t /= np.linalg.norm(t)
        if nvec is None:
            nrm = np.cross(t, np.asarray(up, float))
        else:
            nv = np.asarray(nvec, float)
            nrm = nv - np.dot(nv, t) * t
        nrm /= np.linalg.norm(nrm)
        b = np.cross(nrm, t)
        cosh = max(0.35, float(np.dot(a_, t)))      # mitre: stretch the in-plane (b) component
        ring = [P[i] + pn * nrm + pb * b / cosh for pn, pb in prof]
        rings.append(ring)
    V = np.array(rings).reshape(-1, 3)
    k = len(prof)
    F = []
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for j in range(k):
            j2 = (j + 1) % k
            a, b_, c, d = i * k + j, i * k + j2, i2 * k + j2, i2 * k + j
            F += [(a, d, c), (a, c, b_)]
    if not closed:
        tri = triangulate([prof])
        F += [tuple(tr) for tr in tri]
        F += [((m - 1) * k + tr[2], (m - 1) * k + tr[1], (m - 1) * k + tr[0]) for tr in tri]
    t = trimesh.Trimesh(V, np.array(F), process=True)
    trimesh.repair.fix_normals(t)
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def arch_path(w, spring, apex, origin_xy, u_axis, offset_n=0.0, normal=(0, 0, 0), n=18, sill=None):
    """World polyline of an arch outline (right springer -> apex -> left springer) on a wall plane."""
    uax = np.asarray(u_axis, float); uax /= np.linalg.norm(uax)
    o = np.array([origin_xy[0], origin_xy[1], 0.0]) + np.asarray(normal, float) * offset_n
    pts = arch_points(w, spring, apex, sill, n)
    if sill is not None and sill < spring - EPS:
        pts = pts[1:] + pts[:1]          # start at right sill, end at left sill
    return [o + uax * u + np.array([0, 0, v]) for u, v in pts]


# Standard moulding profiles (n outward, b up), metres, CCW.
PROFILE_STRING_COURSE = [(-0.05, -0.12), (0.10, -0.12), (0.16, -0.05), (0.16, 0.0), (0.10, 0.06), (-0.05, 0.06)]
PROFILE_DRIP = [(-0.05, -0.10), (0.06, -0.10), (0.14, -0.02), (0.14, 0.04), (0.0, 0.10), (-0.05, 0.10)]
PROFILE_PLINTH = [(-0.05, 0.0), (0.30, 0.0), (0.30, 0.35), (0.18, 0.55), (0.18, 0.62), (-0.05, 0.62)]
PROFILE_CORNICE = [(-0.05, -0.30), (0.05, -0.30), (0.18, -0.15), (0.22, 0.0), (0.32, 0.05), (0.32, 0.15), (-0.05, 0.15)]


def hood_mould(w, spring, apex, origin_xy, u_axis, normal, face_offset, profile=PROFILE_DRIP, gap=0.08, n=18,
               label_len=0.35):
    """Drip / hood moulding following an arch on a wall face, with short horizontal label stops."""
    uax = np.asarray(u_axis, float) / np.linalg.norm(u_axis)
    nrm = np.asarray(normal, float) / np.linalg.norm(normal)
    path = arch_path(w + 2 * gap, spring, apex + gap * 1.2, origin_xy, uax, face_offset, nrm, n)
    path = [path[0] + uax * label_len] + path + [path[-1] - uax * label_len]
    # profile b axis points into the arch; flip so the drip lip hangs on the outside
    prof = [(pn, -pb) for pn, pb in reversed(profile)]
    return sweep(prof, path, nvec=nrm)


def straight_course(p0, p1, normal, profile=PROFILE_STRING_COURSE):
    """A horizontal moulded course from p0 to p1 projecting along the horizontal `normal`."""
    return sweep(profile, [p0, p1], nvec=normal)


def course_loop(points, normal_out_fn, profile=PROFILE_STRING_COURSE):
    """Closed horizontal course around a polygon (points CCW seen from above, outward profile)."""
    P = [np.asarray(p, float) for p in points]
    return sweep(profile, P, closed=True)

# ------------------------------------------------------------ pinnacles, crockets, finials

def crocket(base, outward, up=(0, 0, 1), size=0.25, seg=6):
    """Hooked leaf crocket: curls out from `base` along `outward`, then up and over."""
    o = np.asarray(outward, float); o /= np.linalg.norm(o)
    u = np.asarray(up, float); u /= np.linalg.norm(u)
    b = np.asarray(base, float)
    pts = [b, b + o * size * 0.55 + u * size * 0.15, b + o * size * 0.85 + u * size * 0.55,
           b + o * size * 0.6 + u * size * 0.85]
    radii = [size * 0.26, size * 0.22, size * 0.17, size * 0.11]
    parts = [cylinder_between(pts[i], pts[i + 1], radii[i], radii[i + 1], seg) for i in range(3)]
    parts.append(Manifold.sphere(size * 0.2, seg).scale((1.0, 1.0, 0.75)).translate(tuple(pts[-1])))
    return union(parts)


def finial(center, z, h=1.0, seg=8):
    """Cross-flower finial: neck ring, four curled leaves, tapering bud and iron-like spike."""
    cx, cy = center
    parts = [cylinder_between((cx, cy, z), (cx, cy, z + h * 0.25), h * 0.09, h * 0.07, seg),
             cylinder_between((cx, cy, z + h * 0.22), (cx, cy, z + h * 0.28), h * 0.13, h * 0.13, seg)]
    for k in range(4):
        t = TAU * k / 4 + math.pi / 4
        d = np.array([math.cos(t), math.sin(t), 0.0])
        parts.append(crocket((cx, cy, z + h * 0.28), d, size=h * 0.38, seg=seg))
    parts.append(cylinder_between((cx, cy, z + h * 0.28), (cx, cy, z + h * 0.7), h * 0.11, h * 0.03, seg))
    parts.append(cylinder_between((cx, cy, z + h * 0.6), (cx, cy, z + h), h * 0.025, 0.002, seg))
    return union(parts)


def spirelet(center, z0, z1, af0, af1=0.02, sides=8, rot=None, crockets=4, crocket_size=None, top_finial=True):
    """Polygonal spire (tapered prism) with crockets climbing every arris and a finial."""
    cx, cy = center
    rot = (180.0 / sides) if rot is None else rot
    k = 1.0 / math.cos(math.pi / sides)
    base = CrossSection.circle(af0 / 2 * k, sides).rotate(rot)
    m = base.extrude(z1 - z0, scale_top=(af1 / af0, af1 / af0)).translate((cx, cy, z0))
    parts = [m]
    cs_ = crocket_size or max(0.12, af0 * 0.22)
    if crockets:
        for s in range(sides):
            t = math.radians(rot) + TAU * s / sides
            d = np.array([math.cos(t), math.sin(t), 0.0])
            for j in range(crockets):
                f = (j + 0.6) / (crockets + 0.6)
                r = (af0 / 2 * k) * (1 - f) + (af1 / 2 * k) * f
                p = np.array([cx, cy, z0 + (z1 - z0) * f]) + d * r * 0.92
                parts.append(crocket(p, d, size=cs_ * (1 - 0.5 * f)))
    if top_finial:
        parts.append(finial(center, z1 - 0.02, h=max(0.5, af0 * 0.9)))
    return union(parts)


def gablet(center, face_dir, width, z_base, h, depth=0.25, crockets=True):
    """Small steep gable (wimperg) on a pinnacle/buttress face, with crockets on its rakes."""
    d = np.asarray(face_dir, float); d /= np.linalg.norm(d)
    u = np.array([-d[1], d[0], 0.0])
    o = np.array([center[0], center[1], 0.0])
    tri = CrossSection([[(-width / 2, z_base), (width / 2, z_base), (0.0, z_base + h)]])
    panel = tri - foil(width * 0.22, 3, (0.0, z_base + h * 0.4))
    g = place(tri, depth, tuple(o + d * depth / 2), u, d)
    blind = place(foil(width * 0.22, 3, (0.0, z_base + h * 0.4)), depth * 0.4, tuple(o + d * (depth - depth * 0.2 + 0.001)), u, d)
    parts = [g - blind]
    if crockets:
        for s in (-1, 1):
            for j in range(3):
                f = (j + 0.7) / 3.7
                p = o + d * depth * 0.5 + u * s * (width / 2) * (1 - f) + np.array([0, 0, z_base + h * f])
                parts.append(crocket(p, u * s * 0.6 + np.array([0, 0, 0.8]), size=width * 0.18))
    parts.append(finial((o + d * depth * 0.5)[:2], z_base + h - 0.02, h=width * 0.45))
    return union(parts)


def pinnacle(center, z0, af, shaft_h, spire_h, sides=4, gablets=True):
    """Buttress pinnacle: square shaft with blind trefoil panels, gablets on each face,
    crocketed spirelet and finial. Footprint is af x af (sides=4) centred on `center`."""
    cx, cy = center
    parts = []
    shaft = box((cx - af / 2, cy - af / 2, z0), (cx + af / 2, cy + af / 2, z0 + shaft_h))
    cuts = []
    for k in range(4):
        t = TAU * k / 4
        d = np.array([math.cos(t), math.sin(t), 0.0])
        u = np.array([-d[1], d[0], 0.0])
        o = np.array([cx, cy, 0.0]) + d * (af / 2)
        cuts.append(place(arch(af * 0.5, z0 + shaft_h * 0.55, z0 + shaft_h * 0.85, z0 + shaft_h * 0.12), 0.12, tuple(o), u, d))
    shaft = shaft - union(cuts)
    parts.append(shaft)
    parts.append(box((cx - af / 2 - 0.05, cy - af / 2 - 0.05, z0 + shaft_h - 0.12), (cx + af / 2 + 0.05, cy + af / 2 + 0.05, z0 + shaft_h)))
    if gablets:
        for k in range(4):
            t = TAU * k / 4
            d = np.array([math.cos(t), math.sin(t), 0.0])
            c = np.array([cx, cy]) + d[:2] * (af / 2 - 0.12)
            parts.append(gablet(c, d, af * 0.9, z0 + shaft_h, af * 1.3, depth=0.14))
    parts.append(spirelet(center, z0 + shaft_h, z0 + shaft_h + spire_h, af * 0.8, 0.03, sides=sides, rot=45 if sides == 4 else None,
                          crockets=max(2, int(spire_h / 0.8))))
    return union(parts)

# ------------------------------------------------------------ piers

def pier_section(core_r, shaft_r, n_shafts=8, ring=None, seg=24):
    """Clustered-pier plan section centred at origin: round core + attached shafts."""
    ring = core_r if ring is None else ring
    parts = [CrossSection.circle(core_r, seg)]
    for k in range(n_shafts):
        t = TAU * k / n_shafts
        parts.append(CrossSection.circle(shaft_r, 12).translate((ring * math.cos(t), ring * math.sin(t))))
    return cs_union(parts)


def stacked(cs, center, layers):
    """Build a moulded vertical element from (z0, z1, offset0, offset1) layers of a plan section."""
    parts = []
    for z0, z1, o0, o1 in layers:
        a = cs.offset(o0, JoinType.Round) if abs(o0) > 1e-6 else cs
        if abs(o1 - o0) < 1e-6:
            parts.append(a.extrude(z1 - z0).translate((center[0], center[1], z0)))
        else:
            b = cs.offset(o1, JoinType.Round) if abs(o1) > 1e-6 else cs
            ma = a.extrude(0.001).translate((center[0], center[1], z0))
            mb = b.extrude(0.001).translate((center[0], center[1], z1 - 0.001))
            parts.append(Manifold.batch_hull([ma, mb]))   # note: hull -> convex; use for capitals/bells only
    return union(parts)

# ------------------------------------------------------------ decay

def chip(m, seed=0, count=40, size=(0.08, 0.3), keep_above=None, edge_bias=0.8):
    """Weathering: knock chips out of a solid (souls-style decay).

    Most chips are centred on sharp edges (arrises, corners); the rest pit the faces.
    keep_above: z below which nothing is chipped (keep walkable floors/steps flat)."""
    rng = np.random.default_rng(seed)
    t = to_trimesh(m)
    sharp = t.face_adjacency_edges[t.face_adjacency_angles > math.radians(50)]
    cand = []
    if len(sharp):
        L = np.linalg.norm(t.vertices[sharp[:, 0]] - t.vertices[sharp[:, 1]], axis=1)
        pick = rng.choice(len(sharp), size=int(count * edge_bias * 3), p=L / L.sum())
        f = rng.random(len(pick))[:, None]
        cand += list(t.vertices[sharp[pick, 0]] * (1 - f) + t.vertices[sharp[pick, 1]] * f)
    pts, _ = trimesh.sample.sample_surface(t, int(count * (1 - edge_bias) * 3) + 1, seed=seed)
    cand += list(pts)
    rng.shuffle(cand)
    cutters = []
    for p in cand:
        if keep_above is not None and p[2] < keep_above:
            continue
        s = rng.uniform(*size)
        c = Manifold.cube((s, s * rng.uniform(0.5, 1.0), s * rng.uniform(0.4, 0.9)), True) \
            .rotate(tuple(rng.uniform(0, 90, 3))).translate(tuple(p))
        cutters.append(c)
        if len(cutters) >= count:
            break
    return m - union(cutters) if cutters else m


# ------------------------------------------------------------ checks & export

def stats(m):
    t = to_trimesh(m) if isinstance(m, Manifold) else m
    bb = t.bounds
    return {"tris": int(len(t.faces)), "bbox_min": [round(float(x), 3) for x in bb[0]],
            "bbox_max": [round(float(x), 3) for x in bb[1]],
            "watertight": bool(t.is_watertight), "volume": round(float(t.volume), 3) if t.is_watertight else None}


def ray_z(m, x, y, z_from=200.0, z_to=-5.0):
    """Highest surface hit going down at (x, y), or None."""
    hits = m.ray_cast(np.array([[x, y, z_from]], np.float32), np.array([[x, y, z_to]], np.float32))
    return None if not len(hits) else round(z_from + (z_to - z_from) * float(min(h.distance for h in hits) if hasattr(hits[0], 'distance') else hits[0]), 4)


def probe_down(m, x, y, z_from=200.0):
    t = to_trimesh(m)
    loc, _, _ = t.ray.intersects_location([[x, y, z_from]], [[0, 0, -1]])
    return None if len(loc) == 0 else round(float(loc[:, 2].max()), 4)


def probe(m, origin, direction):
    """First hit distance from origin along direction (trimesh ray), or None."""
    t = to_trimesh(m)
    loc, _, _ = t.ray.intersects_location([origin], [direction])
    if len(loc) == 0:
        return None
    d = np.linalg.norm(loc - np.asarray(origin), axis=1)
    return round(float(d.min()), 4)


def overlap_volume(a, b):
    return float((a ^ b).volume())


def massing_bbox(pid):
    """Axis-aligned bbox of a part's blueprint massing (boxes/prisms/spires/gables; radial shapes approximated)."""
    p = part(load_blueprint(), pid)
    mn = np.array([1e9] * 3); mx = -mn
    for s in p.get("massing", []):
        t = s["type"]
        if t == "box":
            a, b = np.array(s["min"]), np.array(s["max"])
        elif t in ("prism", "spire"):
            af = s.get("across_flats", s.get("base_af"))
            r = af / 2 / math.cos(math.pi / s["sides"])
            cs_ = np.array(s["centers"])
            a = np.r_[cs_.min(0) - r, s["z"][0]]; b = np.r_[cs_.max(0) + r, s["z"][1]]
        elif t == "gable":
            a = np.r_[s["min"], s["eave_z"]]; b = np.r_[s["max"], s["ridge_z"]]
        else:
            continue
        mn = np.minimum(mn, a); mx = np.maximum(mx, b)
    return mn.round(3).tolist(), mx.round(3).tolist()


def write_openings(pid, openings):
    """Register window/door openings for P22 (tracery+glass) and P23 (doors).

    Each opening: dict(family, center=[x, y] on the wall mid-plane, u_axis=[ux, uy], normal=[nx, ny]
    pointing OUTSIDE the building, width, sill, spring, apex, depth (wall thickness at the opening),
    lights, optional rose=dict(d, cv)).
    """
    path = os.path.join(ROOT, "builds", "openings", f"{pid}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(openings, fh, indent=1)
    return path


def export_part(step, pid, slug, named, checks, notes=""):
    """Write builds/stepNN_<PID>_<slug>.glb and the markdown check report. Returns (glb, report, all_ok).

    named: {node_name: (Manifold or trimesh, material_name, crease_deg)}
    checks: list of (name, ok_bool, detail_str)
    """
    meshes = {}
    tri_total = {}
    dropped = 0
    for node, (geo, mat, crease) in named.items():
        if isinstance(geo, Manifold):
            # weathering chips can sever slivers off thin crockets/edges: drop loose fragments < 20 cm^3
            pieces = geo.decompose()
            keep = [pc for pc in pieces if pc.volume() >= 2e-5]
            dropped += len(pieces) - len(keep)
            if len(keep) != len(pieces) and keep:
                geo = Manifold.batch_boolean(keep, _op("Add")) if len(keep) > 1 else keep[0]
        tm = textured(geo, MAT[mat], crease)
        meshes[node] = tm
        tri_total[node] = len(tm.faces)
    base = f"step{step:02d}_{pid}_{slug}"
    glb = export_glb(meshes, os.path.join(ROOT, "builds", base + ".glb"))
    ok = all(c[1] for c in checks)
    lines = [f"# Step {step}: {pid} {slug} — build checks", "",
             f"Overall: **{'ALL PASS' if ok else 'FAIL'}**", "", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'PASS' if o else '**FAIL**'} | {d} |" for n, o, d in checks]
    lines += ["", "## Meshes", "", "| Node | Material | Triangles |", "|---|---|---|"]
    lines += [f"| {n} | {named[n][1]} | {tri_total[n]} |" for n in named]
    if dropped:
        lines += ["", f"Export dropped {dropped} loose fragment(s) under 20 cm^3 (chip slivers)."]
    if notes:
        lines += ["", "## Notes", "", notes]
    rep = os.path.join(ROOT, "builds", base + "_report.md")
    with open(rep, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return glb, rep, ok
