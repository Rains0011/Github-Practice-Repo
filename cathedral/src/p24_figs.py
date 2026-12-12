"""P24 figure builders. Unit space S=1: +x = socket facing (out of the host), +y left, +z up.
Back plane of every figure is x=0 (z=0 is the seat plane). Mount spigots are added per instance."""
import math
import numpy as np
from manifold3d import Manifold
from geom import union
from p24_kit import *

# ------------------------------------------------------------------ heads
def beast_head(jaw=22, style="beast", rng=None):
    """Head with skull centre at origin, snout towards +x."""
    parts = [ell((0, 0, 0), (0.12, 0.10, 0.09)),
             hullof([ell((0.08, 0, -0.02), (0.06, 0.065, 0.045)), ell((0.19, 0, -0.025), (0.045, 0.055, 0.035))])]
    for s in (-1, 1):
        parts.append(ell((0.07, 0.055 * s, 0.07), (0.055, 0.04, 0.024), rot=(20 * s, 0, 0)))   # brow ridge
        parts.append(ell((0.2, 0.025 * s, -0.005), (0.015, 0.015, 0.012), seg=6))           # nostril bumps
    jawm = hullof([ell((0.04, 0, -0.075), (0.07, 0.06, 0.025)), ell((0.16, 0, -0.085), (0.045, 0.045, 0.02))])
    parts.append(pivot_rot(jawm, (0.0, 0, -0.05), (0, jaw, 0)))
    for s in (-1, 1):  # fangs
        parts.append(cone((0.15, 0.03 * s, -0.05), (0.155, 0.03 * s, -0.095), 0.012, 0.0, 5))
        up = cone((0.16, 0.03 * s, -0.12), (0.165, 0.03 * s, -0.075), 0.011, 0.0, 5)
        parts.append(pivot_rot(up, (0.0, 0, -0.05), (0, jaw, 0)))
    if style == "beast":
        for s in (-1, 1):
            parts.append(cone((-0.03, 0.07 * s, 0.06), (-0.14, 0.13 * s, 0.22), 0.035, 0.0, 6))
            parts.append(ell((-0.05, 0.11 * s, 0.02), (0.01, 0.07, 0.05)))
    else:  # ghoul: long swept ears, brow horn
        for s in (-1, 1):
            parts.append(plate([(-0.02, 0.09 * s, 0.03), (-0.14, 0.2 * s, 0.17), (-0.07, 0.17 * s, 0.0)], 0.012))
        parts.append(cone((0.1, 0, 0.09), (0.12, 0, 0.19), 0.02, 0.0, 5))
    h = union(parts)
    cut = [Manifold.sphere(0.02, 6).translate((0.085, 0.062 * s, 0.03)) for s in (-1, 1)]
    cut.append(cone((0.0, 0, -0.045 + 0.0), (0.3, 0, -0.045), 0.026, 0.026, 8))   # spout bore through mouth
    return h - union(cut)

