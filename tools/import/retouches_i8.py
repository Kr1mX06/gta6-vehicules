#!/usr/bin/env python3
"""Last touches of the i8 on the Coquette, in place in a built archive, one fragment per call (2026-12-24):

    python tools/import/retouches_i8.py <archive> <row start> <raw export of that fragment> <stock raw> <stock hi raw>

- slots without a bone per vertex: the donor's bone word (0xFFFF = no bone: the cabin floor flew around the car);
- emptied slots: the three vertices become one vertex in every channel, so whatever bone or damage zone
  moves them the triangle keeps a zero area (hi 2.12 had two shock absorbers in one triangle);
- far level (1): the donor's own glass goes back on its window bones, as its damage zones say;
- black trim of the body and doors: the look of the donor's windscreen header instead of its underbody;
- windows other than the windscreen: a darker spot of the glass texture (alpha about 200 of 255);
- (off since 2026-12-25) rear lamp glass (tint 14, red): every triangle becomes a point. It lies on the chrome housing (mostly under
  2 mm) and cuts through it: jagged red, then grey, shards in game; the housing alone is clean;
- badge: the roundel's UVs spread over the whole emblem texture (logo_759.png)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research"))
import vehfmt  # noqa: E402

arc, start, raw, stock_raw, stock_hi = sys.argv[1], int(sys.argv[2], 0), *sys.argv[3:6]
car, stock, hi = vehfmt.load(raw), vehfmt.load(stock_raw), vehfmt.load(stock_hi)
phys = start + 0x10 + len(car.v)
VERRE = 0xFA9CC069
FEU = 0x389206D1
HEADER = np.array([-0.276, -0.009, 0.873])   # stock coquette_hi, slot 1.1: black trim above the windscreen
TEINTE = (0.5078, 0.1729)                    # glass texture hash_F42BEB6F610978AF: between clear and black
BLEU = (0.9, 0.13)                           # blue corner of logo_759.png, for the grille's ring

f = open(arc, "r+b")
f.seek(start + 0x10)
assert f.read(len(car.v)) == car.v, "archive and export differ"


def put(g, c, a):
    ch = g.channels[c]
    b = np.ascontiguousarray(a).tobytes()
    assert len(b) == ch.size * g.count
    f.seek(phys + g.data_at + ch.offset)
    f.write(b)


def lit(g, c):
    return np.array(g.elements(c)).reshape(g.count, -1).copy()


src = next(g for m in hi.models if m.level == 0 and m.index == 1 for g in m.geometries if g.index == 1)
near = int(np.argmin(np.linalg.norm(src.positions() - HEADER, axis=1)))
assert src.elements(24)[near][3] == 10, src.elements(24)[near]

for m in car.models:
    for g in m.geometries:
        nom = f"L{m.level} {m.index}.{g.index}"
        if 20 not in g.channels:       # no bone per vertex: the meshlet word is the bone, openrage writes 0xFFFF
            o = next(x for q in stock.models if (q.level, q.index) == (m.level, m.index)
                     for x in q.geometries if x.index == g.index)
            words = [x.bone_word for x in o.meshlets]
            if any(x.bone_word == 0xFFFF for x in g.meshlets):
                mot, n = max(set(words), key=words.count), len(g.meshlets)
                w = np.frombuffer(g.index_data, "<u4", 3)
                f.seek(phys + g.index_at + 4 * (3 + 4 * n + int(w[1]) + (int(w[2]) + 1) // 2))
                assert f.read(2 * n) == b"\xff" * 2 * n, nom
                f.seek(-2 * n, 1)
                f.write(np.full(n, mot, "<u2").tobytes())
                print(nom, "os", car.bones[mot].name, "sur", n, "meshlets")
        if g.count == 3 and np.ptp(g.positions(), axis=0).max() < 0.002:
            for c in g.channels:
                a = lit(g, c)
                a[:] = a[0]
                put(g, c, a)
            print(nom, "vide: triangle nul")
            continue
        if m.level and g.shader_hash == VERRE:
            o = next(x for q in stock.models if (q.level, q.index) == (m.level, m.index)
                     for x in q.geometries if x.index == g.index)
            assert o.count == g.count and np.array_equal(o.positions(), g.positions())
            put(g, 20, lit(o, 20))
            print(nom, "verre lointain d'origine")
        if m.level:
            continue
        if (m.index, g.index) in ((0, 1), (1, 1)):
            look = lit(g, 24)[:, 3]
            s = look == np.bincount(look, weights=g.elements(24)[:, 3] != 172).argmax()   # 172 = door cards, not black trim         # hi 6, mid another underbody look
            print(nom, 'matieres', np.unique(look, return_counts=True))
            for c in (24, 25, 28, 29, 30, 31):
                assert g.channels[c].code == src.channels[c].code, (nom, c)
                a = lit(g, c)
                a[s] = lit(src, c)[near]
                put(g, c, a)
            print(nom, int(s.sum()), "sommets noirs -> encadrement")
        if g.shader_hash == VERRE:
            pm, p = car.palette_map(m), g.positions()
            b = np.array([car.bones[int(pm(int(x) & 0xFFF))].name for x in g.joints(20)[:, 0]])
            s = ~((b == "bodyshell") & (p[:, 1] > 0.2))
            a = lit(g, 28)
            assert g.channels[28].size == 8
            uv = a.view("<f4")
            uv[s] = TEINTE
            put(g, 28, a)
            print(nom, "verre", {k: int((b == k).sum()) for k in np.unique(b)}, "teintes", int(s.sum()))
        if False and g.shader_hash == FEU:   # 2026-12-25 : vitres gardees (5-20 mm de jeu mesures), catadioptres bas decolles dans groups/lens_r
            pm = car.palette_map(m)
            b = np.array([car.bones[int(pm(int(x) & 0xFFF))].name for x in g.joints(20)[:, 0]])
            red = lit(g, 25)[:, 0] == 14
            for c in g.channels:
                a = lit(g, c)
                for k in np.unique(b[red]):
                    s = red & (b == k)
                    a[s] = a[np.flatnonzero(s)[0]]
                put(g, c, a)
            print(nom, "verre arriere retire", {k: int((red & (b == k)).sum()) for k in np.unique(b[red])})
        if (m.index, g.index) == (1, 3):
            a = lit(g, 28)
            assert g.channels[28].size == 4
            uv = a.view("<i2").astype(float) / 8192
            u, k = np.unique(uv, axis=0, return_counts=True)
            ring = (uv == u[k.argmax()]).all(1)           # the grille's coloured ring: one flat spot
            assert ring.sum() > 100 and uv[~ring][:, 0].max() <= 0.501, "badge deja recadre ?"
            uv[(uv[:, 0] > 0.3) & ~ring, 0] -= 0.5        # wrapped by ownuv: the steering wheel's roundel
            uv[(uv[:, 1] < 0.25) & ~ring, 1] += 1
            uv = np.column_stack([uv[:, 0] * 4, uv[:, 1] * 2 - 1]).clip(0, 1)
            uv[ring] = BLEU
            put(g, 28, np.round(uv * 8192).clip(-32768, 32767).astype("<i2"))
            print(nom, "badge", uv.min(0).round(3), uv.max(0).round(3), 'anneau', int(ring.sum()))
