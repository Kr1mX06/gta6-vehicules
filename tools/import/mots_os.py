#!/usr/bin/env python3
"""One bone per meshlet, and the meshlet's bone word names it, in place (level 0).

Stock cars name the bone of nearly every one-bone meshlet (Coquette: 989 named, 107 not, all of those but a few
lamps and glass). openrage writes 0xFFFF on slots without weights, and its meshlets run over from one bone to the
next: one held the glass of both front doors. In game (2026-12-24, i8, driver's door open) every stretched sheet
was in such a slot: glass and sill trim had some vertices with the open door and others where the shut door is.
Not proven to be the cause; it is the one difference left with the stock car.

    python tools/import/mots_os.py <archive> <row start> <raw export of the built car> <raw export of the donor> [--dry-run]
"""
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research"))
import vehfmt  # noqa: E402

LAMPS = {0x389206D1, 0x469EBE36, 0x03B27476}    # stock lamps keep 0xFFFF, and nothing on them opens


def split(g, bone):
    """The index data with one bone per meshlet: (bytes, meshlets added)."""
    w = np.frombuffer(g.index_data, "<u4")
    m, t = len(g.meshlets), int(w[1])
    tri = w[3 + 4 * m:3 + 4 * m + t]
    recs, tris, verts, words = [], [], [], []
    for k in g.meshlets:
        x, v = tri[k.first_triangle:k.first_triangle + k.nt], np.array(k.vertices)
        l = np.stack([x & 127, x >> 7 & 127, x >> 14 & 127], 1).astype(int)
        b = bone[v]
        assert (b[l] == b[l][:, :1]).all(), "a triangle spans two bones"
        for q in dict.fromkeys(b.tolist()):
            keep = np.flatnonzero(b == q)
            new = np.full(len(v), -1)
            new[keep] = np.arange(len(keep))
            f = new[l[b[l[:, 0]] == q]]
            assert len(f) and (f >= 0).all()
            r = list(k.words)     # same sphere: it holds the part too
            r[0] = (r[0] & 0xFFFF0000 & ~0x3FFF) | (r[0] & 0xC000) | (len(keep) - 1) | (len(f) - 1) << 7
            r[1] = (len(verts) & 0xFFFF) | (len(tris) & 0xFFFF) << 16
            tag = len(recs)
            tris += [int(a | c << 7 | d << 14 | (tag & 0x7FF) << 21) for a, c, d in f]
            verts += v[keep].tolist()
            recs.append(r)
            words.append(q)
    if len(verts) & 1:
        verts.append(0)
        n = len(verts) - 1
    else:
        n = len(verts)
    out = struct.pack("<3I", int(w[0]) & ~0xFFFF | len(recs), t, n)
    out += np.array(recs, "<u4").tobytes() + np.array(tris, "<u4").tobytes() + np.array(verts, "<u2").tobytes()
    out += np.array(words, "<u2").tobytes()
    return out + bytes(-len(out) % 16), len(recs) - m


def place(slots, live, n):
    """Start of a free gap of n bytes inside one stock slot (smallest that fits)."""
    best = None
    for s, e in slots:
        p = s
        for x, y in sorted((x, y) for x, y, _ in live if x < e and y > s) + [(e, e)]:
            q = (p + 255) & ~255
            if x - q >= n and (best is None or x - q < best[0]):
                best = (x - q, q)
            p = max(p, y)
    assert best, "no free gap"
    return best[1]


def main():
    archive, start = sys.argv[1], int(sys.argv[2], 0)
    dry = "--dry-run" in sys.argv
    car, stock = vehfmt.load(sys.argv[3]), vehfmt.load(sys.argv[4])
    slots = [(a, a + n) for m in stock.models for g in m.geometries
             for a, n in ((g.data_at, len(g.data)), (g.index_at, len(g.index_data)))]
    live = [(a, a + n, g) for m in car.models for g in m.geometries
            for a, n in ((g.data_at, len(g.data)), (g.index_at, len(g.index_data)))]
    with open(archive, "rb" if dry else "r+b") as f:
        f.seek(start + 0x10)
        assert f.read(len(car.v)) == car.v, "archive and export differ"
        phys = start + 0x10 + len(car.v)
        for m in car.models:
            for g in m.geometries:
                j = g.joints(20)
                if m.level or g.count < 10 or j is None or not g.has_bone_words or g.shader_hash in LAMPS:
                    continue
                w = g.weights(16)
                if w is not None and not (w[:, 0] == 255).all():
                    print(f"M{m.index}g{g.index}: weighted, left alone")
                    continue
                new, more = split(g, j[:, 0] & 0xFFF)
                a, z = g.index_at, g.index_at + len(new)
                if len(new) > len(g.index_data) and not (any(s <= a and z <= e for s, e in slots) and not any(
                        s < z and a < e for s, e, h in live if h is not g or s != a)):    # full: move to a free gap
                    a = place(slots, live, len(new))
                    z = a + len(new)
                    live.append((a, z, g))
                    print(f"M{m.index}g{g.index}: index data moved {g.index_at:#x} -> {a:#x}")
                assert len(new) <= len(g.index_data) or any(s <= a and z <= e for s, e in slots), f"no room {m.index}.{g.index}"
                assert not any(s < z and a < e for s, e, h in live if h is not g or s != a), f"overlap {m.index}.{g.index}"
                rec = vehfmt.ptr(car.v, g.at + 0x40)
                ib = vehfmt.ptr(car.v, rec)
                old = vehfmt.u32(car.v, rec + 8)
                assert old & 0xFFFF == len(g.meshlets) and vehfmt.u32(car.v, ib + 8) * 4 == len(g.index_data)
                print(f"M{m.index}g{g.index}: {len(g.meshlets)} meshlets, {more} added, {len(g.index_data)} -> {len(new)} bytes")
                if dry:
                    continue
                f.seek(phys + a)
                f.write(new)
                if a != g.index_at:
                    f.seek(start + 0x10 + ib + 0x18)
                    f.write(struct.pack("<Q", 0x60000000 | a))
                f.seek(start + 0x10 + rec + 8)
                f.write(struct.pack("<I", old + more))
                f.seek(start + 0x10 + ib + 8)
                f.write(struct.pack("<I", len(new) // 4))


if __name__ == "__main__":
    main()
