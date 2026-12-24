#!/usr/bin/env python3
"""Blanked mod parts (blank_parts.py), in place in a built archive (2026-12-24):

    python tools/import/retouches_pieces.py <archive> <list.json> <parts folder> <stock export folder>

Each blanked slot keeps a 1 mm triangle, and openrage writes 0xFFFF (no bone) as its meshlet bone: drawn with
whatever matrix comes, it flickered around the car. The donor's bone word goes back, and the three vertices
become one in every channel. <list.json>: `openrage-cli rpf9 list <archive> --json`."""
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research"))
import vehfmt  # noqa: E402

arc, liste, parts, stock = sys.argv[1:5]
start = {r["hash"][2:]: r["start"] for r in json.load(open(liste))}
n = {"pieces": 0, "os": 0, "points": 0}
with open(arc, "r+b") as f, tempfile.TemporaryDirectory() as tmp:
    for x in sorted(os.listdir(parts)):
        raw = next(Path(stock, x).glob("*.virtual"))
        v, p = raw.stat().st_size, raw.with_suffix(".physical").stat().st_size
        at = start[x.split(".")[0].replace("hash_", "")] + 16
        f.seek(at)
        Path(tmp, "x.virtual").write_bytes(f.read(v))
        Path(tmp, "x.physical").write_bytes(f.read(p))
        car, org = vehfmt.load(tmp), vehfmt.load(str(Path(stock, x)))
        n["pieces"] += 1
        for m, q in zip(car.models, org.models):
            for g, o in zip(m.geometries, q.geometries):
                assert (m.level, m.index, g.index) == (q.level, q.index, o.index), x
                if g.count != 3:
                    continue
                k = len(g.meshlets)
                if 20 not in g.channels and any(z.bone_word == 0xFFFF for z in g.meshlets):
                    words = [z.bone_word for z in o.meshlets]
                    w = np.frombuffer(g.index_data, "<u4", 3)
                    f.seek(at + v + g.index_at + 4 * (3 + 4 * k + int(w[1]) + (int(w[2]) + 1) // 2))
                    assert f.read(2 * k) == b"\xff" * 2 * k, x
                    f.seek(-2 * k, 1)
                    f.write(np.full(k, max(set(words), key=words.count), "<u2").tobytes())
                    n["os"] += 1
                for c, ch in g.channels.items():
                    a = g.elements(c).copy()
                    a[:] = a[0]
                    f.seek(at + v + g.data_at + ch.offset)
                    f.write(a.tobytes())
                n["points"] += 1
print(n)
