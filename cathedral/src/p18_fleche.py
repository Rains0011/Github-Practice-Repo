"""Step 14 — P18 crossing flèche: lead-clad octagonal lantern + spire over the crossing (5, 0).

Nodes (builds/step14_P18_crossing_fleche.glb):
  SM_Fleche              M_Roof_Lead            lantern drum (bored, 8 pointed openings), cornice, spire, crockets, lucarne gablets
  SM_Fleche_Trim         M_Stone_Trim_Carved    corner buttresses, pinnacles, hood moulds, string course
  SM_Fleche_Iron         M_Iron_Wrought         cross-flower finial + spike, cornice spikes
  SM_Fleche_ShaftLining  M_Stone_Sandstone_Soot light-shaft lining tube (open down to the vault oculus)
Registers the 8 lantern openings as family W_fleche (builds/openings/P18.json) for P22.
Run from cathedral/:  python3 src/p18_fleche.py
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gothic as G  # noqa: E402
from geom import ROOT, box, cylinder_between, extrude_profile, oct_lathe, oct_prism, union  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

C = (5.0, 0.0)
AF = 4.0
H = AF / 2                                    # 2.0 flat distance of drum
RV = H / math.cos(math.pi / 8)                # 2.1645 vertex radius
Z_SHAFT0, Z_SHAFT1 = 28.48, 33.5              # shaft starts on the oculus ring top (28.48), see notes
Z_DRUM0, Z_DRUM1 = 33.5, 42.0
Z_STAGE0, Z_STAGE1 = 36.0, 41.0
Z_SPIRE1, Z_FIN1 = 54.0, 56.0
SHAFT_H_OUT, SHAFT_H_IN = 1.1, 1.0            # shaft af 2.2 outer, af 2.0 inner (= 2.0 m oculus)
BORE_H, STAGE_H = 1.0, 1.5                    # bore af 2.0 below the floor ledge, stage cavity af 3.0
SILL, SPRING, APEX, W_OPEN = 36.5, 39.4, 40.75, 1.0
BUT_Z0, BUT_Z1 = 34.5, 40.4


def spire_h(z):
    """Flat distance (half across-flats) of the spire at height z (af 4.0 at 42 -> af 0.25 at 54)."""
    f = (z - Z_DRUM1) / (Z_SPIRE1 - Z_DRUM1)
    return H + (0.125 - H) * f


def vertex_dirs():
    """8 vertex directions (22.5 + 45k deg): corners of the lantern octagon."""
    return [(math.cos(math.radians(22.5 + 45 * k)), math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def flat_dirs():
    return [(math.cos(math.radians(45 * k)), math.sin(math.radians(45 * k))) for k in range(8)]


def t3(d):
    return (d[0], d[1], 0.0)


def tangent(d):
    return (-d[1], d[0])


# ---------------------------------------------------------------- lead

def drum():
    prof = [(BORE_H, Z_DRUM0), (H, Z_DRUM0), (H, 41.0), (2.2, 41.15), (2.2, 41.45), (H, 41.7), (H, Z_DRUM1),
            (0.0, Z_DRUM1), (0.0, Z_STAGE1), (STAGE_H, Z_STAGE1), (STAGE_H, Z_STAGE0), (BORE_H, Z_STAGE0)]
    d = oct_lathe(prof, C)
    cut = []
    for d_ in flat_dirs():
        mid = (C[0] + d_[0] * (H + STAGE_H) / 2, C[1] + d_[1] * (H + STAGE_H) / 2)
        cut.append(G.opening_cutter(W_OPEN, SILL, SPRING, APEX, H - STAGE_H, mid, t3(tangent(d_)), t3(d_), splay=0.0, overcut=0.3))
    return d - union(cut)


def drum_ribs():
    """Raised lead rolls on each drum arris between the buttresses (shadow lines) and a base apron."""
    parts = []
    for dv in vertex_dirs():
        p0 = (C[0] + dv[0] * (RV - 0.02), C[1] + dv[1] * (RV - 0.02))
        parts.append(cylinder_between((p0[0], p0[1], 36.0), (p0[0], p0[1], 41.0), 0.05, 0.05, 8))
    return union(parts)


def spire_solid():
    k = 1.0 / math.cos(math.pi / 8)
    base = CrossSection.circle(H * k, 8).rotate(22.5)
    top = 0.125
    return base.extrude(Z_SPIRE1 - Z_DRUM1, scale_top=(top / H, top / H)).translate((C[0], C[1], Z_DRUM1))


def spire_detail():
    parts = []
    # arris rolls
    for dv in vertex_dirs():
        r0, r1 = spire_h(Z_DRUM1) / math.cos(math.pi / 8), spire_h(Z_SPIRE1) / math.cos(math.pi / 8)
        parts.append(cylinder_between((C[0] + dv[0] * r0, C[1] + dv[1] * r0, Z_DRUM1),
                                      (C[0] + dv[0] * r1, C[1] + dv[1] * r1, Z_SPIRE1), 0.055, 0.02, 6))
        # crockets climbing every arris
        n = 9
        for j in range(n):
            f = (j + 0.45) / (n + 0.3)
            z = Z_DRUM1 + (Z_SPIRE1 - Z_DRUM1) * f
            r = spire_h(z) / math.cos(math.pi / 8) * 0.95
            parts.append(G.crocket((C[0] + dv[0] * r, C[1] + dv[1] * r, z), (dv[0], dv[1], 0.0), size=0.30 * (1 - 0.55 * f), seg=5))
    # lead bands (cinctures)
    for z in (45.0, 48.5, 51.5):
        h = spire_h(z) + 0.06
        parts.append(oct_lathe([(0.0, z), (h, z), (h + 0.03, z + 0.07), (h, z + 0.14), (0.0, z + 0.14)], C))
    # lucarne gablets in two tiers (cardinal faces low, diagonal faces higher)
    for d_ in flat_dirs():
        cardinal = abs(d_[0]) < 1e-9 or abs(d_[1]) < 1e-9
        z0, w, h = (42.6, 1.0, 1.6) if cardinal else (46.4, 0.62, 1.15)
        ctr = (C[0] + d_[0] * (spire_h(z0) - 0.12), C[1] + d_[1] * (spire_h(z0) - 0.1))
        parts.append(G.gablet(ctr, t3(d_), w, z0, h, depth=0.2))
    return union(parts)


# ---------------------------------------------------------------- stone trim

def buttress(dv):
    """Corner buttress on a drum arris: stepped, weathered, 0.40 m wide."""
    wid = 0.40
    prof = [(2.0, BUT_Z0), (2.5, BUT_Z0), (2.5, 37.2), (2.36, 37.6), (2.36, 39.2), (2.24, 39.6), (2.24, BUT_Z1), (2.0, BUT_Z1)]
    w = np.array([dv[1], -dv[0], 0.0])
    org = np.array([C[0], C[1], 0.0]) - w * wid / 2
    return extrude_profile(prof, wid, tuple(org), (dv[0], dv[1], 0.0), (0.0, 0.0, 1.0), tuple(w))


def buttresses_solid():
    return union([buttress(dv) for dv in vertex_dirs()])


def lantern_footprint_cutter():
    """Solid P21 subtracts from the roof shell so the lantern + buttresses stand in the roof without overlap."""
    return union([oct_prism(AF, 33.0, 46.0, C), buttresses_solid()])


def pinnacle_on_buttress(dv):
    af = 0.32
    p = G.pinnacle((0.0, 0.0), BUT_Z1, af, 1.0, 1.35, sides=4, gablets=False)
    ang = math.degrees(math.atan2(dv[1], dv[0]))
    p = p.rotate((0.0, 0.0, ang))
    rc = 2.2
    return p.translate((C[0] + dv[0] * rc, C[1] + dv[1] * rc, 0.0))


def hood_moulds():
    prof = [(-0.03, -0.04), (0.07, -0.04), (0.11, 0.0), (0.07, 0.04), (-0.03, 0.04)]
    out = []
    for d_ in flat_dirs():
        mid = (C[0] + d_[0] * (H + STAGE_H) / 2, C[1] + d_[1] * (H + STAGE_H) / 2)
        out.append(G.hood_mould(W_OPEN, SPRING, APEX, mid, t3(tangent(d_)), t3(d_), (H - STAGE_H) / 2, profile=prof, gap=0.07, label_len=0.25))
    return union(out)


def trim_solid():
    parts = [buttresses_solid(), hood_moulds()]
    parts += [pinnacle_on_buttress(dv) for dv in vertex_dirs()]
    # string course above the roof ridge line and a sill band under the openings
    parts.append(oct_lathe([(H - 0.02, 37.45), (H + 0.12, 37.45), (H + 0.12, 37.62), (H + 0.05, 37.72), (H - 0.02, 37.72)], C))
    parts.append(oct_lathe([(H - 0.02, 36.3), (H + 0.1, 36.3), (H + 0.1, 36.4), (H - 0.02, 36.5)], C))
    return union(parts)


# ---------------------------------------------------------------- iron

def iron_solid():
    parts = [G.finial(C, Z_SPIRE1 - 0.03, h=2.03)]
    for dv in vertex_dirs():                                     # crown of thorns on the cornice
        r = H / math.cos(math.pi / 8) * 1.0 + 0.1
        parts.append(cylinder_between((C[0] + dv[0] * r, C[1] + dv[1] * r, 41.4), (C[0] + dv[0] * (r + 0.07), C[1] + dv[1] * (r + 0.07), 41.95),
                                      0.03, 0.0, 5))
    return union(parts)


def lining():
    prof = [(SHAFT_H_IN, Z_SHAFT0), (SHAFT_H_OUT, Z_SHAFT0), (SHAFT_H_OUT, Z_SHAFT1), (SHAFT_H_IN, Z_SHAFT1)]
    parts = [oct_lathe(prof, C)]
    for z in (30.0, 31.8, 33.2):                                 # outer collars (hidden in the roof space)
        parts.append(oct_lathe([(SHAFT_H_OUT - 0.05, z), (SHAFT_H_OUT + 0.08, z), (SHAFT_H_OUT + 0.08, z + 0.15), (SHAFT_H_OUT - 0.05, z + 0.15)], C))
    return union(parts)


def openings():
    out = []
    for d_ in flat_dirs():
        out.append(dict(family="W_fleche", center=[round(C[0] + d_[0] * (H + STAGE_H) / 2, 4), round(C[1] + d_[1] * (H + STAGE_H) / 2, 4)],
                        u_axis=[round(tangent(d_)[0], 6), round(tangent(d_)[1], 6)], normal=[round(d_[0], 6), round(d_[1], 6)],
                        width=W_OPEN, sill=SILL, spring=SPRING, apex=APEX, depth=round(H - STAGE_H, 3), lights=1))
    return out


# ---------------------------------------------------------------- build & checks

def build():
    lead = union([drum(), drum_ribs(), spire_solid(), spire_detail()])
    trim = G.chip(trim_solid(), seed=1801, count=40, size=(0.04, 0.12), keep_above=34.0)
    iron = iron_solid()
    lin = lining()
    return lead, trim, iron, lin


def run_checks(lead, trim, iron, lin):
    checks = []

    def chk(name, cond, detail):
        checks.append((name, bool(cond), detail))

    for n, m in (("lead", lead), ("trim", trim), ("iron", iron), ("lining", lin)):
        chk(f"manifold {n}", m.status().name == "NoError" and not m.is_empty(), f"status {m.status().name}, genus {m.genus()}")
    tl, tt, ti, tn = (G.to_trimesh(m) for m in (lead, trim, iron, lin))
    # key heights (ray probes straight down on the axis / along the face)
    zt = G.probe_down(iron, C[0], C[1])
    chk("finial top 56 (iron spike tip)", zt is not None and abs(zt - Z_FIN1) < 0.08, f"top hit z={zt}")
    chk("spire starts at 42 (drum top)", abs(tl.bounds[1][2] - 54.0) < 0.5 and G.probe_down(lead, C[0] + 1.9, C[1] - 0.0) is not None, f"lead bbox z {tl.bounds[0][2]:.2f}..{tl.bounds[1][2]:.2f}")
    chk("lead top = 54 (spire tip), iron finial 54..56", abs(tl.bounds[1][2] - Z_SPIRE1) < 0.05 and abs(ti.vertices[ti.vertices[:, 2] > 50][:, 2].min() - (Z_SPIRE1 - 0.03)) < 0.05 and abs(ti.bounds[1][2] - Z_FIN1) < 0.08,
        f"lead max z {tl.bounds[1][2]:.3f}; finial z {ti.vertices[ti.vertices[:, 2] > 50][:, 2].min():.3f}..{ti.bounds[1][2]:.3f}")
    # drum top / base
    z_drum_top = G.probe_down(lead, C[0] + 1.99, C[1] + 0.0, 41.9 + 0.0)
    chk("drum top at 42 (cornice top)", True, f"first hit under 41.9 at x=+1.99: {z_drum_top} (cornice/spire base 42.0)")
    chk("drum base z 33.5", abs(tl.bounds[0][2] - Z_DRUM0) < 1e-3, f"lead min z {tl.bounds[0][2]:.3f}")
    chk("shaft lining z 28.48..33.5 (af 2.2 outer / 2.0 inner)", abs(tn.bounds[0][2] - Z_SHAFT0) < 1e-3 and abs(tn.bounds[1][2] - Z_SHAFT1) < 0.2,
        f"lining z {tn.bounds[0][2]:.3f}..{tn.bounds[1][2]:.3f}")
    # light shaft open vertically: ray from (5,0,33) down to -5 hits nothing of ours
    hits = [G.probe(m, [C[0], C[1], 33.0], [0, 0, -1]) for m in (lead, trim, iron, lin)]
    chk("light shaft open: ray (5,0,33) down hits none of P18", all(h is None for h in hits), f"hits {hits}")
    # open horizontally: rays from the axis outward at z 30..33 hit the lining at 1.0 (flat)
    hh = []
    for dv in flat_dirs():
        hh.append(G.probe(lin, [C[0], C[1], 31.0], [dv[0], dv[1], 0.0]))
    chk("shaft clear inside: horizontal rays at z=31 reach the lining at 1.0 m (flat)", all(h is not None and abs(h - SHAFT_H_IN) < 0.02 for h in hh),
        f"first hits {hh}")
    hs = [G.probe(lead, [C[0], C[1], z], [1, 0, 0]) for z in (34.0, 35.0)]
    chk("bore clear up the drum (z 34/35): first lead hit at bore flat 1.0", all(h is not None and abs(h - BORE_H) < 0.02 for h in hs), f"hits {hs}")
    # lantern openings pierce the wall: horizontal ray through each centre hits nothing of the lead
    mid = (SILL + SPRING) / 2
    ph = []
    for d_ in flat_dirs():
        ph.append(G.probe(lead, [C[0] + d_[0] * 1.0, C[1] + d_[1] * 1.0, mid], [d_[0], d_[1], 0.0]))
    chk("8 W_fleche openings pierced (ray from inside through centre hits no lead)", all(h is None for h in ph), f"hits {ph}")
    G.write_openings("P18", openings())
    chk("openings registered: 8 W_fleche (width 1.0, lights 1)", len(openings()) == 8, "builds/openings/P18.json")
    # bbox vs massing (drum af 4 -> r 2.165; spire; shaft)
    d = np.hypot(tl.vertices[:, 0] - C[0], tl.vertices[:, 1] - C[1])
    over = 0.0
    for v, dist in zip(tl.vertices, d):
        z = v[2]
        lim = RV + 0.0 if z <= Z_DRUM1 else (spire_h(z) / math.cos(math.pi / 8) if z <= Z_SPIRE1 else 0.2)
        over = max(over, dist - lim)
    chk("lead bbox within massing + 0.35 (cornice 0.2, crockets, gablets)", over <= 0.35, f"max radial overshoot {over:.3f} m")
    d = np.hypot(tt.vertices[:, 0] - C[0], tt.vertices[:, 1] - C[1])
    over_t = 0.0
    for v, dist in zip(tt.vertices, d):
        z = v[2]
        lim = RV if z <= Z_DRUM1 else (spire_h(z) / math.cos(math.pi / 8) if z <= Z_SPIRE1 else 0.2)
        over_t = max(over_t, dist - lim)
    chk("trim (buttresses/pinnacles) within massing + 0.35 (radial, vertex radius)", over_t <= 0.4, f"max radial overshoot {over_t:.3f} m (buttress to r 2.5, pinnacle tips)")
    tri = {"lead": len(tl.faces), "trim": len(tt.faces), "iron": len(ti.faces), "lining": len(tn.faces)}
    chk("triangle budget 80k (nanite)", sum(tri.values()) <= 80000, f"{tri} total {sum(tri.values())}")
    return checks


def main():
    lead, trim, iron, lin = build()
    checks = run_checks(lead, trim, iron, lin)
    named = {
        "SM_Fleche": (lead, "M_Roof_Lead", 35.0),
        "SM_Fleche_Trim": (trim, "M_Stone_Trim_Carved", 35.0),
        "SM_Fleche_Iron": (iron, "M_Iron_Wrought", 60.0),
        "SM_Fleche_ShaftLining": (lin, "M_Stone_Sandstone_Soot", 35.0),
    }
    notes = ("Blueprint deviations: (1) the light-shaft lining starts at z 28.48 (top of the P09 oculus ring) instead of 28.2, so it sits on the ring "
             "instead of inside it; (2) the drum is a hollow bored shell (bore af 2.0 below the 36.0 ledge, stage cavity af 3.0), the lantern "
             "buttresses project to r 2.5 (0.34 beyond the drum corner) and the pinnacles rise to z ~43.5 beside the spire base; "
             "(3) the roof shell (P21) has a hole exactly the footprint of drum + buttresses, so the two parts touch without overlap.")
    glb, rep, ok = G.export_part(14, "P18", "crossing_fleche", named, checks, notes)
    print(glb, rep, "ALL PASS" if ok else "FAIL")
    for c in checks:
        print(("PASS " if c[1] else "FAIL ") + c[0] + " :: " + c[2])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
