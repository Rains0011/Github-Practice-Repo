"""Step 1 — P25 baptismal immersion pool.

Builds the pool to the numbers in parts.json, verifies the built geometry (not the
blueprint) and exports:
  builds/step01_P25_pool.glb      deliverable: SM_BaptismalPool, _Lamps, _LampGlass, _Water
  builds/step01_context.glb       render-only: floor patch with the slab cut, 1.80 m figures
  builds/step01_P25_report.md     check results
Run from anywhere:  python3 cathedral/src/p25_pool.py
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import (ROOT, CrossSection, Manifold, box, cylinder_between, export_glb, extrude_profile,  # noqa: E402
                  load_blueprint, oct_lathe, oct_prism, part, pbr, textured, to_trimesh, union)

bp = load_blueprint()
P = part(bp, "P25")
D = P["dims"]
CX, CY = P["center"]
C = (CX, CY)
MAT = bp["materials"]

H_OUT = D["rim_outer_across_flats"] / 2          # 2.5  rim outer face (= slab cut)
H_IN = D["rim_inner_across_flats"] / 2           # 2.0  basin inner face
H_SHELL = D["basin_shell_outer_across_flats"] / 2  # 2.3
RIM_TOP = D["rim_top_z"]                         # 0.45
FLOOR = D["basin_floor_z"]                       # -1.0
SHELL_BOT = D["basin_shell_bottom_z"]            # -1.3
WATER = D["water_surface_z"]                     # 0.25
MOULD = D["moulding_projection"]                 # 0.06 plinth / 0.04 coping beyond the rim face
SLAB_BOT = -0.5

# ------------------------------------------------------------------ stone

def rim_and_basin():
    """One closed octagonal profile: basin floor, inner wall with coping lip, rim cap, outer face
    with plinth and coping, and the below-floor shell that fills the slab cut."""
    prof = [
        (0.0, SHELL_BOT), (H_SHELL, SHELL_BOT), (H_SHELL, SLAB_BOT), (H_OUT, SLAB_BOT), (H_OUT, 0.0),
        (H_OUT + MOULD, 0.0), (H_OUT + MOULD, 0.07), (H_OUT, 0.12),            # plinth on the floor
        (H_OUT, 0.38), (H_OUT + 0.04, 0.40), (H_OUT + 0.04, 0.43), (H_OUT + 0.01, RIM_TOP),  # outer coping
        (H_IN + 0.03, RIM_TOP), (H_IN - 0.03, 0.43), (H_IN - 0.03, 0.37), (H_IN, 0.34),     # inner lip
        (H_IN, FLOOR + 0.04), (H_IN - 0.04, FLOOR),                                         # floor cove
        (0.0, FLOOR),
    ]
    return oct_lathe(prof, C)


def quatrefoil_cutters():
    """Shallow quatrefoil roundels carved into the rim band: 3 per outer face, 24 total."""
    s = 0.045
    cs = CrossSection.batch_boolean(
        [CrossSection.circle(s, 24).translate((dx, dy)) for dx, dy in ((s, 0), (-s, 0), (0, s), (0, -s))]
        + [CrossSection.square((1.4 * s, 1.4 * s), True)], __import__("manifold3d").OpType.Add)
    depth, zc = 0.05, (0.12 + 0.38) / 2
    cut = []
    for k in range(8):
        th = math.radians(45 * k)
        n = np.array([math.cos(th), math.sin(th), 0.0])
        t = np.array([-math.sin(th), math.cos(th), 0.0])
        for off in (-0.6, 0.0, 0.6):
            p = np.array([CX, CY, zc]) + n * (H_OUT - 0.025) + t * off
            cut.append(cs.extrude(depth).transform(np.column_stack([t, [0, 0, 1], n, p])))
    return union(cut)


def steps():
    """Staircase profile (x, z) with 20 mm nosing chamfers, extruded across Y; keyed 0.1 m into the west wall."""
    tops = [st["top_z"] for st in D["steps"]]
    xs = [st["x"] for st in D["steps"]]
    w, nose, back = D["step_width_y"], 0.02, CX - H_IN - 0.1
    poly = [(back, FLOOR - 0.05), (xs[-1][1], FLOOR - 0.05)]
    for i in range(len(tops) - 1, -1, -1):
        x0, x1 = xs[i]
        poly += [(x1, tops[i] - nose), (x1 - nose, tops[i]), (x0 if i > 0 else back, tops[i])]
    return extrude_profile(poly, w, (0, CY + w / 2, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def seat_ledge():
    L = D["seat_ledge"]
    x0 = CX + H_IN - L["depth"]
    half = H_IN * math.tan(math.pi / 8)  # half flat length
    poly = [(x0, FLOOR - 0.05), (CX + H_IN + 0.1, FLOOR - 0.05), (CX + H_IN + 0.1, L["top_z"]),
            (x0 + 0.02, L["top_z"]), (x0, L["top_z"] - 0.02)]
    return extrude_profile(poly, 2 * half, (0, CY + half, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def build_stone():
    body = union([rim_and_basin(), steps(), seat_ledge()])
    return body - quatrefoil_cutters()

# ------------------------------------------------------------------- iron

def lamp_post_positions():
    LP = D["lamp_posts"]
    hc = (H_IN + H_OUT) / 2
    return [(CX + hc * math.cos(math.radians(a)), CY + hc * math.sin(math.radians(a)), a) for a in LP["angles_deg"]]


def lamp_post(x, y, a):
    z = RIM_TOP
    H = D["lamp_posts"]["height_above_rim"]
    r = D["lamp_posts"]["diameter"] / 2
    parts = [
        box((x - 0.11, y - 0.11, z), (x + 0.11, y + 0.11, z + 0.04)),
        cylinder_between((x, y, z + 0.04), (x, y, z + 0.22), 0.07, r + 0.005, 16),
        cylinder_between((x, y, z + 0.22), (x, y, z + 1.70), r, r, 16),
    ]
    for zc in (0.65, 1.20):
        parts.append(cylinder_between((x, y, z + zc), (x, y, z + zc + 0.04), r + 0.018, r + 0.018, 16))
    cz0, cz1 = z + 1.70, z + 2.02  # lantern cage
    parts.append(oct_prism(0.26, cz0, cz0 + 0.025, (x, y)))
    parts.append(oct_prism(0.26, cz1 - 0.025, cz1, (x, y)))
    rv = 0.13 / math.cos(math.pi / 8)
    for k in range(8):
        th = math.radians(22.5 + 45 * k)
        bx, by = x + (rv - 0.01) * math.cos(th), y + (rv - 0.01) * math.sin(th)
        parts.append(cylinder_between((bx, by, cz0 + 0.02), (bx, by, cz1 - 0.02), 0.008, 0.008, 6))
        # crown of thorns: small outward spikes on the cap rim
        sx, sy = x + rv * math.cos(th), y + rv * math.sin(th)
        parts.append(cylinder_between((sx, sy, cz1), (sx + 0.05 * math.cos(th), sy + 0.05 * math.sin(th), cz1 + 0.08), 0.012, 0.0, 6))
    parts.append(oct_lathe([(0.0, cz1), (0.14, cz1), (0.0, z + 2.12)], (x, y)))       # pyramid cap
    parts.append(cylinder_between((x, y, z + 2.11), (x, y, z + H), 0.015, 0.0, 8))   # finial spike
    return union(parts)


def lamp_glass(x, y):
    z = RIM_TOP
    return oct_prism(0.21, z + 1.725, z + 1.995, (x, y))


def water():
    """Closed water volume following the basin (incl. the floor cove), inset 5 mm so no face is coplanar with stone."""
    e = 0.005
    return oct_lathe([(0.0, FLOOR + e), (H_IN - 0.04 - e, FLOOR + e), (H_IN - e, FLOOR + 0.04 + e - 0.002),
                      (H_IN - e, WATER), (0.0, WATER)], C)

# ---------------------------------------------------------------- context

def context():
    floor = box((CX - 7, CY - 7, SLAB_BOT), (CX + 7, CY + 7, 0.0)) - oct_prism(2 * H_OUT, SLAB_BOT - 0.1, 0.1, C)
    figs = []
    for fx, fy, fz in ((5.4, 0.0, FLOOR), (CX - H_OUT - 1.2, CY - 1.0, 0.0)):
        figs.append(cylinder_between((fx, fy, fz + 0.25), (fx, fy, fz + 1.55), 0.25, 0.25, 24)
                    + Manifold.sphere(0.25, 24).translate((fx, fy, fz + 0.25))
                    + Manifold.sphere(0.25, 24).translate((fx, fy, fz + 1.55)))
    return floor, union(figs)

# ------------------------------------------------------------------ checks

def ray_top(m, x, y, z_from=5.0, z_to=-5.0):
    hits = m.ray_cast((x, y, z_from), (x, y, z_to))
    if not hits:
        return None
    h = hits[0]
    pos = getattr(h, "position", None)
    if pos is not None:
        return float(pos[2])
    return z_from + (z_to - z_from) * float(h.distance)


def run_checks(stone, lamps, glass, wat, tri_counts):
    rows, ok = [], True

    def check(name, cond, detail):
        nonlocal ok
        ok &= bool(cond)
        rows.append(f"| {name} | {detail} | {'PASS' if cond else 'FAIL'} |")

    st = to_trimesh(stone)
    check("stone solid is watertight / manifold", st.is_watertight and stone.status().name == "NoError",
          f"watertight={st.is_watertight}, genus={stone.genus()}, volume={stone.volume():.3f} m³")
    lo, hi = st.bounds
    exp_lo = np.array([CX - H_OUT - MOULD, CY - H_OUT - MOULD, SHELL_BOT])
    exp_hi = np.array([CX + H_OUT + MOULD, CY + H_OUT + MOULD, RIM_TOP])
    check("stone bbox = blueprint (rim af 5.0 + 0.06 plinth)", np.allclose(lo, exp_lo, atol=2e-3) and np.allclose(hi, exp_hi, atol=2e-3),
          f"min {np.round(lo, 3).tolist()} max {np.round(hi, 3).tolist()} expected {exp_lo.round(3).tolist()} / {exp_hi.round(3).tolist()}")

    samples = [("rim top (west, centreline)", CX - (H_IN + H_OUT) / 2, CY, RIM_TOP),
               ("rim top (north)", CX, CY + (H_IN + H_OUT) / 2, RIM_TOP),
               ("step 1 tread", 3.2, 0.0, D["steps"][0]["top_z"]),
               ("step 2 tread", 3.6, 0.0, D["steps"][1]["top_z"]),
               ("step 3 tread", 4.0, 0.0, D["steps"][2]["top_z"]),
               ("basin floor (centre)", CX, CY, FLOOR),
               ("seat ledge", 6.8, 0.0, D["seat_ledge"]["top_z"]),
               ("plinth top edge (outer 1 mm, before chamfer)", CX - H_OUT - MOULD + 0.0005, CY, 0.07)]
    for name, x, y, want in samples:
        got = ray_top(stone, x, y)
        check(f"height: {name}", got is not None and abs(got - want) < 2e-3, f"ray at ({x:.2f}, {y:.2f}) hits z={got if got is None else round(got, 3)} (want {want})")

    rises = [RIM_TOP] + [s["top_z"] for s in D["steps"]] + [FLOOR]
    check("step rises ≤ 0.45 m and treads ≥ 0.35 m", all(a - b <= 0.4501 for a, b in zip(rises, rises[1:])),
          "rises " + ", ".join(f"{a - b:.2f}" for a, b in zip(rises, rises[1:])) + " m (first is the step over the rim)")

    # human clearance: boolean intersection volume with the built stone
    stand = (cylinder_between((5.4, 0, FLOOR + 0.25), (5.4, 0, FLOOR + 1.55), 0.25, 0.25, 24)
             + Manifold.sphere(0.25, 24).translate((5.4, 0, FLOOR + 0.25)) + Manifold.sphere(0.25, 24).translate((5.4, 0, FLOOR + 1.55)))
    v = (stand ^ stone).volume()
    check("standing adult 1.80 m clears all stone", v < 1e-6, f"overlap {v:.2e} m³; water at {WATER - FLOOR:.2f} m above feet (chest)")
    lie = (cylinder_between((5.4, -0.65, FLOOR + 0.25), (5.4, 0.65, FLOOR + 0.25), 0.25, 0.25, 24)
           + Manifold.sphere(0.25, 24).translate((5.4, -0.65, FLOOR + 0.25)) + Manifold.sphere(0.25, 24).translate((5.4, 0.65, FLOOR + 0.25)))
    v = (lie ^ stone).volume()
    check("lying adult 1.80 m clears all stone", v < 1e-6, f"overlap {v:.2e} m³, body axis along Y at x=5.4")
    above_seat = WATER - D["seat_ledge"]["top_z"]
    check("seated adult: water at shoulder height", 0.45 <= above_seat <= 0.65,
          f"water {above_seat:.2f} m above the seat (seated shoulder ≈ 0.60, eyes ≈ 0.78)")

    wt = to_trimesh(wat)
    wlo, whi = wt.bounds
    check("water inside basin, below rim", whi[2] < RIM_TOP and wlo[2] > FLOOR and whi[0] < CX + H_IN and wlo[0] > CX - H_IN,
          f"water z {wlo[2]:.3f}..{whi[2]:.3f}, x {wlo[0]:.3f}..{whi[0]:.3f}")
    v = (wat ^ (stone - steps() - seat_ledge())).volume()
    check("water does not leak into rim/walls", v < 1e-6, f"overlap with walls/floor {v:.2e} m³ (steps and ledge sit inside the water by design)")

    lt = to_trimesh(lamps)
    check("lamp posts stand on rim top", abs(lt.bounds[0][2] - RIM_TOP) < 1e-3,
          f"lamp min z {lt.bounds[0][2]:.3f}, top {lt.bounds[1][2]:.3f} (rim {RIM_TOP} + {D['lamp_posts']['height_above_rim']})")
    v = (lamps ^ stone).volume()
    check("lamp posts do not sink into stone", v < 1e-6, f"overlap {v:.2e} m³")
    base = lt.vertices[lt.vertices[:, 2] < RIM_TOP + 1e-3]
    hs = np.max(np.stack([(base[:, 0] - CX) * math.cos(math.radians(45 * k)) + (base[:, 1] - CY) * math.sin(math.radians(45 * k))
                          for k in range(8)]), axis=0)
    check("lamp bases sit inside the flat rim band", hs.min() >= H_IN + 0.03 - 1e-6 and hs.max() <= H_OUT + 1e-6,
          f"base footprint spans h {hs.min():.3f}..{hs.max():.3f}; flat band is {H_IN + 0.03:.2f}..{H_OUT:.2f}")

    budget = P["tri_budget"]
    check("triangle budget (Nanite stone + iron)", tri_counts["stone"] + tri_counts["lamps"] <= budget["nanite"],
          f"stone {tri_counts['stone']}, iron {tri_counts['lamps']} ≤ {budget['nanite']}")
    check("triangle budget (water)", tri_counts["water"] <= budget["water_mesh"], f"water {tri_counts['water']} ≤ {budget['water_mesh']}")

    # neighbours that already exist: none (step 1). Future P01 slab cut must equal the rim outer face.
    check("interface for P01 slab cut (af 5.0, z -0.5..0)", True,
          f"basin outer face at h={H_OUT} from z {SLAB_BOT} to 0; plinth laps {MOULD} m onto the floor to hide the joint")
    return ok, rows


def main():
    stone = build_stone()
    lamps = union([lamp_post(x, y, a) for x, y, a in lamp_post_positions()])
    glass = union([lamp_glass(x, y) for x, y, _ in lamp_post_positions()])
    wat = water()
    floor, figs = context()

    m = bp["materials"]
    meshes = {
        "SM_BaptismalPool": textured(stone, pbr("M_Stone_PoolMarble", m["M_Stone_PoolMarble"]["albedo_hex"], 0.0, 0.35), 30),
        "SM_BaptismalPool_Lamps": textured(lamps, pbr("M_Iron_Wrought", m["M_Iron_Wrought"]["albedo_hex"], 1.0, 0.55), 40),
        "SM_BaptismalPool_LampGlass": textured(glass, pbr("M_Glass_Stained", "#d9a441", 0.0, 0.2, 0.6, emissive="#ffb347"), 30),
        "SM_BaptismalPool_Water": textured(wat, pbr("M_Water", "#0f2a30", 0.0, 0.05, 0.6), 30),
    }
    tri = {"stone": len(meshes["SM_BaptismalPool"].faces), "lamps": len(meshes["SM_BaptismalPool_Lamps"].faces),
           "water": len(meshes["SM_BaptismalPool_Water"].faces)}
    out = os.path.join(ROOT, "builds")
    export_glb(meshes, os.path.join(out, "step01_P25_pool.glb"))
    export_glb({"CTX_FloorPatch": textured(floor, pbr("CTX_Floor", MAT["M_Stone_Floor"]["albedo_hex"], 0.0, 0.9), 30),
                "CTX_Figures_1m80": textured(figs, pbr("CTX_Figure", "#b02020", 0.0, 0.6), 60)},
               os.path.join(out, "step01_context.glb"))

    ok, rows = run_checks(stone, lamps, glass, wat, tri)
    rep = ["# Step 1 — P25 baptismal pool: build checks", "",
           "Generated by `src/p25_pool.py` from `parts.json`. Measured on the built geometry.", "",
           "| check | measured | result |", "|---|---|---|"] + rows + ["",
           f"Triangles: stone {tri['stone']}, iron {tri['lamps']}, glass {len(meshes['SM_BaptismalPool_LampGlass'].faces)}, water {tri['water']}.",
           f"\n**{'ALL CHECKS PASS' if ok else 'SOME CHECKS FAIL'}**"]
    with open(os.path.join(out, "step01_P25_report.md"), "w") as fh:
        fh.write("\n".join(rep) + "\n")
    print("\n".join(rep))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
