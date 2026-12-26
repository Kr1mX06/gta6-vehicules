#!/usr/bin/env python3
"""Give every vertex of a built car its true damage lanes (channel 33), in place.

Measured on the stock Coquette (2026-12-24): lanes 1..3 are the vertex's trilinear place in its cell, and
they give its position back exactly. Cells 0..29 are one continuous grid over the whole body (3 across, 5
along, 2 high); the door, engine and exhaust cells are copies of it; the bonnet, boot, bumpers and wings
have grids of their own that leave with the part. transplant_groups.py and fix_cells.py copied the lanes of
the nearest stock vertex instead: neighbours of one panel sat in the grids of different parts, up to 0.5 m
off (lamps 3.3 m), and black spikes stood up from the car once it was hit.

  body bones  -> the body grid;  a door's bones -> that door's copy;  bonnet -> the bonnet's grid;
  bones whose stock vertices are in bone form (lamps, wheel, wipers) -> bone form with the own position.

    python tools/import/fit_cells.py <archive> <row start> <raw export of the built car> <raw export of the donor> [--dry-run]
"""
import collections
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research"))
import vehfmt  # noqa: E402

GRID = {k: k for k in range(30)}
LEFT = {151: 10, 152: 11, 153: 16, 154: 17, 155: 22, 156: 23}
RIGHT = {164: 6, 165: 7, 166: 12, 167: 13, 168: 18, 169: 19}
GLASS = 0xFA9CC069
COPY = {**GRID, **LEFT, **RIGHT, 171: 20, 172: 21, 174: 26, 175: 27, 180: 8, 182: 14, 183: 20}


def weights8(p):
    """Trilinear weights of the 8 corners (u, v, w in 0..1), order u + 2v + 4w."""
    u, v, w = p.T
    return np.stack([(u if i & 1 else 1 - u) * (v if i & 2 else 1 - v) * (w if i & 4 else 1 - w) for i in range(8)], 1)


def corner_ids(k):
    row, col, up = k // 6, k % 6 // 2, k % 2
    return [(row + (i & 1)) * 12 + (col + (i >> 1 & 1)) * 3 + up + (i >> 2 & 1) for i in range(8)]


def bones(g, car, m):
    """Per vertex, the skeleton bone with the most weight, or None."""
    j, w, pm = g.joints(20), g.weights(16), car.palette_map(m)
    if j is None:
        return None
    pick = np.zeros(g.count, int) if w is None else w.argmax(1)
    return np.array([pm(int(j[i, pick[i]]) & 0xFFF) for i in range(g.count)])


def donor_cells(car):
    """{cell: its 8 corners}, and the bones whose stock vertices are in bone form."""
    p, q, form = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for m in car.models:
        for g in m.geometries:
            c = g.ch33()
            if c is None or c.shape[1] != 4:
                continue
            P, b = g.positions(), bones(g, car, m)
            for k in np.unique(c[:, 0]):
                s = c[:, 0] == k
                if k < 0x8000:
                    p[int(k)].append(c[s, 1:] / 65535.0)
                    q[int(k)].append(P[s])
                if b is not None:
                    for x in b[s]:
                        form[car.bone_name(int(x))][k >= 0x8000] += 1
    p, q = {k: np.concatenate(v) for k, v in p.items()}, {k: np.concatenate(v) for k, v in q.items()}
    rows, rhs = [], []
    for k, base in COPY.items():     # one grid: shared corners solved together
        if k in p:
            A = np.zeros((len(p[k]), 72))
            A[:, corner_ids(base)] = weights8(p[k])
            rows.append(A)
            rhs.append(q[k])
    grid = np.linalg.lstsq(np.concatenate(rows), np.concatenate(rhs), rcond=None)[0]
    cells = {k: grid[corner_ids(base)] for k, base in COPY.items()}
    for k in p:
        if k not in cells and len(p[k]) >= 40:
            cells[k] = np.linalg.lstsq(weights8(p[k]), q[k], rcond=1e-3)[0]
    return cells, {n for n, c in form.items() if c[True] > c[False]}, p, q


def place(P, corners):
    """The point of the cell nearest each P (Newton, kept in 0..1): (params, distance)."""
    x = np.full((len(P), 3), 0.5)
    for _ in range(12):
        r = P - weights8(x) @ corners
        J = np.stack([(weights8(np.where(np.arange(3) == a, 1.0, x)) - weights8(np.where(np.arange(3) == a, 0.0, x))) @ corners
                      for a in range(3)], 2)
        JT = J.transpose(0, 2, 1)
        x = np.clip(x + np.linalg.solve(JT @ J + 1e-9 * np.eye(3), JT @ r[:, :, None])[:, :, 0], 0, 1)
    return x, np.linalg.norm(P - weights8(x) @ corners, axis=1)


