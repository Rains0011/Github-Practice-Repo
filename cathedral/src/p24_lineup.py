"""Scratch lineup GLB (render aid only): one master of each kind per variant on a ground plane."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p24_sculpture as P
from geom import ROOT, box, union, textured, export_glb
from gothic import MAT
items = []; x = 0.0
for k, S, n, gap in [("gargoyle", 1.0, 4, 1.8), ("chimera", 0.9, 4, 1.6), ("saint", 1.9, 4, 1.3), ("angel", 1.1, 2, 1.4), ("corbel", 0.5, 4, 0.9)]:
    for v in range(n):
        m = P.master(k, v, 0, None).scale((S, S, S)).rotate((0, 0, -60)).translate((x, 0, 0.3 if k == "corbel" else 0)); items.append(m); x += gap
    x += 0.8
g = box((-2, -2, -0.3), (x, 2, 0))
export_glb({"G": textured(g, MAT["M_Stone_Floor"], 30), "S": textured(union(items), MAT["M_Stone_Trim_Carved"], 35)}, os.path.join(ROOT, "builds/renders/scratch_p24_lineup.glb"))
print(x)
