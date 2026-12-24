#!/usr/bin/env python3
"""Close the slits seen from inside a cut car (Blender, 2026-12-24): rays from the seats that go through a gap reach
the back of an outer panel, which the game does not draw, so the road shows. Those triangles are added again,
turned over, to a black group with room (same tag bone), in place in groups/*.npz.

    blender -b --factory-startup -P tools/import/ferme_jours.py -- <groups> <body group>:<verts>:<tris> <door group>:<verts>:<tris> [--dry-run]
"""
import glob
import os
import sys

import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
g, room = a[0], [x.split(":") for x in a[1:3]]
dry = "--dry-run" in a
D = {os.path.basename(f)[:-4]: dict(np.load(f)) for f in glob.glob(g + "/*.npz")}
names = [n for n in D if n not in ("glass", "lens_r")]


def scene():
    P, T, src, o = [], [], [], 0
    for n in names:
        d = D[n]
        P.append(d["pos"]); T.append(d["idx"].astype(int) + o); src += [(n, i) for i in range(len(d["idx"]))]; o += len(d["pos"])
    P, T = np.concatenate(P), np.concatenate(T)
    return P, T, src, BVHTree.FromPolygons([V(p) for p in P.tolist()], T.tolist())


def look(b, eyes, step):
    """Triangles whose back is the first thing behind a gap; count of open rays."""
    hit, n = set(), 0
    for eye in eyes:
        for pi in np.radians(np.arange(-80, -12, step)):
            for ya in np.radians(np.arange(-130, 130, step)):
                d, e, first = V((np.cos(pi) * np.sin(ya), np.cos(pi) * np.cos(ya), np.sin(pi))), V(eye), []
                for _ in range(24):
                    h, nr, k, t = b.ray_cast(e, d)
                    if h is None:
                        n += 1
                        hit.update(first[-1:])      # the outermost skin closes the gap without showing in the cabin
                        break
                    if nr.dot(d) < 0:
                        break
                    first.append(k)
                    e = h + d * 1e-4
    return hit, n


eyes = [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.37, -.18, .62), (.37, -.05, .60), (.30, -.10, .55), (.42, -.25, .66))]
P, T, src, b = scene()
hit, n = look(b, eyes, 0.7)
print("open rays before", n, "triangles", len(hit))
for (grp, vb, tb), door in zip(room, (False, True)):
    add = []
    for k in sorted(hit):
        s, i = src[k]
        tag = str(D[s]["tags"][D[s]["tag"][D[s]["idx"][i][0]]])
        if ("door" in tag) == door:
            add.append((T[k], tag.partition("@")[2]))
    if not add:
        continue
    d = D[grp]
    tags = [str(t) for t in d["tags"]]
    pos, nrm, uv, tg, idx = [], [], [], [], []
    base = len(d["pos"])
    for t, part in add:
        w = "black@" + part
        if w not in tags:
            tags.append(w)
        q = P[t[::-1]]
        nn = np.cross(q[1] - q[0], q[2] - q[0])
        nn /= np.linalg.norm(nn) + 1e-12
        q = q + nn * 0.001      # clear of the panel itself
        idx.append([base + len(pos) + j for j in range(3)])
        pos += list(q); nrm += [nn] * 3; uv += [d["uv"][0]] * 3; tg += [tags.index(w)] * 3
    d["pos"] = np.concatenate([d["pos"], np.array(pos)]).astype(d["pos"].dtype)
    d["nrm"] = np.concatenate([d["nrm"], np.array(nrm)]).astype(d["nrm"].dtype)
    d["uv"] = np.concatenate([d["uv"], np.array(uv)]).astype(d["uv"].dtype)
    d["tag"] = np.concatenate([d["tag"], np.array(tg)]).astype(d["tag"].dtype)
    d["idx"] = np.concatenate([d["idx"], np.array(idx)]).astype(d["idx"].dtype)
    d["tags"] = np.array(tags)
    print(grp, "+", len(add), "->", len(d["pos"]), "verts", len(d["idx"]), "tris (room", vb, tb + ")")
    assert len(d["pos"]) <= int(vb) and len(d["idx"]) <= int(tb), grp
    if not dry:
        np.savez(f"{g}/{grp}.npz", **d)
P, T, src, b = scene()
print("open rays after", look(b, eyes, 0.7)[1], "of the same view; finer:", look(b, eyes[:2], 0.31)[1])