# ------------------------------------------------------------------ gargoyle
def gargoyle(var=0, dmg=None):
    r = np.random.default_rng(100 + var)
    yaw = r.uniform(-14, 14); pitch = r.uniform(-8, 18); jaw = r.uniform(14, 34)
    wing = r.uniform(-8, 10); hunch = r.uniform(0.0, 0.04)
    P = []
    # corbelled water slab (back plane x=0)
    slab = hullof([cube((0.2, 0, 0.0), (0.4, 0.40, 0.2)), cube((0.66, 0, 0.03), (0.08, 0.26, 0.14))])
    slab = slab - cube((0.45, 0, 0.1), (0.6, 0.07, 0.03))        # shallow gutter channel
    P.append(slab)
    for s in (-1, 1):
        P.append(ell((0.17, 0.15 * s, 0.27), (0.16, 0.12, 0.17)))                      # haunches
        P.append(limb((0.14, 0.17 * s, 0.2), (0.3, 0.19 * s, 0.1), 0.06, 0.04))         # hind legs
        P.append(ell((0.34, 0.19 * s, 0.11), (0.07, 0.05, 0.03)))
        P.append(limb((0.5, 0.17 * s, 0.4), (0.58, 0.21 * s, 0.22), 0.065, 0.05))       # forelegs
        P.append(limb((0.58, 0.21 * s, 0.22), (0.68, 0.15 * s, 0.14), 0.05, 0.04))
        P.append(ell((0.71, 0.15 * s, 0.13), (0.065, 0.05, 0.03)))
        for c in (-1, 0, 1):                                                           # claws over slab edge
            P.append(cone((0.74, 0.15 * s + 0.028 * c, 0.14), (0.79, 0.15 * s + 0.032 * c, 0.05), 0.014, 0.0, 5))
            P.append(cone((0.36, 0.19 * s + 0.028 * c, 0.11), (0.4, 0.19 * s + 0.03 * c, 0.04), 0.013, 0.0, 5))
    P.append(hullof([ell((0.18, 0, 0.3), (0.16, 0.17, 0.17)), ell((0.5, 0, 0.39), (0.15, 0.19, 0.19)),
                     ell((0.48, 0, 0.5 + hunch), (0.13, 0.16, 0.11))]))                  # torso + hunched shoulders
    P.append(limb((0.56, 0, 0.5), (0.7 + hunch, 0, 0.47), 0.1, 0.08))                   # neck
    hd = beast_head(jaw, "beast")
    hd = hd.rotate((0, pitch, yaw)).translate((0.82, 0, 0.46))
    P.append(hd)
    # folded wings
    for s in (-1, 1):
        w = union([plate([(0.46, 0.1 * s, 0.52), (0.28, 0.17 * s, 0.82), (0.08, 0.22 * s, 0.7), (0.14, 0.25 * s, 0.9)], 0.02),
                   plate([(0.46, 0.12 * s, 0.5), (0.1, 0.27 * s, 0.6), (0.2, 0.2 * s, 0.5)], 0.02)])
        P.append(pivot_rot(w, (0.46, 0.1 * s, 0.52), (wing * s, 0, 0)))
    for i in range(5):                                                                  # spine spikes
        x = 0.14 + i * 0.09
        P.append(cone((x, 0, 0.44 + 0.04 * (i == 3)), (x - 0.03, 0, 0.55 + 0.02 * (2 - abs(i - 2))), 0.022, 0.0, 5))
    P.append(limb((0.03, 0.12, 0.26), (0.05, 0.28, 0.14), 0.035, 0.03))                # tail along slab
    P.append(limb((0.05, 0.28, 0.14), (0.45, 0.3, 0.12), 0.03, 0.02))
    P.append(cone((0.45, 0.3, 0.12), (0.58, 0.28, 0.17), 0.025, 0.0, 5))
    g = union(P)
    g = g - cone((0.62, 0, 0.395), (0.9, 0, 0.4), 0.03, 0.03, 8)                         # throat bore
    if dmg == "head":
        g = g - cube((0.95, 0, 0.55), (0.5, 0.5, 0.7), rot=(0, 20, 0)).translate((-0.03, 0, 0))
    elif dmg == "wing":
        g = g - cube((0.22, 0.14, 0.9), (0.5, 0.3, 0.45), rot=(30, 0, 15))
    return g

# ------------------------------------------------------------------ chimera
def chimera(var=0, dmg=None):
    r = np.random.default_rng(200 + var)
    spread = r.uniform(25, 55); yaw = r.uniform(-18, 18); pitch = r.uniform(10, 30)
    style = "beast" if var % 2 == 0 else "ghoul"
    P = [cube((0, 0, 0.03), (0.56, 0.56, 0.1))]                                          # pinnacle-top plinth (back plane x=-0.28)
    P = [p.translate((0.28, 0, 0)) for p in P]
    for s in (-1, 1):
        P.append(ell((0.25, 0.14 * s, 0.22), (0.17, 0.12, 0.14)))                         # haunches
        P.append(limb((0.3, 0.17 * s, 0.26), (0.5, 0.17 * s, 0.3), 0.06, 0.05))           # thighs forward
        P.append(limb((0.5, 0.17 * s, 0.3), (0.52, 0.17 * s, 0.1), 0.05, 0.035))         # shins
        P.append(ell((0.56, 0.17 * s, 0.09), (0.08, 0.05, 0.03)))
        for c in (-1, 0, 1):
            P.append(cone((0.62, 0.17 * s + 0.028 * c, 0.1), (0.68, 0.17 * s + 0.03 * c, 0.065), 0.013, 0.0, 5))
        P.append(limb((0.26, 0.2 * s, 0.62), (0.46, 0.22 * s, 0.4), 0.05, 0.04))          # arms: shoulder->elbow on knee
        P.append(limb((0.46, 0.22 * s, 0.4), (0.58, 0.07 * s, 0.6), 0.04, 0.045))          # ->fist under chin
        P.append(ell((0.6, 0.06 * s, 0.62), (0.055, 0.05, 0.05)))
    P.append(hullof([ell((0.26, 0, 0.3), (0.19, 0.19, 0.16)), ell((0.3, 0, 0.55), (0.17, 0.2, 0.17))]))  # torso leaning
    P.append(limb((0.3, 0, 0.62), (0.4, 0, 0.7), 0.09, 0.08))
    hd = beast_head(8, style).rotate((0, pitch, yaw)).translate((0.48, 0, 0.78))
    P.append(hd)
    for s in (-1, 1):                                                                    # half-spread wings
        root = np.array((0.2, 0.14 * s, 0.62))
        pts = [root, root + (-0.06, 0.4 * s, 0.34), root + (-0.2, 0.55 * s, 0.1), root + (-0.15, 0.42 * s, -0.12),
               root + (-0.05, 0.12 * s, -0.12)]
        w = union([plate(pts, 0.018), cone(root, root + (-0.06, 0.4 * s, 0.34), 0.03, 0.015, 5),
                   cone(root, root + (-0.2, 0.55 * s, 0.1), 0.028, 0.012, 5)])
        P.append(pivot_rot(w, tuple(root), (-(spread - 40) * s * 0.3, 0, 0)))
    for i in range(4):
        P.append(cone((0.07, 0, 0.33 + 0.1 * i), (-0.0, 0, 0.4 + 0.1 * i), 0.03, 0.0, 5))
    P.append(limb((0.1, 0, 0.14), (0.0, 0.25, 0.1), 0.04, 0.03))                           # tail round plinth
    P.append(limb((0.0, 0.25, 0.1), (0.3, 0.3, 0.1), 0.03, 0.02))
    P.append(cone((0.3, 0.3, 0.1), (0.4, 0.3, 0.18), 0.025, 0.0, 5))
    g = union(P)
    if dmg == "head":
        g = g - cube((0.6, 0, 0.98), (0.6, 0.5, 0.5), rot=(0, 18, 0))
    elif dmg == "wing":
        g = g - cube((0.0, 0.5, 0.95), (0.6, 0.5, 0.6), rot=(25, 0, 10))
    return g

