#!/usr/bin/env python3
"""retouches_i8.py's repairs that hold for any donor, in place in a built archive (Comet, 2026-12-24):
bone word back on slots without per-vertex bones, emptied slots to one point, donor glass back on the far level.

    python tools/import/retouches_os.py <archive> <row start> <raw export of that fragment> <stock raw>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research"))
import vehfmt  # noqa: E402

arc, start, car, stock = sys.argv[1], int(sys.argv[2], 0), vehfmt.load(sys.argv[3]), vehfmt.load(sys.argv[4])
phys, VERRE = start + 0x10 + len(car.v), 0xFA9CC069
with open(arc, "r+b") as f:
    f.seek(start + 0x10)
    assert f.read(len(car.v)) == car.v, "archive and export differ"

    def put(g, c, a):
        ch, b = g.channels[c], np.ascontiguousarray(a).tobytes()
        assert len(b) == ch.size * g.count
        f.seek(phys + g.data_at + ch.offset)
        f.write(b)

    for m in car.models:
        for g in m.geometries:
            nom = f"L{m.level} {m.index}.{g.index}"
            o = next(x for q in stock.models if (q.level, q.index) == (m.level, m.index)
                     for x in q.geometries if x.index == g.index)
            if 20 not in g.channels and any(x.bone_word == 0xFFFF for x in g.meshlets):
                words = [x.bone_word for x in o.meshlets]
                mot, n, w = max(set(words), key=words.count), len(g.meshlets), np.frombuffer(g.index_data, "<u4", 3)
                assert mot != 0xFFFF, nom
                f.seek(phys + g.index_at + 4 * (3 + 4 * n + int(w[1]) + (int(w[2]) + 1) // 2))
                assert f.read(2 * n) == b"\xff" * 2 * n, nom
                f.seek(-2 * n, 1)
                f.write(np.full(n, mot, "<u2").tobytes())
                print(nom, "os", car.bones[mot].name, "sur", n, "meshlets")
            if g.count == 3 and np.ptp(g.positions(), axis=0).max() < 0.002:
                for c in g.channels:
                    a = np.array(g.elements(c)).reshape(g.count, -1).copy()
                    a[:] = a[0]
                    put(g, c, a)
                print(nom, "vide: triangle nul")
            elif m.level and g.shader_hash == VERRE:
                assert o.count == g.count and np.array_equal(o.positions(), g.positions())
                if 20 in g.channels:
                    put(g, 20, np.array(o.elements(20)).reshape(o.count, -1))
                print(nom, "verre lointain d'origine")
