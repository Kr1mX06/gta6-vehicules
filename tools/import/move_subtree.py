#!/usr/bin/env python3
"""Move a bone with everything under it, in place: the bone's local translation and the inverse binds of
the whole branch change, the children's local translations stay as they were. For a branch the game's
animations drive with their own local values (the steering wheel: the driving clips put `steeringwheel`
back at its stock distance from the column, so the column's parent has to move, not the wheel).
    python tools/import/move_subtree.py <archive> <row start> <raw export> <bone> <leaf>=x,y,z
The branch moves so that <leaf> ends at x, y, z (model space, metres)."""
import struct
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "research"))
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import vehfmt  # noqa: E402
from move_hinges import rot  # noqa: E402

archive, start, raw, bone, spec = sys.argv[1], int(sys.argv[2]), *sys.argv[3:6]
c = vehfmt.load(raw)
v = c.v
with open(archive, "rb") as f:
    f.seek(start + 0x10)
    assert f.read(len(v)) == v, "archive and export differ"
sk = vehfmt.ptr(v, c.drawable + 0x18)
bones_at, inv_at = vehfmt.ptr(v, sk + 0x28), vehfmt.ptr(v, sk + 0x30)
world = []
for b in c.bones:
    M = np.eye(4)
    M[:3, :3] = rot(b.rotation)
    M[:3, 3] = b.translation
    world.append(M if b.parent < 0 else world[b.parent] @ M)
leaf, xyz = spec.split("=")
top = c.bone_by_name[bone]
branch = {top.index}
for b in c.bones:
    if b.parent in branch:
        branch.add(b.index)
assert c.bone_by_name[leaf].index in branch
d = np.array([float(s) for s in xyz.split(",")]) - world[c.bone_by_name[leaf].index][:3, 3]
t = np.array(top.translation) + world[top.parent][:3, :3].T @ d
writes = [(bones_at + 0x50 * top.index + 0x10, struct.pack("<3f", *t))]
# physics stays where it was, as in move_hinges.py: fragment children by their group's bone, bounds by bone
groups_at, children_at = vehfmt.ptr(v, 0x20), vehfmt.ptr(v, 0x28)
for gi in range(vehfmt.u16(v, 0x34) if groups_at is not None else 0):
    gr = groups_at + 0x70 * gi
    i = vehfmt.u16(v, gr + 0x10)
    if i in branch:
        for ci in range(vehfmt.u16(v, gr + 0x1A), vehfmt.u16(v, gr + 0x1E)):
            at = children_at + 0x50 * ci + 0x10
            writes.append((at, struct.pack("<3f", *(np.array(struct.unpack_from("<3f", v, at)) - world[i][:3, :3].T @ d))))
        print(f"  physics group {gi} ({c.bones[i].name}) kept in place")
bb = vehfmt.ptr(v, 0x38)
if bb is not None:
    entries = vehfmt.ptr(v, bb)
    hashes = {c.bones[i].hash: i for i in branch}
    for k in range(vehfmt.u32(v, bb + 0x10)):
        e = entries + 0x40 * k
        i = hashes.get(vehfmt.u32(v, e + 0x38))
        if i is not None:
            writes.append((e + 0x10, struct.pack("<3f", *(np.array(struct.unpack_from("<3f", v, e + 0x10)) - world[i][:3, :3].T @ d))))
            print(f"  bone bound {k} kept in place")
for i in sorted(branch):
    at = inv_at + 0x40 * i
    cols = np.array([struct.unpack_from("<3f", v, at + 16 * k) for k in range(4)]).T
    assert np.abs(world[i][:3, :3] @ cols[:, 3] + world[i][:3, 3]).max() < 1e-3, c.bones[i].name
    W = world[i].copy()
    W[:3, 3] += d
    writes.append((at + 0x30, struct.pack("<3f", *np.linalg.inv(W)[:3, 3])))
with open(archive, "r+b") as f:
    for at, data in writes:
        f.seek(start + 0x10 + at)
        f.write(data)
print(f"{bone} moved by {np.round(d, 4)} with", ", ".join(c.bones[i].name for i in sorted(branch)))