# ------------------------------------------------------------------ saint / angel
def _robe_body(angel=False, var=0):
    zs = [0.0, 0.05, 0.16, 0.3, 0.44, 0.56, 0.66, 0.73, 0.77, 0.79]
    rx = [0.145, 0.14, 0.125, 0.105, 0.095, 0.1, 0.105, 0.085, 0.05, 0.035]
    ry = [0.16, 0.155, 0.135, 0.115, 0.105, 0.115, 0.14, 0.13, 0.07, 0.04]
    fo = [0.16, 0.15, 0.13, 0.1, 0.08, 0.05, 0.04, 0.03, 0.02, 0.0]
    return robe(zs, rx, ry, fo, k=7 + var % 3, phase=var * 0.9, n=28, twist=0.04)

def saint(var=0, dmg=None):
    r = np.random.default_rng(300 + var)
    P = [Manifold.cylinder(0.05, 0.17, 0.17, 8), Manifold.cylinder(0.03, 0.15, 0.15, 8).translate((0, 0, 0.05))]
    P = [p.translate((0, 0, 0.0)) for p in P]
    robe_m = _robe_body(False, var).translate((0, 0, 0.07))
    P.append(robe_m)
    P.append(cone((0.0, 0.0, 0.1), (0.2, 0, 0.1), 0.0, 0.0, 6)) if False else None
    zt = 0.07
    # hem folds spilling forward
    for s in (-1, 1):
        P.append(limb((0.08, 0.06 * s, 0.1), (0.14, 0.1 * s, 0.075), 0.03, 0.03))
    P.append(limb((0, 0, zt + 0.7), (0.0, 0, zt + 0.78), 0.05, 0.04))                    # neck
    hood = var % 2 == 0
    tilt = r.uniform(-8, 8); yawh = r.uniform(-12, 12)
    head = [ell((0.0, 0, 0), (0.055, 0.048, 0.065), seg=10)]
    face = [cone((0.03, 0, -0.005), (0.075, 0, -0.012), 0.013, 0.0, 4)]                   # nose
    head += face
    head += [ell((0.02, 0.035 * s, 0.02), (0.03, 0.022, 0.012)) for s in (-1, 1)]       # brow
    head += [ell((0.045, 0, -0.045), (0.02, 0.025, 0.015))]                               # chin/beard bump
    H = union(head)
    if hood:
        hd = hullof([ell((-0.02, 0, 0.0), (0.085, 0.075, 0.09)), ell((-0.04, 0, -0.06), (0.09, 0.09, 0.06))])
        hd = hd - ell((0.06, 0, -0.005), (0.07, 0.05, 0.065))
        H = union([H, hd])
    else:   # halo
        ring = Manifold.cylinder(0.014, 0.1, 0.1, 18).rotate((0, 90, 0)) - Manifold.cylinder(0.02, 0.083, 0.083, 18).rotate((0, 90, 0)).translate((-0.003, 0, 0))
        H = union([H, ring.translate((-0.07, 0, 0.0))])
    H = H - union([Manifold.sphere(0.011, 5).translate((0.05, 0.022 * s, 0.017)) for s in (-1, 1)])
    H = H.rotate((tilt * 0.3, 0, yawh)).translate((0.0, 0, zt + 0.86))
    P.append(H)
    # arms and props
    pose = var % 4
    for s in (-1, 1):
        P.append(limb((0.0, 0.12 * s, zt + 0.69), (0.05, 0.14 * s, zt + 0.54), 0.045, 0.04))           # upper arm / sleeve
    if pose == 0:        # hands clasped (prayer)
        for s in (-1, 1):
            P.append(limb((0.05, 0.14 * s, zt + 0.54), (0.115, 0.03 * s, zt + 0.6), 0.04, 0.032))
        P.append(ell((0.135, 0, zt + 0.61), (0.035, 0.035, 0.05)))
    elif pose == 1:      # book
        P.append(limb((0.05, -0.14, zt + 0.54), (0.12, -0.06, zt + 0.58), 0.04, 0.03))
        P.append(limb((0.05, 0.14, zt + 0.54), (0.12, 0.06, zt + 0.56), 0.04, 0.03))
        P.append(cube((0.14, 0, zt + 0.6), (0.04, 0.13, 0.17), rot=(0, 20, 0)))
        P.append(cube((0.138, 0, zt + 0.6), (0.032, 0.125, 0.165), rot=(0, 20, 0)).translate((0.0, 0, 0)))
    elif pose == 2:      # sword point-down before the body
        for s in (-1, 1):
            P.append(limb((0.05, 0.14 * s, zt + 0.54), (0.13, 0.025 * s, zt + 0.58), 0.04, 0.03))
        P.append(cube((0.13, 0, zt + 0.25), (0.012, 0.045, 0.74)))                          # blade
        P.append(cube((0.13, 0, zt + 0.63), (0.04, 0.2, 0.025)))                            # crossguard
        P.append(ell((0.13, 0, zt + 0.69), (0.025, 0.025, 0.025)))
    else:                # right arm raised in blessing, left holds staff/cross
        P.append(limb((0.05, 0.14, zt + 0.54), (0.1, 0.17, zt + 0.7), 0.04, 0.032))
        P.append(ell((0.1, 0.17, zt + 0.74), (0.03, 0.03, 0.04)))
        P.append(limb((0.05, -0.14, zt + 0.54), (0.12, -0.1, zt + 0.56), 0.04, 0.03))
        P.append(cone((0.12, -0.1, zt - 0.03), (0.12, -0.1, zt + 0.95), 0.015, 0.015, 6))
        P.append(cube((0.12, -0.1, zt + 0.88), (0.03, 0.12, 0.025)))
    g = union(P)
    if dmg == "head":
        g = g - cube((0.0, 0, 1.0), (0.5, 0.5, 0.2), rot=(0, 14, 0)).translate((0, 0, -0.06))
    elif dmg == "arm":
        g = g - cube((0.1, 0.1, 0.72), (0.2, 0.2, 0.25), rot=(20, 10, 20))
    return g

