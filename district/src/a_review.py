"""Group A review assemblies: builds/review/A_facade.glb and A_lineup.glb (needs a_walls.py output)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dkit
from dkit import assemble, place_matrix as pm, DROOT

R = os.path.join(DROOT, "builds", "review")
W = 12.0
P = []
ground = ["Wall_Door_3m_G", "Wall_Window_3m_G", "Wall_Window_3m_G", "Wall_Door_3m_G"]
for i, g in enumerate(ground):
    P.append((g, pm(3 * i)))
    for z in (4.5, 8.0):
        P.append(("Wall_Window_3m_U", pm(3 * i, 0, z)))
    P.append(("Trim_Plinth_3m", pm(3 * i)))
    P.append(("Trim_Cornice_3m", pm(3 * i, 0, 11.5)))
    for z in (4.5, 8.0):
        P.append(("Trim_String_3m", pm(3 * i, 0, z)))
for z, h in ((0, "G"), (4.5, "U"), (8.0, "U")):
    P.append((f"Corner_Out_{h}", pm(0, 0, z)))
    P.append((f"Corner_Out_{h}", pm(W + 0.5, 0.5, z, 90)))
for pid, z in (("Trim_Plinth_CornerOut", 0), ("Trim_String_CornerOut", 4.5), ("Trim_String_CornerOut", 8.0), ("Trim_Cornice_CornerOut", 11.5)):
    P.append((pid, pm(0, 0, z)))
    P.append((pid, pm(W + 0.5, 0.5, z, 90)))
assemble(P, os.path.join(R, "A_facade.glb"))

L = []
x = 0.0
for pid, sp in dkit.SPEC.items():
    if sp["group"] != "A":
        continue
    w = sp["size_m"][0]
    off = 0.7 if "Corner" in pid else 0.0
    L.append((pid, pm(x + off, 0, 0)))
    x += w + off + 1.0
assemble(L, os.path.join(R, "A_lineup.glb"))
print("lineup width", x)
json.dump({"w": x}, open("/tmp/claude-0/s/134267433131/scratchpad/lw.json", "w"))
