#!/usr/bin/env python3
"""Cut a built car's meshlets again, in place, so no triangle names a vertex more than 31 places
behind its meshlet's newest one (every stock car keeps this; a build that did not hung the PS5's
geometry engine). A vertex further back is listed again; a meshlet that then passes 128 vertices is
split, both halves keeping its sphere, cone and bone word.

  python tools/import/fix_reuse_window.py <archive> <row start> <raw export> <stock raw export>
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
from vehfmt import load, phys, ptr, u32  # noqa: E402

WINDOW, LIMIT = 31, 128


def place(held, t):
    again = set()
    while True:
        v, at = list(held), []
        for x in t:
            lo = len(held) if x in again else 0
            p = next((i for i in range(len(v) - 1, lo - 1, -1) if v[i] == x), None)
            if p is None:
                v.append(x)
                p = len(v) - 1
            at.append(p)
        far = [x for x, p in zip(t, at) if len(v) - 1 - p > WINDOW]
        if not far:
            return v, at
        again.add(far[0])


def recut(triangles):
    out, v, tr = [], [], []
    for t in triangles:
        nv, at = place(v, t)
        if len(tr) == LIMIT or len(nv) > LIMIT:
            out.append((v, tr))
            tr = []
            nv, at = place([], t)
        v = nv
        tr.append(at)
    return out + [(v, tr)]


def rebuild(g):
    recs, tris, verts, bones = [], [], [], []
    for m in g.meshlets:
        old = [tuple(int(x) for x in t) for t in g.triangles[m.first_triangle:m.first_triangle + m.nt]]
        for v, tr in recut(old):
            recs.append(((len(v) - 1) | (len(tr) - 1) << 7 | m.words[0] & 0xFFFFC000,
                         (len(verts) & 0xFFFF) | (len(tris) & 0xFFFF) << 16, m.words[2], m.words[3]))
            tag = (len(recs) - 1 & 0x7FF) << 21
            tris += [a | b << 7 | c << 14 | tag for a, b, c in tr]
            verts += v
            bones.append(m.bone_word)
    assert len(verts) <= 0xFFFF and len(tris) == len(g.triangles)
    head = struct.unpack_from("<I", g.index_data)[0]
    pairs = lambda a: struct.pack(f"<{len(a) + len(a) % 2}H", *a, *[0] * (len(a) % 2))
    d = struct.pack("<3I", head & 0xFFFF0000 | len(recs), len(tris), len(verts))
    d += b"".join(struct.pack("<4I", *r) for r in recs) + struct.pack(f"<{len(tris)}I", *tris) + pairs(verts)
    if g.has_bone_words:
        d += pairs(bones)
    return d + bytes(-len(d) % 16), len(recs), len(verts)


archive, start, built, stock = sys.argv[1], int(sys.argv[2], 0), load(sys.argv[3]), load(sys.argv[4])
f = np.memmap(archive, dtype=np.uint8, mode="r+")
v_at = start + 0x10
p_at = v_at + len(built.v)
assert bytes(f[v_at:p_at]) == built.v and bytes(f[p_at:p_at + len(built.p)]) == built.p, "raw export is not of this archive"
slots = {(m.level, m.index, g.index): (g.index_at, len(g.index_data)) for m in stock.models for g in m.geometries}
changed = 0
for m in built.models:
    for g in m.geometries:
        if all((np.maximum.accumulate(t.max(1)) - t.min(1) <= WINDOW).all() for t in local) if (local := [
                np.stack([(w := np.frombuffer(g.index_data, "<u4")[3 + 4 * len(g.meshlets) + k.first_triangle:][:k.nt].astype(int)) & 127,
                          w >> 7 & 127, w >> 14 & 127], 1) for k in g.meshlets]) else True:
            continue
        data, n, entries = rebuild(g)
        at, room = slots[m.level, m.index, g.index]
        assert at == g.index_at, "index data moved"
        assert len(data) <= room, f"{m.index}.{g.index}: {len(data)} bytes, room for {room}"
        rec = ptr(built.v, g.at + 0x40)
        ib = ptr(built.v, rec)
        assert phys(built.v, ib + 0x18) == g.index_at and u32(built.v, ib + 8) * 4 == len(g.index_data)
        last = u32(built.v, rec + 0x0C)
        assert last >> 8 & 0xFFFF == struct.unpack_from("<3I", g.index_data)[2]
        block = data + bytes(max(0, len(g.index_data) - len(data)))
        f[p_at + at:p_at + at + len(block)] = np.frombuffer(block, np.uint8)
        f[v_at + ib + 8:v_at + ib + 12] = np.frombuffer(struct.pack("<I", len(data) // 4), np.uint8)
        f[v_at + rec + 8:v_at + rec + 10] = np.frombuffer(struct.pack("<H", n), np.uint8)
        f[v_at + rec + 12:v_at + rec + 16] = np.frombuffer(struct.pack("<I", last & 0xFF0000FF | entries << 8), np.uint8)
        changed += 1
        print(f"  {m.index}.{g.index}: {len(g.meshlets)} -> {n} meshlets, vertex list {entries}, {len(data)}/{room} bytes")
f.flush()
print(f"{changed} geometries cut again")
