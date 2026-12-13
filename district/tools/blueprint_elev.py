"""Orthographic blueprint views (front + side elevation, plan) of a sample terrace, drawn from kit.json numbers only.
Writes district/builds/blueprint_elevations.png. Run: python3 district/tools/blueprint_elev.py"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
kit = json.load(open(os.path.join(D, "kit.json")))
g = kit["meta"]["grid"]
spec = {p["id"]: p for p in kit["pieces"]}
eave, depth, rise = g["eaves_z"], g["house_depth"], g["ridge_rise"]


def arch_poly(o, x0, z0=0.0, n=8):
    w, s, a, sill = o["width"], o["spring"] + z0, o["apex"] + z0, o["sill"] + z0
    cx = x0 + o["x_center"]
    half = w / 2
    r_ = a - s
    R = (half * half + r_ * r_) / (2 * half)
    c = half - R
    t1 = math.atan2(r_, -c)
    right = [(cx + c + R * math.cos(t), s + R * math.sin(t)) for t in [t1 * i / n for i in range(n + 1)]]
    left = [(2 * cx - x, z) for x, z in reversed(right)]
    return [(cx - half, sill), (cx + half, sill)] + right + left[1:]


# sample terrace: 3 houses x (door bay + window bay) = 18 m, 3 storeys, front gable on the window bay of house 2
fig, ax = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw=dict(width_ratios=[18 + 2, depth + 4]))
a = ax[0]
W = 18
a.add_patch(Rectangle((0, 0), W, eave, fc="#d9d2c5", ec="k", lw=1))
a.add_patch(Polygon([(0, eave), (W, eave), (W, eave + rise), (0, eave + rise)], fc="#9aa3ab", ec="k", lw=0.8))
for z in g["storey_lines_z"][1:]:
    a.plot([0, W], [z, z], "k-", lw=1.2)
a.plot([0, W], [1.0, 1.0], "k--", lw=0.8)
for h in range(3):
    x0 = h * 6
    a.plot([x0, x0], [0, eave], "k:", lw=0.6)
    door = spec["Wall_Door_3m_G"]["opening"]
    a.add_patch(Polygon(arch_poly(door, x0), fc="#4a3020", ec="k"))
    a.add_patch(Polygon(arch_poly(spec["Wall_Window_3m_G"]["opening"], x0 + 3), fc="#c98b3c", ec="k"))
    for zs in (4.5, 8.0):
        for bx in (0, 3):
            a.add_patch(Polygon(arch_poly(spec["Wall_Window_3m_U"]["opening"], x0 + bx, zs), fc="#c98b3c", ec="k"))
    a.add_patch(Polygon([(x0, 0), (x0 + 3, 0), (x0 + 3, 1.0), (x0, 1.0)], fc="none", ec="k", hatch="//", lw=0.5))
# front gable over house 2 window bay
gx = 9
a.add_patch(Polygon([(gx, eave), (gx + 3, eave), (gx + 1.5, eave + 1.5 * math.tan(math.radians(60)))], fc="#d9d2c5", ec="k"))
a.set_xlim(-1, W + 1); a.set_ylim(-1, eave + rise + 1.5); a.set_aspect("equal")
a.set_title("FRONT ELEVATION (sample terrace, 3 houses x 6 m) - storey lines 0 / 4.5 / 8.0 / 11.5, ridge 18.43")
a.set_xticks(range(0, W + 1, 3)); a.set_yticks([0, 1, 4.5, 8, 11.5, round(eave + rise, 2)]); a.grid(alpha=0.25)
b = ax[1]
b.add_patch(Rectangle((0, 0), depth, eave, fc="#d9d2c5", ec="k"))
b.add_patch(Polygon([(0, eave), (depth, eave), (depth / 2, eave + rise)], fc="#d9d2c5", ec="k"))
b.plot([-0.3, depth / 2, depth + 0.3], [eave - 0.3 * math.tan(math.radians(60)), eave + rise, eave - 0.3 * math.tan(math.radians(60))], "k-", lw=2)
b.add_patch(Polygon([(-2.2, 0), (0, 0), (0, 1.0), (-0.4, 1.0)], fc="#bbb", ec="k"))
b.text(-2.1, 1.2, "stoop 5 x 0.2", fontsize=8)
for z in g["storey_lines_z"][1:]:
    b.plot([0, depth], [z, z], "k-", lw=1.2)
b.set_xlim(-3, depth + 1); b.set_ylim(-1, eave + rise + 1.5); b.set_aspect("equal")
b.set_title("SIDE / GABLE END (depth 8 m, 60 deg roof, 0.3 eave overhang)")
b.set_xticks([0, 0.5, 4, 7.5, 8]); b.grid(alpha=0.25)
out = os.path.join(D, "builds", "blueprint_elevations.png")
plt.tight_layout(); plt.savefig(out, dpi=90)
print(out)