def angel(var=0, dmg=None):
    r = np.random.default_rng(400 + var)
    bow = r.uniform(24, 40)
    zt = 0.06
    P = [Manifold.cylinder(0.05, 0.17, 0.17, 8), Manifold.cylinder(0.03, 0.15, 0.15, 8).translate((0, 0, 0.05))]
    P.append(_robe_body(True, var + 1).translate((0, 0, zt)).rotate((0, 0, 0)))
    P.append(limb((0, 0, zt + 0.7), (0.02, 0, zt + 0.76), 0.05, 0.04))
    head = [ell((0, 0, 0), (0.055, 0.048, 0.065)), cone((0.03, 0, -0.005), (0.07, 0, -0.012), 0.012, 0.0, 4),
            ell((0.03, 0, 0.045), (0.05, 0.05, 0.03))]                                      # hair mass
    hood = hullof([ell((-0.03, 0, 0.0), (0.075, 0.07, 0.08)), ell((-0.05, 0, -0.07), (0.08, 0.08, 0.05))])
    H = union(head + [hood])
    H = H - union([Manifold.sphere(0.01, 5).translate((0.05, 0.022 * s, 0.015)) for s in (-1, 1)])
    H = H.rotate((0, bow, 0)).translate((0.03, 0, zt + 0.83))
    P.append(H)
    # mourning: hands clasped at the chest / one hand to the brow
    for s in (-1, 1):
        P.append(limb((0.0, 0.12 * s, zt + 0.68), (0.06, 0.14 * s, zt + 0.52), 0.045, 0.04))
    P.append(limb((0.06, 0.14, zt + 0.52), (0.1, 0.04, zt + 0.57), 0.04, 0.03))
    P.append(limb((0.06, -0.14, zt + 0.52), (0.1, -0.04, zt + 0.57), 0.04, 0.03))
    P.append(ell((0.12, 0, zt + 0.58), (0.035, 0.04, 0.05)))
    # tall folded wings rising above the head
    spread = r.uniform(4, 14)
    for s in (-1, 1):
        root = np.array((-0.07, 0.07 * s, zt + 0.66))
        feathers = []
        for i in range(5):
            tip = root + np.array((-0.08 - 0.012 * i, (0.07 + 0.035 * i) * s, 0.37 + 0.03 * (4 - i) - 0.0))
            lo = root + np.array((-0.03, (0.01 + 0.03 * i) * s, -0.02 - 0.06 * i))
            feathers.append(plate([lo, tip, tip + (-0.01, 0.045 * s, -0.03), lo + (0.0, 0.05 * s, 0.0)], 0.012))
        w = union(feathers + [cone(root, root + (-0.1, 0.1 * s, 0.4), 0.035, 0.015, 5), ell(tuple(root), (0.05, 0.05, 0.06))])
        P.append(pivot_rot(w, tuple(root), (spread * s, 0, 0)))
    g = union(P)
    if dmg == "wing":
        g = g - cube((-0.12, 0.14, 1.05), (0.4, 0.3, 0.5), rot=(18, 0, 0)).translate((0, 0, -0.18))
    elif dmg == "head":
        g = g - cube((0.0, 0, 0.99), (0.5, 0.2, 0.2), rot=(0, 14, 0)).translate((0, 0, -0.14))
    return g

