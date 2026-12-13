"""Remove small floating fragments listed by tools/assemble.py from the part GLBs.

Reads the "floating pieces" row of builds/cathedral_report.md (part:node [[min],[max]] in church Z-up
metres), finds the matching connected component in that part GLB node and deletes its faces, keeping
UVs, normals and materials of everything else. Only fragments under MAX_VOL m3 are removed (crumbs,
detached cusps, broken finial tips); anything larger is reported and left for a proper fix.

Run after the part scripts and before the final assemble.py:  python3 tools/prune_floating.py
"""
import glob
import json
import os
import re
import sys

import numpy as np
import trimesh
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from geom import ZUP_TO_YUP  # noqa: E402

YUP_TO_ZUP = np.linalg.inv(ZUP_TO_YUP)
MAX_VOL = 0.02
TOL = 0.03


def parse_report(path):
    txt = open(path).read()
    row = next(line for line in txt.splitlines() if line.startswith("| floating pieces"))
    items = re.findall(r"(P\d+):(\S+) \[\[([^\]]+)\], \[([^\]]+)\]\]", row)
    out = []
    for pid, node, lo, hi in items:
        out.append((pid, node, np.array([float(v) for v in lo.split(",")]), np.array([float(v) for v in hi.split(",")])))
    return out


def face_labels(mesh):
    t = trimesh.Trimesh(mesh.vertices.copy(), mesh.faces.copy(), process=False)
    t.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=5)
    f = t.faces
    n = len(t.vertices)
    # vertex-face incidence -> components over vertices, then label faces
    rows = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    cols = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    return lab[f[:, 0]], t


def main():
    items = parse_report(os.path.join(ROOT, "builds", "cathedral_report.md"))
    by_part = {}
    for it in items:
        by_part.setdefault(it[0], []).append(it)
    log = []
    for pid, its in by_part.items():
        path = glob.glob(os.path.join(ROOT, "builds", f"step*_{pid}_*.glb"))
        path = [p for p in path if "context" not in p][0]
        sc = trimesh.load(path, force="scene")
        changed = False
        for node in list(sc.graph.nodes_geometry):
            mine = [it for it in its if it[1] == node]
            if not mine:
                continue
            T, gname = sc.graph[node]
            g = sc.geometry[gname]
            M = YUP_TO_ZUP @ T
            lab, welded = face_labels(g)
            vz = trimesh.transform_points(g.vertices, M)
            drop = np.zeros(len(g.faces), bool)
            for _, _, lo, hi in mine:
                hit = None
                for c in np.unique(lab):
                    fm = lab == c
                    v = vz[g.faces[fm].ravel()]
                    if np.all(np.abs(v.min(0) - lo) < TOL) and np.all(np.abs(v.max(0) - hi) < TOL):
                        hit = fm
                        break
                if hit is None:
                    log.append(f"{pid}:{node} {lo}..{hi}: no matching component (skipped)")
                    continue
                sub = trimesh.Trimesh(welded.vertices, welded.faces[hit], process=False)
                vol = abs(sub.volume)
                if vol > MAX_VOL:
                    log.append(f"{pid}:{node} {lo}..{hi}: {vol:.4f} m3 > {MAX_VOL}, left for a manual fix")
                    continue
                drop |= hit
                log.append(f"{pid}:{node} {lo.round(2).tolist()}..{hi.round(2).tolist()}: removed ({vol:.5f} m3)")
            if drop.any():
                keep = np.nonzero(~drop)[0]
                sc.geometry[gname] = g.submesh([keep], append=True)
                changed = True
        if changed:
            sc.export(path)
    print("\n".join(log))
    json.dump(log, open(os.path.join(ROOT, "builds", "prune_floating_log.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
