#!/usr/bin/env python3
"""The i8's rear "i8" emblem as raised geometry, from the model's own badge quads (2026-12-24):

    blender -b --factory-startup -P tools/import/models/bmw_i8_embleme.py -- <car .glb> <out.npz>

The donor's badge texture is opaque and holds the roundel only, so the letters are cut as shapes: their outlines
in the badge atlas (UV, v down), carried to the body by each quad's own UV mapping, 4 mm thick. Writes "tris"
(n, 3, 3) in the model map's frame (metres, +Y front, Z up)."""
import json
import struct
import sys

import bpy
import mathutils
import numpy as np

src, out = sys.argv[sys.argv.index("--") + 1:][:2]
b = open(src, "rb").read()
n = struct.unpack("<I", b[12:16])[0]
g, B = json.loads(b[20:20 + n]), b[28 + n:]


def acc(i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    dt, k = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
    o, s = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or np.dtype(dt).itemsize * k
    return np.stack([np.frombuffer(B, dt, k, o + j * s) for j in range(a["count"])])


def world(k):
    """A node's matrix in the file's frame (the car sits on the ground through its parents' offset)."""
    o = g["nodes"][k]
    if "matrix" in o:
        m = np.array(o["matrix"], float).reshape(4, 4).T
    else:
        x, y, z, w = o.get("rotation", (0, 0, 0, 1))
        m = np.eye(4)
        m[:3, :3] = np.array(mathutils.Quaternion((w, x, y, z)).to_matrix()) * np.array(o.get("scale", (1, 1, 1)))
        m[:3, 3] = o.get("translation", (0, 0, 0))
    up = next((i for i, a in enumerate(g["nodes"]) if k in a.get("children", [])), None)
    return m if up is None else world(up) @ m


mesh = next(i for i, m in enumerate(g["meshes"]) if "Kit1_Badge" in m["name"])
q = g["meshes"][mesh]["primitives"][0]
W = world(next(i for i, a in enumerate(g["nodes"]) if a.get("mesh") == mesh))
P, U = acc(q["attributes"]["POSITION"]).astype(float), acc(q["attributes"]["TEXCOORD_0"]).astype(float)
print("node matrix", W.round(4).tolist())
P = 100 * (P @ W[:3, :3].T + W[:3, 3])        # 100: "scale" in the map
P = np.c_[-P[:, 0], P[:, 2], P[:, 1]]        # glTF -> model frame (Blender import, then 180 degrees)
rear = (P[:, 1] < -2) & (P[:, 0] > 0.28) & (P[:, 0] < 0.37)
I = acc(q["indices"]).reshape(-1, 3).astype(int)
I = I[rear[I].all(1)]
eight = U[I][:, :, 1].min(1) < 0.5            # the "8" and the "i" are two patches of triangles
SHAPES = (  # (triangles of the patch, outline, holes), thousandths of the atlas
    (I[eight], [(648, 398), (880, 392), (902, 398), (915, 412), (990, 605), (764, 603), (742, 596), (728, 580)],
     [[(747, 437), (868, 437), (886, 476), (770, 476)], [(778, 512), (900, 512), (918, 550), (795, 550)]]),
    (I[~eight], [(588, 638), (815, 625), (845, 632), (862, 652), (990, 990), (785, 990), (752, 980), (733, 958)],
     [[(742, 648), (828, 648), (915, 862), (840, 862)], [(842, 884), (922, 884), (947, 943), (868, 943)]]))
tris = []
for patch, outline, holes in SHAPES:
    s = np.unique(patch)
    A = np.c_[U[s], np.ones(len(s))]
    X, *_ = np.linalg.lstsq(A, P[s], rcond=None)
    print("quad", len(s), "vertices, mapping error mm", (1000 * np.abs(A @ X - P[s]).max()).round(2))
    nrm = np.cross(X[0], X[1])
    nrm /= np.linalg.norm(nrm)
    nrm *= -np.sign(nrm[1])                      # out of the back of the car
    loops = [np.c_[np.array(l) / 1000.0, np.ones(len(l))] @ X for l in [outline, *holes]]
    flat = [p for l in loops for p in l]
    e = [mathutils.Vector(p) for p in flat]
    fill = mathutils.geometry.tessellate_polygon([[mathutils.Vector(p) for p in l] for l in loops])
    top = [(np.array(e[i]) + 0.004 * nrm) for i in range(len(e))]
    low = [(np.array(e[i]) - 0.003 * nrm) for i in range(len(e))]
    for t in fill:
        a = np.array([top[i] for i in t])
        tris.append(a if np.cross(a[1] - a[0], a[2] - a[0]) @ nrm > 0 else a[::-1])
    at = 0
    for li, l in enumerate(loops):
        c = np.mean(l, 0)
        for i in range(len(l)):
            j = (i + 1) % len(l)
            for a in (np.array([top[at + i], low[at + i], low[at + j]]), np.array([top[at + i], low[at + j], top[at + j]])):
                away = a.mean(0) - c
                away = away if li == 0 else -away
                tris.append(a if np.cross(a[1] - a[0], a[2] - a[0]) @ away > 0 else a[::-1])
        at += len(l)
T = np.array(tris)
print("emblem", len(T), "triangles", T.reshape(-1, 3).min(0).round(3), T.reshape(-1, 3).max(0).round(3))
np.savez(out, tris=T)
