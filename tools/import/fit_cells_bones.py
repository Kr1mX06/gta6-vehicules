#!/usr/bin/env python3
"""fit_cells.py for any donor (Comet, 2026-12-24): body bones take the body grid (cells 0..29, checked on the
stock car), every other bone the cells its own stock vertices use (doors, mirrors, lids have grids of their own).

    python tools/import/fit_cells_bones.py <archive> <row start> <raw export of the built car> <raw export of the donor> [--dry-run]
"""
import collections
import sys

import numpy as np

import fit_cells as F
from fit_cells import vehfmt

BODY = {"bodyshell", "chassis", "interior", "Interior"}
PROCHE = {"mirrorglass_l": "mirror_l", "mirrorglass_r": "mirror_r"}


def donor(car):
    p, q, form, use = (collections.defaultdict(list), collections.defaultdict(list),
                       collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter))
    for m in car.models:
        if m.level:
            continue
        for g in m.geometries:
            c = g.ch33()
            b = None if c is None or c.shape[1] != 4 else F.bones(g, car, m)
            if b is None:
                continue
            P, names = g.positions(), np.array([car.bone_name(int(x)) for x in b])
            for k in np.unique(c[:, 0]):
                s = c[:, 0] == k
                for n, z in collections.Counter(names[s].tolist()).items():
                    form[n][bool(k >= 0x8000)] += z
                    if k < 0x8000:
                        use[n][int(k)] += z
                if k < 0x8000:
                    p[int(k)].append(c[s, 1:] / 65535.0)
                    q[int(k)].append(P[s])
    p, q = {k: np.concatenate(v) for k, v in p.items()}, {k: np.concatenate(v) for k, v in q.items()}
    rows, rhs = [], []
    for k in range(30):
        if k in p:
            A = np.zeros((len(p[k]), 72))
            A[:, F.corner_ids(k)] = F.weights8(p[k])
            rows.append(A)
            rhs.append(q[k])
    grid = np.linalg.lstsq(np.concatenate(rows), np.concatenate(rhs), rcond=None)[0]
    cells = {k: grid[F.corner_ids(k)] for k in range(30)}
    for k in p:
        if k >= 30 and len(p[k]) >= 40:
            cells[k] = np.linalg.lstsq(F.weights8(p[k]), q[k], rcond=1e-3)[0]
    return cells, {n for n, c in form.items() if c[True] > c[False]}, use, p, q


def main():
    archive, start, built_raw, donor_raw = sys.argv[1], int(sys.argv[2], 0), sys.argv[3], sys.argv[4]
    dry = "--dry-run" in sys.argv
    built, stock = vehfmt.load(built_raw), vehfmt.load(donor_raw)
    cells, rigid, use, p, q = donor(stock)
    err = {k: np.linalg.norm(F.weights8(p[k]) @ cells[k] - q[k], axis=1) for k in cells if k in p}
    e = np.concatenate([err[k] for k in range(30) if k in err])
    print(f"body grid: stock given back within {np.percentile(e, 99):.4f} m (99%), {e.max():.4f} m (all)")
    assert np.percentile(e, 99) < 0.01, "this donor's cells are laid out otherwise"
    print("bone form:", ", ".join(sorted(rigid)))
    with open(archive, "rb") as f:
        f.seek(start + 0x10)
        assert f.read(len(built.v)) == built.v, "archive and export differ"
    loin = collections.Counter()      # moving part that sticks out of its own cage -> bone form (see fit_cells.py)
    for m in built.models:
        if m.level:
            continue
        for g in m.geometries:
            if 33 not in g.channels or g.channels[33].size != 8 or g.count < 10:
                continue
            b = F.bones(g, built, m)
            if b is None:
                continue
            P = g.positions()
            for x in np.unique(b):
                n = PROCHE.get(built.bone_name(int(x)), built.bone_name(int(x)))
                ks = [k for k in use[n] if k in cells]
                if n in BODY or n in rigid or not ks:
                    continue
                best = np.min([F.place(P[b == x], cells[k])[1] for k in ks], 0)
                loin[n] = max(loin[n], best.max())
    hors = {n for n, o in loin.items() if o > 0.03}
    print("moving parts off their cage:", {n: round(float(o), 3) for n, o in loin.items()}, "-> bone form:", sorted(hors))
    phys = start + 0x10 + len(built.v)
    with open(archive, "rb" if dry else "r+b") as f:
        for m in built.models:
            if m.level:
                continue
            for g in m.geometries:
                if 33 not in g.channels or g.channels[33].size != 8 or g.count < 10:
                    continue
                b = F.bones(g, built, m)
                if b is None:
                    b = np.full(g.count, built.bone_by_name["chassis"].index)
                    for k in g.meshlets:      # one-bone slot: its bone is in the meshlets (Porsche crest on the lid)
                        if k.bone_word not in (None, 0xFFFF):
                            b[k.vertices] = k.bone_word
                P, old, out = g.positions(), g.ch33(), np.zeros((g.count, 4), np.int64)
                for x in np.unique(b):
                    s, n = np.flatnonzero(b == x), PROCHE.get(built.bone_name(int(x)), built.bone_name(int(x)))
                    ks = list(range(30)) if n in BODY else [k for k in use[n] if k in cells]
                    if n in rigid or n in hors or not ks or (g.shader_hash == F.GLASS and n.startswith("door")):   # see fit_cells.py
                        out[s, 0] = 0x8000 | int(x)
                        out[s, 1:] = np.clip(np.rint(P[s] * 8192 + 32768), 0, 65535)
                        print(f"  M{m.index}g{g.index} {n}: {len(s)} bone form")
                        continue
                    best = np.full(len(s), np.inf)
                    for k in ks:
                        y, d = F.place(P[s], cells[k])
                        w = d < best - 1e-5
                        best[w] = d[w]
                        out[s[w], 0], out[s[w], 1:] = k, np.rint(y[w] * 65535)
                    print(f"  M{m.index}g{g.index} {n}: {len(s)} in {len(ks)} cells (stock fit "
                          f"{max(np.percentile(err[k], 99) for k in ks if k in err):.4f}), off median {np.median(best):.3f} max {best.max():.3f} m")
                print(f"M{m.index}g{g.index}: {int((old[:, 0] != out[:, 0]).sum())} of {g.count} change cell")
                if not dry:
                    f.seek(phys + g.data_at + g.channels[33].offset)
                    f.write(out.astype("<u2").tobytes())


if __name__ == "__main__":
    main()
