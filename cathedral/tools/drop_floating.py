"""Second settle pass: exact (manifold min_gap) vertical moves for floating fragments in the assembly report.

Resting props (P26 rubble / pews / bones / coffin parts): dropped straight down, lowest first, until they touch the
floor, walls, piers or already-settled props (gap <= 2 mm), at most MAX_DROP.
Hanging carvings under vaults (P24 corbel bosses): raised until they touch the P09 vault.
Anything else under DEL_VOL m3 is deleted. Logs to builds/drop_floating_log.json.

Run after tools/settle_floating.py, then re-run tools/assemble.py.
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
sys.path.insert(0, os.path.join(ROOT, "src"))
from prune_floating import parse_report, face_labels  # noqa: E402
from assemble import load_part, solid  # noqa: E402
from geom import from_trimesh  # noqa: E402

MAX_DROP = 0.6
DEL_VOL = 0.002
GAP = 0.002


def part_path(pid):
    return [p for p in glob.glob(os.path.join(ROOT, "builds", f"step*_{pid}_*.glb")) if "context" not in p][0]


def find(m, lab, lo, hi):
    v = np.asarray(m.vertices)
    for c in np.unique(lab):
        fm = lab == c
        vv = v[m.faces[fm].ravel()]
        if np.all(np.abs(vv.min(0) - lo) < 0.03) and np.all(np.abs(vv.max(0) - hi) < 0.03):
            return fm
    return None


def search(L, others, sign, limit):
    """largest move d in [0, limit] along sign*Z keeping gap > GAP; returns d (touching) or None."""
    def gap(d):
        M = L.translate((0, 0, sign * d))
        return min(M.min_gap(o, 1.0) for o in others)
    if gap(limit) > GAP:
        return None
    a, b = 0.0, limit
    for _ in range(26):
        mid = (a + b) / 2
        if gap(mid) > GAP:
            a = mid
        else:
            b = mid
    return a


def near(solids, box, pad=1.0):
    lo, hi = box[0] - pad, box[1] + pad
    out = []
    for s in solids:
        bb = np.array(s.bounding_box())
        if np.all(bb[3:] >= lo) and np.all(bb[:3] <= hi):
            out.append(s)
    return out


def main():
    items = parse_report(os.path.join(ROOT, "builds", "cathedral_report.md"))
    items.sort(key=lambda t: t[2][2])  # lowest first
    statics = []
    for pid in ("P01", "P06", "P07", "P08", "P11", "P15", "P20", "P25", "P23"):
        _, ms = load_part(part_path(pid))
        statics += [solid(m) for m in ms.values()]
    _, vault = load_part(part_path("P09"))
    vaults = [solid(m) for m in vault.values()]
    scenes, log = {}, []
    pending = list(items)
    for pid, node, lo, hi in items:
        pending = [it for it in pending if not (it[0] == pid and it[1] == node and np.allclose(it[2], lo))]
        if pid not in scenes:
            scenes[pid] = (part_path(pid), trimesh.load(part_path(pid), force="scene"))
        path, sc = scenes[pid]
        T, g = sc.graph[node]
        m = sc.geometry[g]
        lab, w = face_labels(m)
        fm = find(m, lab, lo, hi)
        if fm is None:
            log.append(f"{pid}:{node} {lo.tolist()}: not found")
            continue
        L = from_trimesh(trimesh.Trimesh(w.vertices, w.faces[fm], process=False))
        vol = L.volume()
        box = (lo, hi)
        if pid == "P26":
            # everything of P26 except this fragment, as currently settled
            mine = []
            for n2 in sc.graph.nodes_geometry:
                m2 = sc.geometry[sc.graph[n2][1]]
                lab2, w2 = (lab, w) if n2 == node else face_labels(m2)
                drop2 = fm.copy() if n2 == node else np.zeros(len(m2.faces), bool)
                for it in pending:  # not-yet-settled fragments are not supports
                    if it[0] == "P26" and it[1] == n2:
                        f2 = find(m2, lab2, it[2], it[3])
                        if f2 is not None:
                            drop2 |= f2
                t = trimesh.Trimesh(w2.vertices, w2.faces[~drop2], process=False)
                if len(t.faces):
                    mine.append(solid(t))
            others = near(statics + mine, box)
            d = search(L, others, -1, MAX_DROP)
            sign = -1
        elif pid == "P24":
            d = search(L, near(vaults, box), +1, MAX_DROP)
            sign = +1
        else:
            d = None
            sign = 0
        if d is not None:
            vidx = np.unique(m.faces[fm].ravel())
            nv = np.asarray(m.vertices).copy()
            nv[vidx, 2] += sign * d
            m.vertices = nv
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: moved {sign * d:+.3f} m in z")
        elif vol < DEL_VOL:
            sc.geometry[g] = m.submesh([np.nonzero(~fm)[0]], append=True)
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: removed ({vol:.5f} m3)")
        else:
            log.append(f"{pid}:{node} {np.round(lo, 2).tolist()}: LEFT ({vol:.4f} m3)")
    for pid, (path, sc) in scenes.items():
        sc.export(path)
    print("\n".join(log))
    json.dump(log, open(os.path.join(ROOT, "builds", "drop_floating_log.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
