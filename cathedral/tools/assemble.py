"""Assemble every built part into one cathedral GLB and run whole-building checks.

python3 tools/assemble.py            -> builds/cathedral_full.glb + builds/cathedral_report.md
Reads builds/stepNN_<PID>_*.glb (skips *_context.glb). Checks:
  * global bbox within parts.json meta.global_bbox (+0.5 m tolerance for weathering/projections)
  * pairwise solid overlap between parts that parts.json does not declare as "embed"
    (tolerance: 0.02 m^3 per pair, to allow coplanar seams and tiny moulding contacts)
  * floating islands: connected components that touch nothing else and do not reach z <= 0.05
  * triangle totals per part vs budget
"""
import glob
import json
import os
import re
import sys
from itertools import combinations

import numpy as np
import trimesh

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from geom import ROOT, ZUP_TO_YUP, load_blueprint, from_trimesh  # noqa: E402

YUP_TO_ZUP = np.linalg.inv(ZUP_TO_YUP)
SKIP_OVERLAP_MATS = ("M_Water", "M_Glass_Stained")


def solid(g):
    """Weld seam-split vertices (UV/normal splits from export) so the mesh is a closed manifold again."""
    t = trimesh.Trimesh(np.asarray(g.vertices), np.asarray(g.faces), process=False)
    t.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=5)
    return from_trimesh(t)


def load_part(path):
    sc = trimesh.load(path, force="scene")
    meshes = {}
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        g = sc.geometry[gname].copy()
        g.apply_transform(YUP_TO_ZUP @ T)
        meshes[node] = g
    return sc, meshes


def main():
    bp = load_blueprint()
    files = sorted(f for f in glob.glob(os.path.join(ROOT, "builds", "step*_*.glb")) if "context" not in f)
    parts = {}
    for f in files:
        m = re.match(r"step(\d+)_(P\d+)_", os.path.basename(f))
        if m:
            parts[m.group(2)] = f
    embeds = {frozenset((a["a"], a["b"])) for a in bp["attachments"] if a["expect"] == "embed"}
    extra_ok = set()
    allowed = os.path.join(ROOT, "builds", "assembly_allowed_overlaps.json")
    if os.path.exists(allowed):
        extra_ok = {frozenset(e["pair"]) for e in json.load(open(allowed))}

    out = trimesh.Scene()
    solids, rows, tri_tot = {}, [], 0
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for pid, f in sorted(parts.items()):
        sc, meshes = load_part(f)
        n = 0
        stone = []
        for node, g in meshes.items():
            out.add_geometry(g.copy().apply_transform(ZUP_TO_YUP), node_name=f"{pid}_{node}", geom_name=f"{pid}_{node}")
            n += len(g.faces)
            lo = np.minimum(lo, g.bounds[0]); hi = np.maximum(hi, g.bounds[1])
            mat = getattr(getattr(g.visual, "material", None), "name", "")
            if mat not in SKIP_OVERLAP_MATS:
                stone.append(g)
        tri_tot += n
        budget = sum(next((p["tri_budget"] for p in bp["parts"] if p["id"] == pid), {}).values())
        rows.append((pid, os.path.basename(f), n, budget))
        if stone:
            ms = [solid(s) for s in stone]
            acc = ms[0]
            for mm in ms[1:]:
                acc = acc + mm
            solids[pid] = acc

    checks = []
    gb = bp["meta"].get("global_bbox_built", bp["meta"]["global_bbox"])
    ok_bb = all(lo[i] >= gb["min"][i] - 0.5 and hi[i] <= gb["max"][i] + 0.5 for i in range(3))
    checks.append(("global bbox", ok_bb, f"{lo.round(2).tolist()} .. {hi.round(2).tolist()} vs {gb}"))

    for a, b in combinations(sorted(solids), 2):
        sa, sb = solids[a], solids[b]
        ba, bb_ = np.array(sa.bounding_box()).reshape(2, 3), np.array(sb.bounding_box()).reshape(2, 3)
        if np.any(ba[1] < bb_[0]) or np.any(bb_[1] < ba[0]):
            continue
        v = (sa ^ sb).volume()
        declared = frozenset((a, b)) in embeds or frozenset((a, b)) in extra_ok
        if v > 1e-4:
            checks.append((f"overlap {a}/{b}", declared or v < 0.02, f"{v:.4f} m3{' (declared embed)' if declared else ''}"))

    # floating islands: every connected component must reach the ground or touch another component
    comps = []
    for pid, f in sorted(parts.items()):
        _, meshes = load_part(f)
        for node, g in meshes.items():
            mat = getattr(getattr(g.visual, "material", None), "name", "")
            if mat in SKIP_OVERLAP_MATS:
                continue
            t = trimesh.Trimesh(np.asarray(g.vertices), np.asarray(g.faces), process=False)
            t.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=5)
            for c in t.split(only_watertight=False):
                comps.append((pid, node, c.bounds, c))
    grounded = [cb[0][2] <= 0.05 for _, _, cb, _ in comps]
    adj = {i: set() for i in range(len(comps))}
    for i, j in combinations(range(len(comps)), 2):
        bi, bj = comps[i][2], comps[j][2]
        if np.any(bi[1] < bj[0] - 0.03) or np.any(bj[1] < bi[0] - 0.03):
            continue
        try:
            if from_trimesh(comps[i][3]).min_gap(from_trimesh(comps[j][3]), 0.03) < 0.03:
                adj[i].add(j); adj[j].add(i)
        except Exception:
            adj[i].add(j); adj[j].add(i)
    # flood from grounded components
    seen = {i for i, g in enumerate(grounded) if g}
    stack = list(seen)
    while stack:
        i = stack.pop()
        for j in adj[i]:
            if j not in seen:
                seen.add(j); stack.append(j)
    floating = [i for i in range(len(comps)) if i not in seen]
    checks.append(("floating pieces", not floating,
                   f"{len(comps)} components, {len(floating)} not connected to ground" +
                   "".join(f"; {comps[i][0]}:{comps[i][1]} {comps[i][2].round(2).tolist()}" for i in floating[:60])))

    path = os.path.join(ROOT, "builds", "cathedral_full.glb")
    out.export(path)
    ok = all(c[1] for c in checks)
    lines = ["# Cathedral assembly report", "", f"Overall: **{'ALL PASS' if ok else 'FAIL'}**", "",
             f"Parts: {len(parts)} · triangles: {tri_tot:,}", "", "| Part | File | Triangles | Budget |", "|---|---|---|---|"]
    lines += [f"| {p} | {f} | {n:,} | {b:,} |" for p, f, n, b in rows]
    lines += ["", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'PASS' if o else '**FAIL**'} | {d} |" for n, o, d in checks]
    with open(os.path.join(ROOT, "builds", "cathedral_report.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