# ------------------------------------------------------------------ corbel
def corbel(var=0, dmg=None):
    r = np.random.default_rng(500 + var)
    brow = r.uniform(0.0, 12); mouth = r.uniform(0.07, 0.11); tilt = r.uniform(-10, 10)
    P = [hullof([cube((0.025, 0, 0.08), (0.05, 0.84, 0.76)), cube((0.3, 0, -0.38), (0.08, 0.5, 0.12))])]
    face = [ell((0.32, 0, 0.1), (0.2, 0.3, 0.34)),
            ell((0.44, 0, -0.18), (0.14, 0.2, 0.16)),                                      # chin / jaw
            ell((0.42, 0, 0.0), (0.15, 0.27, 0.2))]
    for s in (-1, 1):
        face.append(ell((0.45, 0.14 * s, 0.22), (0.09, 0.14, 0.055), rot=(-brow * s, 0, 0)))  # heavy brow
        face.append(ell((0.43, 0.2 * s, -0.04), (0.1, 0.1, 0.09)))                          # cheekbone
        face.append(ell((0.3, 0.32 * s, 0.05), (0.04, 0.05, 0.1)))                          # ear
        if var % 2 == 0:
            face.append(cone((0.3, 0.2 * s, 0.38), (0.22, 0.34 * s, 0.7), 0.06, 0.0, 6))   # horns
    face.append(hullof([ball((0.5, 0, 0.17), 0.04), ball((0.62, 0, -0.04), 0.045)]))        # nose
    if var % 2 == 1:
        face.append(ell((0.28, 0, 0.36), (0.19, 0.27, 0.12)))                               # cowl / hair
    F = union(face)
    cut = [Manifold.sphere(0.05, 6).translate((0.56, 0.13 * s, 0.14)) for s in (-1, 1)]       # sunken eyes
    cut.append(ell((0.56, 0, -0.17), (0.1, 0.13, mouth * 1.6)))                              # screaming mouth
    F = F - union(cut)
    F = F.rotate((tilt * 0.3, 0, tilt)).translate((0, 0, 0.0))
    P.append(F)
    for s in (-1, 1):
        for i in range(3):   # teeth
            P.append(cube((0.52, (0.045 * (i - 1)) + 0.0, -0.1 - 0.0), (0.03, 0.025, 0.045)) if s > 0 else cube((0.52, 0.045 * (i - 1), -0.24), (0.03, 0.025, 0.04)))
    g = union(P)
    if dmg == "face":
        g = g - cube((0.65, 0.22, -0.02), (0.5, 0.35, 0.55), rot=(0, 20, 25))
    return g