def fit(P, names, index, cells, rigid):
    """The four lanes for vertices at P on bones `names`."""
    out, off = np.zeros((len(P), 4), np.int64), np.zeros(len(P))
    kind = np.array(["rigid" if n in rigid else "left" if (n.startswith("door") and "dside" in n) or n.startswith("mirror_l") else
                     "right" if (n.startswith("door") and "pside" in n) or n.startswith("mirror_r") else "bonnet" if n.startswith("bonnet") else "body"
                     for n in names])
    allowed = {"left": list(LEFT), "right": list(RIGHT), "body": list(GRID), "bonnet": [k for k in cells if 120 <= k <= 135]}
    s = kind == "rigid"
    out[s, 0] = 0x8000 | index[s]
    out[s, 1:] = np.clip(np.rint(P[s] * 8192 + 32768), 0, 65535)
    for name, ks in allowed.items():
        s = np.nonzero(kind == name)[0]
        if not len(s):
            continue
        best = np.full(len(s), np.inf)
        for k in ks:
            x, d = place(P[s], cells[k])
            b = d < best - 1e-5
            best[b] = d[b]
            out[s[b], 0], out[s[b], 1:] = k, np.rint(x[b] * 65535)
        off[s] = best
    return out, off, kind


def main():
    archive, start, built_raw, donor_raw = sys.argv[1], int(sys.argv[2], 0), sys.argv[3], sys.argv[4]
    dry = "--dry-run" in sys.argv
    built, donor = vehfmt.load(built_raw), vehfmt.load(donor_raw)
    cells, rigid, p, q = donor_cells(donor)
    for ks, name in ((GRID, "body grid"), (LEFT, "left door"), (RIGHT, "right door")):
        e = np.concatenate([np.linalg.norm(weights8(p[k]) @ cells[k] - q[k], axis=1) for k in ks if k in p])
        print(f"{name}: stock vertices given back within {np.percentile(e, 99):.4f} m (99%), {e.max():.4f} m (all)")
        assert np.percentile(e, 99) < 0.01, "this donor's cells are laid out otherwise"
    print("bone form:", ", ".join(sorted(rigid)))
    with open(archive, "rb") as f:
        f.seek(start + 0x10)
        assert f.read(len(built.v)) == built.v, "archive and export differ"
    # moving part that sticks out of its own cage (i8 bonnet: 22 cm past the Coquette's): its edge was stretched when the
    # part shook on the road (in game 2026-12-25). Whole part in bone form then, on every slot alike.
    loin = collections.Counter()
    for m in built.models:
        if m.level:
            continue
        for g in m.geometries:
            if 33 not in g.channels or g.channels[33].size != 8 or g.count < 10:
                continue
            b = bones(g, built, m)
            if b is None:
                continue
            names = [built.bone_name(int(x)) for x in b]
            z = np.flatnonzero([n.startswith(("door", "bonnet")) for n in names])
            if not len(z):
                continue
            names = [names[i] for i in z]
            _, off, kind = fit(g.positions()[z], names, b[z], cells, rigid)
            for n, o, k in zip(names, off, kind):
                if k in ("bonnet", "left", "right"):
                    loin[n] = max(loin[n], o)
    hors = {n for n, o in loin.items() if o > 0.03}
    print("moving parts off their cage:", {n: round(float(o), 3) for n, o in loin.items()}, "-> bone form:", sorted(hors))
    phys = start + 0x10 + len(built.v)
    with open(archive, "rb" if dry else "r+b") as f:
        for m in built.models:
            if m.level:    # only level 0 holds our geometry
                continue
            for g in m.geometries:
                if 33 not in g.channels or g.channels[33].size != 8 or g.count < 10:
                    continue
                b = bones(g, built, m)
                if b is None:
                    b = np.full(g.count, built.bone_by_name["chassis"].index)
                old = g.ch33()
                names = [built.bone_name(int(x)) for x in b]
                # glass that moves with a door is in bone form on every stock car; in cell form the pane was drawn stretched
                # between the open door and the body (in game 2026-12-24). Mirrors: stock ones have a cell of their own
                own = {n for n in names if n.startswith("mirror_") or (g.shader_hash == GLASS and n.startswith("door"))}
                c, off, kind = fit(g.positions(), names, b, cells, rigid | own | hors)
                n = collections.Counter(kind.tolist())
                print(f"M{m.index}g{g.index}: {int((old[:, 0] != c[:, 0]).sum())} of {g.count} change cell, "
                      f"off median {np.median(off):.3f} max {off.max():.3f} m, {dict(n)}")
                if not dry:
                    f.seek(phys + g.data_at + g.channels[33].offset)
                    f.write(c.astype("<u2").tobytes())


if __name__ == "__main__":
    main()
