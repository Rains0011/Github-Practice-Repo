"""Settle small floating fragments listed by tools/assemble.py onto what they should rest on.

For every fragment in the "floating pieces" row of builds/cathedral_report.md:
  * cast rays from its vertices against the whole building (excluding the fragment itself) in
    -Z (resting props), +Z (hanging cages), and +-X / +-Y (pieces standing proud of a face);
  * move it by the shortest hit distance (minus a 2 mm embed) if that distance is <= MAX_MOVE;
  * otherwise delete it if it is tiny (< DEL_VOL m3), else report it.
Vertices of glTF nodes are stored in church Z-up metres (node matrix = Z-up -> Y-up rotation), so
translations are applied to the vertex data directly; UVs and materials are kept.

Run: python3 tools/settle_floating.py   (then re-run tools/assemble.py)
"""
import glob
import json
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from prune_floating import parse_report, face_labels  # noqa: E402

MAX_MOVE = 0.15
DEL_VOL = 0.002
EMBED = 0.002
DIRS = [(0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]


def part_path(pid):
    return [p for p in glob.glob(os.path.join(ROOT, "builds", f"step*_{pid}_*.glb")) if "context" not in p][0]


def main():
    items = parse_report(os.path.join(ROOT, "builds", "cathedral_report.md"))
    pids = sorted({p for p, *_ in items})
    scenes = {}
    # global ray mesh (Z-up), remembering the face range of each (part, node)
    verts, faces, ranges, off_v, off_f = [], [], {}, 0, 0
    for path in sorted(glob.glob(os.path.join(ROOT, "builds", "step*_P*_*.glb"))):
        if "context" in path:
            continue
        pid = os.path.basename(path).split("_")[1]
        sc = trimesh.load(path, force="scene")
        if pid in pids:
            scenes[pid] = (path, sc)
        for node in sc.graph.nodes_geometry:
            T, g = sc.graph[node]
            m = sc.geometry[g]
            if any(s in m.visual.material.name for s in ("M_Glass", "M_Water")) if hasattr(m.visual, "material") else False:
                continue
            v = np.asarray(m.vertices)  # already Z-up (see module doc)
            verts.append(v)
            faces.append(np.asarray(m.faces) + off_v)
            ranges[(pid, node)] = off_f
            off_v += len(v)
            off_f += len(m.faces)
    W = trimesh.Trimesh(np.vstack(verts), np.vstack(faces), process=False)
    rays = trimesh.ray.ray_triangle.RayMeshIntersector(W)
    log, changed = [], set()
    for pid, node, lo, hi in items:
        path, sc = scenes[pid]
        T, g = sc.graph[node]
        m = sc.geometry[g]
        lab, welded = face_labels(m)
        v = np.asarray(m.vertices)
        hit = None
        for c in np.unique(lab):
            fm = lab == c
            vv = v[m.faces[fm].ravel()]
            if np.all(np.abs(vv.min(0) - lo) < 0.03) and np.all(np.abs(vv.max(0) - hi) < 0.03):
                hit = fm
                break
        if hit is None:
            log.append(f"{pid}:{node} {lo}: no matching component")
            continue
        own = set((ranges[(pid, node)] + np.nonzero(hit)[0]).tolist())
        vidx = np.unique(m.faces[hit].ravel())
        pts = v[vidx]
        if len(pts) > 400:
            pts = pts[np.random.default_rng(0).choice(len(pts), 400, replace=False)]
        best = None
        for d in DIRS:
            d = np.array(d, float)
            o = pts + d * 1e-4
            loc, ri, ti = rays.intersects_location(o, np.tile(d, (len(o), 1)), multiple_hits=True)
            if len(loc) == 0:
                continue
            keep = np.array([t not in own for t in ti])
            if not keep.any():
                continue
            dist = np.einsum("ij,j->i", loc[keep] - o[ri[keep]], d)
            dist = dist[dist > -1e-6]
            if len(dist) and (best is None or dist.min() < best[0]):
                best = (float(dist.min()), d)
        vol = abs(trimesh.Trimesh(welded.vertices, welded.faces[hit], process=False).volume)
        if best is not None and best[0] <= MAX_MOVE:
            shift = best[1] * max(best[0] + EMBED, 0)
            newv = v.copy()
            newv[vidx] += shift
            m.vertices = newv
            changed.add(pid)
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: moved {best[0]:.3f} m along {best[1].astype(int).tolist()}")
        elif vol < DEL_VOL:
            keep = np.nonzero(~hit)[0]
            sc.geometry[g] = m.submesh([keep], append=True)
            changed.add(pid)
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: removed ({vol:.5f} m3, nearest {best[0] if best else None})")
        else:
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: LEFT ({vol:.4f} m3, nearest {best[0] if best else None})")
    for pid in changed:
        path, sc = scenes[pid]
        sc.export(path)
    print("\n".join(log))
    json.dump(log, open(os.path.join(ROOT, "builds", "settle_floating_log.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
