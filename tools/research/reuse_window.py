#!/usr/bin/env python3
"""Check that raw exports keep the stock meshlet rule: no triangle names a vertex more than 31
places behind the newest vertex of its meshlet. Exit 1 when one does.

  python tools/research/reuse_window.py <raw export folder> [...]
"""
import sys

import numpy as np

from vehfmt import load

LIMIT = 31
bad = False
for folder in sys.argv[1:]:
    car, worst, over, total, lists = load(folder), 0, 0, 0, 0
    for m in car.models:
        for g in m.geometries:
            w = np.frombuffer(g.index_data, "<u4")
            n = len(g.meshlets)
            words = w[3 + 4 * n: 3 + 4 * n + int(w[1])].astype(np.int64)
            lists = max(lists, int(w[2]))
            for k in g.meshlets:
                x = words[k.first_triangle:k.first_triangle + k.nt]
                t = np.stack([x & 127, (x >> 7) & 127, (x >> 14) & 127], 1)
                back = np.maximum.accumulate(t.max(1)) - t.min(1)
                assert k.nv <= 128 and k.nt <= 128 and max(k.vertices) < g.count and t.max() < k.nv
                worst, over, total = max(worst, int(back.max())), over + int((back > LIMIT).sum()), total + len(t)
    bad |= over > 0
    print(f"{car.drawable_name or folder}: {total} triangles, furthest {worst}, {over} past {LIMIT}, longest vertex list {lists}")
sys.exit(bad)
