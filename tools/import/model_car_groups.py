# Cut a detailed car model (.glb / .gltf / .blend) into a donor's geometry-slot groups, by part.
#
#   blender -b --factory-startup --disable-autoexec --python tools/import/model_car_groups.py -- \
#       <model> <model map .json> <out dir> group=max_verts:max_tris ...
#
# The model map (tools/import/models/*.json) gives each material a role (paint, black, chrome, accent,
# glass, lens, lamp, interior, engine, underside, drop) and boxes for the moving parts (doors, mirrors,
# bonnet, boot). The model must be split by panel into loose pieces: a piece goes wholly to one part,
# nothing is cut through. Each part (part + bone + finish) is welded and thinned on its own, slivers
# made by the thinning are dropped, and each group is saved as <out>/<group>.npz (pos, nrm, uv, idx,
# tag, tags) for tools/import/transplant_groups.py, tags "<finish>@b.<bone>".
# Frame of the output: the donor's (X right, +Y front, Z up), wheel hubs on the donor's wheel bones
# (VIMOD_DONOR_AXLES = front y, rear y, hub z; half track unused), scaled uniformly to the wheelbase.
# Also writes <out>/hinges.json: where the doors' and the boot's hinges are on the new body.
import json
import re
import math
import os
import sys

import bmesh
import bpy
import mathutils
import mathutils.kdtree
import numpy as np
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
src, map_path, out_dir = args[:3]
budgets = {k: tuple(int(x) for x in v.split(":")) for k, v in (a.split("=") for a in args[3:])}
CM = json.load(open(map_path))
P = CM["parts"]
AXLES = [float(x) for x in os.environ.get("VIMOD_DONOR_AXLES", "1.470,-1.476,-0.0525").split(",")]
os.makedirs(out_dir, exist_ok=True)

# ---- load and put in the model frame (metres, +Y front, Z up) --------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)
imp = CM.get("import", {})
M0 = mathutils.Matrix.Rotation(math.radians(imp.get("turn_z_deg", 0)), 4, "Z") @ mathutils.Matrix.Scale(imp.get("scale", 1), 4)

wheel_objs, hubs = set(), []
for e in bpy.data.objects:    # map "drop_empties": other wheel parts (calipers) hung under their own empties
    if any(e.name.startswith(p) for p in imp.get("drop_empties", [])):
        wheel_objs.update(c.name for c in e.children_recursive)
for h in CM["wheels"].get("hubs", []):    # no wheel empties in the file: hub centres in the model frame, wheel objects by name
    hubs.append(mathutils.Vector(h))
wheel_objs.update(o.name for o in bpy.data.objects if any(k in o.name for k in CM["wheels"].get("objects", [])))
for name in CM["wheels"].get("empties", []):
    e = bpy.data.objects[name]
    hubs.append(M0 @ e.matrix_world.translation)
    for c in e.children_recursive:
        wheel_objs.add(c.name)
front = [h for h in hubs if h.y > 0]
rear = [h for h in hubs if h.y < 0]
fy, ry = sum(h.y for h in front) / len(front), sum(h.y for h in rear) / len(rear)
hz = sum(h.z for h in hubs) / len(hubs)
SCALE = (AXLES[0] - AXLES[1]) / (fy - ry)
# model frame -> donor frame
FIT = (mathutils.Matrix.Translation((0, (AXLES[0] + AXLES[1]) / 2, AXLES[2])) @ mathutils.Matrix.Scale(SCALE, 4)
       @ mathutils.Matrix.Translation((0, -(fy + ry) / 2, -hz)))
print(f"wheelbase {fy - ry:.3f} m -> {AXLES[0] - AXLES[1]:.3f} m: scale {SCALE:.4f}; hub z {hz:.3f}")


def role_of(key):
    for pat, role in CM["materials"]:
        if pat in key:
            return role
    return "black"


# the lamps' emissive image tells the light bars from the dark housing around them
EMIS = None
if CM.get("lamp_emissive"):
    _i = bpy.data.images.load(os.path.abspath(CM["lamp_emissive"]))
    EMIS = np.empty(_i.size[0] * _i.size[1] * 4, np.float32)
    _i.pixels.foreach_get(EMIS)
    EMIS = EMIS.reshape(_i.size[1], _i.size[0], 4)[:, :, :3].max(2)


def glows(face, layer):
    u, v = np.mean([lp[layer].uv[:] for lp in face.loops], 0) % 1
    return EMIS[int(v * EMIS.shape[0]) % EMIS.shape[0], int(u * EMIS.shape[1]) % EMIS.shape[1]] > 0.15


# interior looks (map "interior_looks": [[name pattern, finish, group], ...], finish or group null = as before): each
# material keeps a look of its own (2026-12-24, one look for the whole cabin read as clay in game). A pattern "*dark",
# "*grey" or "*colour" goes by the face's own texel instead of the name ("interior_texture": material name part).
LOOKS = CM.get("interior_looks", [])
TEXEL = {}


def texel_class(mat_name, face, layer):
    if mat_name not in TEXEL:
        img = None
        if CM.get("interior_texture") and CM["interior_texture"] in mat_name:
            for nd in bpy.data.materials[mat_name].node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and nd.outputs[0].links and nd.outputs[0].links[0].to_socket.name == "Base Color":
                    img = nd.image
        if img:
            a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
            img.pixels.foreach_get(a)
            TEXEL[mat_name] = a.reshape(img.size[1], img.size[0], 4)[:, :, :3]
        else:
            TEXEL[mat_name] = None
    a = TEXEL[mat_name]
    if a is None or layer is None:
        return "*dark"
    u, v = np.mean([lp[layer].uv[:] for lp in face.loops], 0) % 1
    c = a[int(v * a.shape[0]) % a.shape[0], int(u * a.shape[1]) % a.shape[1]]
    if c.max() > 0.3 and c.max() - c.min() > 0.45 * c.max():
        return "*colour"
    return "*grey" if c.max() > CM.get("grey_from", 0.25) else "*dark"


def look_of(name):
    return next(((f, g) for pat, f, g in LOOKS if pat in name), (None, None))


# faces no one ever sees (map "unseen": masque_visible.py's centres, model frame) are dropped, unless seen from below
UNSEEN = None
if CM.get("unseen"):
    UNSEEN = {tuple(x) for x in np.round(np.load(CM["unseen"])["c"], 4).tolist()}


# ---- loose pieces ----------------------------------------------------------------------------------
pieces = []  # dict(obj, role, tris (n,3,3) model frame, bbox)
SRC = []     # (corners, corner normals) of each object's triangles, model frame: the model's own shading
BADGE = []   # (3 positions, 3 UVs) of each badge triangle, model frame
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    if ob.name in imp.get("drop_objects", []) or ob.name.startswith("Icosphere") or ob.name in wheel_objs:  # Icosphere.NNN: glTF importer bone shapes
        continue
    mat = ob.data.materials[0].name if ob.data.materials else ""
    key = ob.name + "|" + mat
    role = role_of(key)
    if role == "drop":
        continue
    if role != "badge" or CM.get("badge_big"):
        me, mw = ob.data, np.array(M0 @ ob.matrix_world, np.float64)
        me.calc_loop_triangles()
        tl = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", tl)
        lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
        cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", cn)
        w = co.reshape(-1, 3)[lv[tl]] @ mw[:3, :3].T + mw[:3, 3]
        n = cn.reshape(-1, 3)[tl] @ np.linalg.inv(mw[:3, :3])
        SRC.append((w.reshape(-1, 3, 3), (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)).reshape(-1, 3, 3)))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(M0 @ ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    glow = bm.loops.layers.uv.active if role == "lamp" and EMIS is not None else None
    if role == "badge":
        # badges keep their own UVs (their atlas goes into the donor's badge texture): no thinning
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            BADGE.append(([tuple(l.vert.co) for l in f.loops], [tuple(l[uvl].uv) for l in f.loops] if uvl else [(0, 0)] * 3))
        if not CM.get("badge_big"):
            bm.free()
            continue    # else: loose pieces bigger than that (m) are bodywork that shares the badge material
    seen = set()
    for f in bm.faces:
        if f in seen:
            continue
        stack, comp = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        sets = [comp]
        if glow and CM.get("split_lamps"):     # lit and unlit faces of one lamp piece go to different slots
            on = [glows(g, glow) for g in comp]
            sets = [[g for g, o in zip(comp, on) if o], [g for g, o in zip(comp, on) if not o]]
        if role == "interior" and CM.get("interior_texture") and CM["interior_texture"] in mat:
            by = {}
            for g in comp:
                by.setdefault(texel_class(mat, g, bm.loops.layers.uv.active), []).append(g)
            sets, classes = list(by.values()), list(by)
        else:
            classes = [key] * len(sets)
        box = np.array([v.co for g in comp for v in g.verts], np.float64)
        for comp, cls in zip(sets, classes):
            if not comp:
                continue
            tris = np.array([[tuple(v.co) for v in g.verts] for g in comp], np.float64)
            flat = tris.reshape(-1, 3)
            if (flat.max(0) - flat.min(0)).max() < (CM["badge_big"] if role == "badge" else CM.get("min_size", {}).get(role, 0)):
                continue
            pieces.append({"obj": ob.name, "role": role, "tris": tris, "look": look_of(cls),
                           "lo": (box if role == "interior" else flat).min(0), "hi": (box if role == "interior" else flat).max(0),
                           "lit": np.mean([glows(g, glow) for g in comp]) if glow else 1.0})
    bm.free()
# extra geometry the model only has as a texture (map "extra": .npz with "tris", model frame), kept whole
for x in CM.get("extra", []):
    tris = np.load(os.path.join(os.path.dirname(os.path.abspath(map_path)), x["file"]))["tris"].astype(np.float64)
    flat = tris.reshape(-1, 3)
    pieces.append({"obj": x["file"], "role": x["role"], "tris": tris, "lo": flat.min(0), "hi": flat.max(0), "lit": 1.0,
                   "fine": True})
# doors modelled in one skin with the body (map "door_faces": .npz of triangle centres "c", model frame): cut out as pieces of their own
if CM.get("door_faces"):
    dc = np.load(CM["door_faces"])["c"]
    kd = mathutils.kdtree.KDTree(len(dc))
    for i, x in enumerate(dc):
        kd.insert(x, i)
    kd.balance()
    cut, taken = [], 0
    for pc in pieces:
        on = np.array([kd.find(x)[2] < 5e-4 for x in pc["tris"].mean(1)]) if pc["role"] == "paint" else np.zeros(1, bool)
        if not on.any():
            cut.append(pc)
            continue
        cx = pc["tris"].mean(1)[:, 0]
        for k, part in ((~on, None), (on & (cx < 0), "door_d"), (on & (cx >= 0), "door_p")):
            if k.any():
                f = pc["tris"][k].reshape(-1, 3)
                cut.append({**pc, "tris": pc["tris"][k], "lo": f.min(0), "hi": f.max(0), **({"cut": part} if part else {})})
        taken += int(on.sum())
    pieces = cut
    print(f"doors cut out of the body: {taken} of {len(dc)} triangles")
print(f"{len(pieces)} pieces, {sum(len(p['tris']) for p in pieces)} triangles")


if UNSEEN:
    q = np.concatenate([a for a, _ in SRC])
    tree = BVHTree.FromPolygons(q.reshape(-1, 3).tolist(), np.arange(len(q) * 3).reshape(-1, 3).tolist())
    under = [mathutils.Vector(e) for e in ((-2, -2.5, -2.5), (2, -2.5, -2.5), (-2, 2.5, -2.5), (2, 2.5, -2.5), (0, 0, -3), (0, 3, -2), (0, -3, -2))]
    hidden = kept_low = 0

    def bay_seen(x):
        """seen from above once the lid is off: a hit within 9 cm of the outermost skin is the lid itself"""
        for v in ((0, 0.05, 1), (0.5, 0, 0.87), (-0.5, 0, 0.87), (0, 0.5, 0.87), (0, -0.4, 0.92)):
            h = tree.ray_cast(mathutils.Vector(x) + mathutils.Vector(v) * 0.004, mathutils.Vector(v))[0]
            if h is None:
                return True
            t = tree.ray_cast(mathutils.Vector((h.x, h.y, 5.0)), mathutils.Vector((0, 0, -1)))[0]
            if t is None or h.z > t.z - 0.09:
                return True
        return False
    for pc in pieces:
        c = pc["tris"].mean(1)
        keep = np.ones(len(c), bool)
        for i, x in enumerate(np.round(c, 4).tolist()):
            if tuple(x) not in UNSEEN:
                continue
            if any((c[i] >= b[0]).all() and (c[i] <= b[1]).all() for b in CM.get("unseen_bay", [])) and bay_seen(c[i]):    # engine bay, lid open
                continue
            if any((c[i] >= b[0]).all() and (c[i] <= b[1]).all() for b in CM.get("unseen_keep", [])):    # behind the model's own plate: the game's plate may not cover it
                continue
            p = mathutils.Vector(c[i])
            if pc["role"] != "interior" and any(tree.ray_cast(p + (e - p).normalized() * 0.002, (e - p).normalized())[0] is None for e in under):
                kept_low += 1
                continue
            keep[i] = False
        hidden += int((~keep).sum())
        pc["tris"] = pc["tris"][keep]
    pieces = [pc for pc in pieces if len(pc["tris"])]
    print(f"unseen: {hidden} triangles dropped, {kept_low} kept as they show from below, {len(UNSEEN)} listed")


def within(v, rng):
    return rng[0] <= v <= rng[1]


def part_of(pc):
    lo, hi, role = pc["lo"], pc["hi"], pc["role"]
    c = (lo + hi) / 2
    if pc.get("cut"):
        return pc["cut"]
    for pat, part, *roles in CM.get("object_parts", []):   # a model whose objects are already the car's parts
        if pat in pc["obj"] and (not roles or role in roles):
            pc["named"] = True
            return part + ("_d" if c[0] < 0 else "_p") * (part in ("door", "mirror"))
    if CM.get("object_parts"):
        return "body"
    one_side = lo[0] * hi[0] >= 0 or min(abs(lo[0]), abs(hi[0])) < 0.02
    ax0, ax1 = sorted((abs(lo[0]), abs(hi[0])))
    side = "d" if c[0] < 0 else "p"
    m = P["mirror"]
    if one_side and ax1 > m["abs_x_min"] and within(c[1], m["centre_y"]) and within(c[2], m["centre_z"]):
        return "mirror_" + side
    for rear, d in ((False, P["door"]), (True, P.get("door_r"))):    # rear doors: map "door_r", same keys (four-door cars)
      if d and (one_side and not any(s in pc["obj"] for s in d.get("not_objects", []))
            and ax0 >= d["abs_x"][0] and ax1 <= d["abs_x"][1]
            and (ax0 >= d["inner_x_or_long"][0] or hi[1] - lo[1] > d["inner_x_or_long"][1])
            and lo[1] >= d["y"][0] and hi[1] <= (d.get("y_card", d["y"][1]) if role == "interior" and hi[1] - lo[1] > 0.6 else d["y"][1]) and lo[2] >= d["z"][0] and hi[2] <= d["z"][1]):
          return "door_" + "r_" * rear + side
      for blo, bhi in (d or {}).get("boxes", []):    # door pieces the rule misses (roof part of a dihedral door), |x|
          if one_side and ax0 >= blo[0] and ax1 <= bhi[0] and (lo[1:] >= blo[1:]).all() and (hi[1:] <= bhi[1:]).all():
              return "door_" + "r_" * rear + side
    b = P["boot"]
    if max(abs(lo[0]), abs(hi[0])) <= b["abs_x_max"] and lo[1] >= b["y"][0] and hi[1] <= b["y"][1] and lo[2] >= b["z_min"]:
        return "boot"
    n = P["bonnet"]
    if (role in n["roles"] and lo[1] >= n["y_min"] and lo[2] >= n["z_min"] and hi[0] - lo[0] > n["min_width"]
            and abs(c[0]) < n["abs_centre_x_max"]):
        return "bonnet"
    return "body"


if CM.get("interior_box"):    # trim pieces wholly in the cabin (buttons, vents, frames) belong with the interior
    lo_, hi_ = (np.array(x, float) for x in CM["interior_box"])
    for pc in pieces:
        if pc["role"] == "black" and (pc["lo"] >= lo_).all() and (pc["hi"] <= hi_).all():
            pc["role"], pc["look"] = "interior", ("noir", None)
for old, new, part, blo, bhi in CM.get("piece_roles", []):    # loose pieces wholly in a box change role and part (a decal cut into the bonnet is paint)
    for pc in pieces:
        if pc["role"] == old and (np.array(pc["lo"]) >= blo).all() and (np.array(pc["hi"]) <= bhi).all():
            pc["role"], pc["fixed_part"] = new, part
            pc["fine"] = pc.get("fine") or new == "chrome"    # emblems keep all their triangles
for pc in pieces:
    pc["role"] = "black" if pc["role"] == "badge" else pc["role"]
    pc["part"] = pc.get("fixed_part") or part_of(pc)
# map "split_hidden": pieces seen from outside, shut, keep the budget of their slot (smooth panels); jambs, engine bay and boot trim
# go to groups of their own ("paintin", "cache"), thinned apart (in game 2026-12-26: a hatchback's boot trim was torn shards)
if CM.get("split_hidden"):
    _q = np.concatenate([a for a, _ in SRC])
    _t = BVHTree.FromPolygons(_q.reshape(-1, 3).tolist(), np.arange(len(_q) * 3).reshape(-1, 3).tolist())
    _d = [mathutils.Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in (0.05, 0.45, 0.95) for a in np.arange(8) * math.pi / 4 + e] + [mathutils.Vector((0, 0.02, 1)).normalized()]
    _r = np.random.default_rng(0)
    for pc in pieces:
        if pc["role"] not in ("paint", "black", "chrome", "accent"):
            continue
        c_ = pc["tris"].mean(1)
        ar_ = np.linalg.norm(np.cross(pc["tris"][:, 1] - pc["tris"][:, 0], pc["tris"][:, 2] - pc["tris"][:, 0]), axis=1) + 1e-12
        k_ = _r.choice(len(c_), min(len(c_), 20), replace=False, p=ar_ / ar_.sum())
        pc["out"] = float(np.mean([any(_t.ray_cast(mathutils.Vector(c_[i]) + v * 0.004, v)[0] is None for v in _d) for i in k_]))
    # what hangs on the hatch lies against its skin; boot side trim beside it stays with the body
    if P["boot"].get("lamps"):
        skin = [pc["tris"].reshape(-1, 3) for pc in pieces if pc["part"] == "boot" and (pc["role"] == "glass" or pc["role"] == "paint" and pc["out"] > 0.3)]
        from mathutils.kdtree import KDTree
        _s = np.concatenate(skin); kd = KDTree(len(_s))
        for i, x in enumerate(_s):
            kd.insert(x, i)
        kd.balance(); nb = 0
        for pc in pieces:
            if pc["part"] == "boot" and not pc.get("fixed_part") and pc["role"] in ("black", "chrome", "accent", "interior", "underside", "engine"):
                x_ = np.unique(pc["tris"].reshape(-1, 3), axis=0); x_ = x_[:: max(1, len(x_) // 40)]
                d_ = np.array([kd.find(x)[2] for x in x_])
                if os.environ.get("BOOT_DEBUG"):
                    print("BOOTPC", pc["role"], pc.get("finish"), len(pc["tris"]), "aire %.3f" % (np.linalg.norm(np.cross(pc["tris"][:, 1] - pc["tris"][:, 0], pc["tris"][:, 2] - pc["tris"][:, 0]), axis=1).sum() / 2), "out %.2f" % pc.get("out", 0), pc["tris"].reshape(-1, 3).min(0).round(2), pc["tris"].reshape(-1, 3).max(0).round(2), "f11 %.2f f16 %.2f f22 %.2f med %.3f" % ((d_ < .11).mean(), (d_ < .16).mean(), (d_ < .22).mean(), np.median(d_)))
                e_ = np.ptp(pc["tris"].reshape(-1, 3), axis=0)
                shelf = e_[2] < 0.06 and e_[1] > 0.08 and np.median(d_) > 0.05    # load cover, floor, sill plates
                shelf = shelf or (e_[0] > 1.1 and e_[2] > 0.7 and np.median(d_) > 0.06)    # weather strip round the opening
                shelf = shelf or abs(pc["tris"].reshape(-1, 3)[:, 0].mean()) > np.abs(_s[:, 0]).max() - 0.02    # beside the hatch
                if pc.get("out", 0) < 0.3 and (shelf or np.mean(d_ < 0.22) < 0.93 or np.median(d_) > 0.16):
                    pc["part"] = "body"; nb += 1
                elif os.environ.get("BOOT_DEBUG"):
                    print("RESTE", pc["role"], len(pc["tris"]), pc["tris"].reshape(-1, 3).min(0).round(2), pc["tris"].reshape(-1, 3).max(0).round(2), "med %.3f" % np.median(d_))
        print("boot trim left on the body:", nb)
        if os.environ.get("BOOT_DEBUG"):
            sys.stdout.flush(); os._exit(0)
    print("seen from outside:", {r_: (sum(pc.get("out", 0) > 0.3 for pc in pieces if pc["role"] == r_), sum(pc["role"] == r_ for pc in pieces)) for r_ in ("paint", "black")})

# boot: only pieces near the hatch's top surface (the luggage tub under a glass hatch stays)
cand = [pc for pc in pieces if pc["part"] == "boot" and not pc.get("named")]
if cand:
    verts, polys = [], []
    for pc in cand:
        for t in pc["tris"]:
            polys.append([len(verts), len(verts) + 1, len(verts) + 2])
            verts += [mathutils.Vector(x) for x in t]
    tree = BVHTree.FromPolygons(verts, polys)
    for pc in cand:
        pts = np.unique(pc["tris"].reshape(-1, 3), axis=0)
        near = 0
        for x in pts:
            hit = tree.ray_cast(mathutils.Vector((x[0], x[1], 5.0)), mathutils.Vector((0, 0, -1)))
            near += hit[0] is None or x[2] >= hit[0].z - P["boot"]["surface"]
        if near < 0.7 * len(pts):
            pc["part"] = "body"

# ---- group, finish and bone of each piece ------------------------------------------------------------
LR = lambda x: "l" if x < 0 else "r"          # noqa: E731
DP = lambda x: "dside" if x < 0 else "pside"  # noqa: E731
TRIM = ("black", "chrome", "accent")


def place(pc):
    """(group, finish, bone) of a piece, or None to drop it."""
    role, part, lo, hi = pc["role"], pc["part"], pc["lo"], pc["hi"]
    c = (lo + hi) / 2
    if role == "drop":    # map "piece_roles"
        return None
    if part.startswith(("door_", "mirror_")):
        bone = ("door_%s_%s" % (DP(c[0]), "r" if part.startswith("door_r_") else "f")) if part.startswith("door_") else ("mirror_" + LR(c[0]))
        if role == "paint":
            return "paintdoor", "paint", bone
        if role == "glass":
            # door windows: real glass on the door bone (never a window bone). As dark trim they looked like
            # clay in game (2026-12-24); the fanned sheets of 2026-12-10 were damage cells. Mirror glass: chrome
            return ("glass", "glass", bone) if part.startswith("door_") else ("trimdoor", "chrome", bone)
        if role in ("lamp", "lens"):
            return "trimdoor", "chrome", bone
        dk = "door_r" if part.startswith("door_r_") else "door"
        if role == "interior" and P[dk].get("card_bone"):    # door cards as the game does them: a cabin slot, the door card's bone
            fin, slot = pc.get("look") or (None, None)
            return slot or "int_a", fin or "int", P[dk]["card_bone"] % DP(c[0])
        return "trimdoor", role if role in TRIM else "black", bone
    if part in ("bonnet", "boot"):
        bone = part + "_mesh"
        if part == "boot" and role in ("lens", "lamp") and P["boot"].get("lamps"):    # lamps on the hatch itself (map boot "lamps")
            b = P["boot"]["lamps"][int(c[0] >= 0)] if isinstance(P["boot"]["lamps"], list) else "taillight_m%d" % (1 if c[0] < 0 else 2)
            return ("lens_r", "lens", b + "_glass") if role == "lens" else ("lamps", "lamp", b) if pc["lit"] >= 0.4 else ("housing", "housing", bone)
        if role == "paint":
            return "paint", "paint", bone
        if role == "glass":
            return "glass", "glass", bone  # see the door windows above
        return "trim_b", role if role in TRIM else "black", bone
    if role == "paint":
        return "paint", "paint", "bodyshell"
    if role == "accent" and "ring_uv" in CM.get("badge", {}) and c[1] > P["lens_front_y_min"] and abs(c[0]) < 0.6:
        return "ring", "badge", "bodyshell"     # the grille's coloured ring: a flat patch of the badge texture
    if role in TRIM:
        return ("trim_a" if hi[2] <= P["underside_z_max"] else "trim_b"), role, "bodyshell"
    if role == "underside":
        return "trim_a", "black", "chassis"
    if role == "engine":
        return "trim_a", "black", "chassis"
    if role == "lamp":
        if c[1] > P["lamp_y"][0] and pc["lit"] < 0.4 and P.get("front_housing"):
            return "trim_b", P["front_housing"], "bodyshell"    # unlit reflectors: opaque trim
        if c[1] > P["lamp_y"][0]:
            return "lamps", "lamp", "headlight_" + LR(c[0])
        if c[1] < P["lamp_y"][1] and pc["lit"] < 0.4 and "housing" in budgets:
            # the lamp shader draws over the red lens (in game 2026-12-24): the unlit housing is opaque trim
            return "housing", "housing", "taillight_" + LR(c[0])
        if c[1] < P["lamp_y"][1]:
            return "lamps", "lamp", "taillight_" + LR(c[0])
        return "int_a", "int", "Interior"   # cabin displays and lights
    if role in ("glass", "lens"):
        if c[1] > P["lens_front_y_min"]:
            return "lens_f", "lens", f"headlight_{LR(c[0])}_glass"
        if c[1] < P["lens_rear_y_max"]:
            return "lens_r", "lens", f"taillight_{LR(c[0])}_glass"
        return "glass", "glass", "bodyshell"
    if role == "interior":
        fin, slot = pc.get("look") or (None, None)
        fin = fin or "int"
        if slot:
            return slot, fin, "Interior"
        s = P["seats"]
        ax0, ax1 = sorted((abs(lo[0]), abs(hi[0])))
        in_seat = (lo[0] * hi[0] >= 0 and ax0 >= s["abs_x"][0] and ax1 <= s["abs_x"][1] and lo[1] >= s["y"][0]
                   and hi[1] <= s["y"][1] and lo[2] >= s["z"][0] and hi[2] <= s["z"][1])
        if in_seat:
            return "int_b", fin, "Interior"
        return ("int_c" if hi[2] <= P.get("floor_z_max", -1) else "int_a"), fin, "Interior"
    return "trim_b", "black", "bodyshell"


# a donor without a slot for a group takes it into the next one (tags keep each part on its own bone)
FALLBACK = {"int_c": "int_a", "int_b": "int_a", "paintdoor": "paint", "trimdoor": "trim_b", "lens_f": "lens_r",
            "lens_r": "lens_f", "trim_a": "trim_b", "paintin": "paint", "cache": "trim_b"}
FALLBACK.update(CM.get("fallback", {}))    # a car's own choice of the slot that takes another group in
parts = {}  # group -> tag -> list of triangle arrays (donor frame)
# big smooth panels (map "fine": boxes of loose pieces, model frame) are not thinned with the rest of their group:
# the i8's black rear panel, cut to a quarter, looked dented in game (2026-12-24)
FINE = set()    # id() of their arrays in parts
FINE_SHARE = CM.get("fine_share", 0.5)  # of the group's budget at most


def is_fine(pc):
    return pc.get("fine") or any(np.abs(np.r_[pc["lo"], pc["hi"]] - np.array(b, float).ravel()).max() < 0.012 for b in CM.get("fine", []))


FITN = np.array(FIT, np.float64)
for pc in pieces:
    pl = place(pc)
    if pl is None:
        continue
    grp, finish, bone = pl
    if CM.get("split_hidden") and pc.get("out", 1) <= 0.3:
        grp = ({"trim_b": "cache"} if CM["split_hidden"] == "black" else {"paint": "paintin", "paintdoor": "paintin", "trim_b": "cache"}).get(grp, grp)
    seen = set()
    while grp not in budgets and grp in FALLBACK and grp not in seen:
        seen.add(grp)
        grp = FALLBACK[grp]
    t = pc["tris"].reshape(-1, 3)
    t = (np.c_[t, np.ones(len(t))] @ FITN.T)[:, :3].reshape(-1, 3, 3)
    parts.setdefault(grp, {}).setdefault(f"{finish}@b.{bone}", []).append(t)
    zone = CM.get("fine_zone")    # loose pieces wholly inside this box (model frame) keep all their triangles: a visible rear end
    zone = zone and grp == "trim_b" and pc["role"] != "engine" and (np.array(pc["lo"]) > zone[0]).all() and (np.array(pc["hi"]) < zone[1]).all()
    if zone or is_fine(pc) or (LOOKS and CM.get("fine_underside", True) and grp == "trim_a" and pc["role"] != "interior"):
        FINE.add(id(t))

# hinges on the new body (donor frame): the doors' front edge, the boot's front top edge
hinges = {}
for grp in ("paintdoor", "trimdoor"):
    for tag, ts in parts.get(grp, {}).items():
        bone = tag.split("@b.")[1]
        if tag.startswith("paint@") and bone.startswith("door_"):
            a = np.concatenate(ts).reshape(-1, 3)
            mid = a[(a[:, 2] > np.percentile(a[:, 2], 30)) & (a[:, 2] < np.percentile(a[:, 2], 70))]
            front = mid[mid[:, 1] > mid[:, 1].max() - 0.05]
            hinges[bone] = [float(front[:, 0].mean()), float(mid[:, 1].max()), None]
boot = [np.concatenate(ts).reshape(-1, 3) for g in parts.values() for tag, ts in g.items() if tag.endswith("@b.boot_mesh")]
if boot:
    a = np.concatenate(boot)
    fr = a[a[:, 1] > a[:, 1].max() - 0.05]
    hinges["boot"] = [0.0, float(a[:, 1].max()), float(fr[:, 2].max())]
bonnet = [np.concatenate(ts).reshape(-1, 3) for g in parts.values() for tag, ts in g.items() if tag.endswith("@b.bonnet_mesh")]
if bonnet:
    a = np.concatenate(bonnet)
    rear = a[a[:, 1] < a[:, 1].min() + 0.05]
    hinges["bonnet"] = [0.0, float(a[:, 1].min()), float(rear[:, 2].max())]
# the model's own rear plate: the donor's plate bone moves there (move_hinges.py: it carries a collision part
# that must stay put, openrage refuses the car otherwise), or the game's plate stays
# inside the bumper (in game 2026-12-24)
if CM.get("plate_object"):
    ob = next(o for o in bpy.data.objects if o.type == "MESH" and CM["plate_object"] in o.name)
    q = np.array([tuple(M0 @ ob.matrix_world @ v.co) for v in ob.data.vertices])
    q = (np.c_[q, np.ones(len(q))] @ FITN.T)[:, :3]
    hinges["plate_r"] = [0.0, float(q[:, 1].min()), float((q[:, 2].min() + q[:, 2].max()) / 2)]
    print("plate", hinges["plate_r"], "box", q.min(0).round(3), q.max(0).round(3))
json.dump({"scale": SCALE, "hinges": hinges}, open(os.path.join(out_dir, "hinges.json"), "w"), indent=1)
print("hinges", hinges)

# ---- the donor's own bone names ---------------------------------------------------------------------
# The rules above speak the Tulip's names. Another donor may spell a bone otherwise ("interior"), lack a
# _mesh child (the Coquette's hatch is on "boot" itself), or need a bone moved (profile alias).
ALIAS = dict(x.split("=") for x in os.environ.get("VIMOD_BONE_ALIAS", "").split(",") if "=" in x)
donor_gltf = os.environ.get("VIMOD_TULIP_GLTF")
if donor_gltf:
    _d = json.load(open(donor_gltf))
    DONOR = {_d["nodes"][j]["name"] for j in _d["skins"][0]["joints"]}
    LOWER = {b.lower(): b for b in DONOR}

    def donor_bone(b):
        b = ALIAS.get(b, b)
        if b in DONOR:
            return b
        m = re.fullmatch(r"(.+)_([lr])_glass", b)
        for alt in (LOWER.get(b.lower()), b[:-5] if b.endswith("_mesh") else None,
                    f"{m.group(1)}_glass_{m.group(2)}" if m else None):
            if alt in DONOR:
                return alt
        return "bodyshell"

    renamed, new_parts = {}, {}
    for grp, tags in parts.items():
        for tag, ts in tags.items():
            fin, b = tag.split("@b.")
            nb = donor_bone(b)
            if nb != b:
                renamed[b] = nb
            new_parts.setdefault(grp, {}).setdefault(f"{fin}@b.{nb}", []).extend(ts)
    parts = new_parts
    print("donor bones:", renamed)

# ---- thin each part on its own ------------------------------------------------------------------------


SHARP = CM.get("sharp_deg", 35.0)  # edges sharper than this split their vertices


def part_mesh(ts, name):
    bm = bmesh.new()
    for t in np.concatenate(ts):
        vs = [bm.verts.new(p) for p in t]
        try:
            bm.faces.new(vs)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)   # weld inside this part only
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(next((v for k, v in CM.get("sharp_by", {}).items() if k in name), SHARP)))
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def corners(ob):
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    me.set_sharp_from_angle(angle=math.radians(next((v for k, v in CM.get("sharp_by", {}).items() if k in ob.name), SHARP)))
    me.calc_loop_triangles()
    cn = me.corner_normals
    key_index, pos, nrm, out = {}, [], [], []
    for lt in me.loop_triangles:
        tri = []
        for li in lt.loops:
            v = me.vertices[me.loops[li].vertex_index].co
            nn = cn[li].vector
            k = (round(v.x, 5), round(v.y, 5), round(v.z, 5), round(nn.x, 3), round(nn.y, 3), round(nn.z, 3))
            i = key_index.get(k)
            if i is None:
                i = key_index[k] = len(pos)
                pos.append((v.x, v.y, v.z))
                nrm.append((nn.x, nn.y, nn.z))
            tri.append(i)
        out.append(tri)
    ev.to_mesh_clear()
    return np.array(pos, np.float64).reshape(-1, 3), np.array(nrm, np.float64).reshape(-1, 3), np.array(out, np.int64).reshape(-1, 3)


# the model's own normals: thinning and the 35 degree rule above made the paint look blotchy in game (2026-12-24)
SRC_T = np.concatenate([a for a, _ in SRC]).reshape(-1, 3) @ FITN[:3, :3].T + FITN[:3, 3]
SRC_N = np.concatenate([b for _, b in SRC])
SRC_TREE = BVHTree.FromPolygons(SRC_T.tolist(), np.arange(len(SRC_T)).reshape(-1, 3).tolist())
SRC_T = SRC_T.reshape(-1, 3, 3)


TIES = CM.get("fold_normals", False)


def source_normals(pos, nrm):
    """Each vertex's normal read off the model's own surface: the nearest triangle that faces the same way."""
    out, hits = nrm.copy(), 0
    for i, (p, n) in enumerate(zip(pos, nrm)):
        best = None
        for _, fn, fi, d in SRC_TREE.find_nearest_range(mathutils.Vector(p), 0.008):
            dot = fn.x * n[0] + fn.y * n[1] + fn.z * n[2]
            if TIES:   # on a fold several faces touch the point: the one facing most like the vertex wins (white glints, 2026-12-24)
                if dot > 0.6 and (best is None or d - 0.004 * dot < best[0]):
                    best = (d - 0.004 * dot, fi)
            elif dot > 0.6 and (best is None or d < best[0]):
                best = (d, fi)
        if best is None:
            continue
        a, b, c = SRC_T[best[1]]
        v0, v1, v2 = b - a, c - a, p - a
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if den < 1e-18:
            continue
        w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        w = np.clip([1 - w1 - w2, w1, w2], 0, 1)
        m = w @ SRC_N[best[1]]
        ln = np.linalg.norm(m)
        if ln > 1e-6 and (m @ n) / ln > 0.3:
            out[i] = m / ln
            hits += 1
    return out, hits


SLIVER_EDGE = 0.8


def slivers(pos, idx):
    e = np.stack([np.linalg.norm(pos[idx[:, a]] - pos[idx[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
    longest = e.max(1)
    area = 0.5 * np.linalg.norm(np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]]), axis=1)
    return (longest > SLIVER_EDGE) & (2 * area / np.maximum(longest, 1e-9) < longest / 15)


def split_long(pos, nrm, idx):
    """Halve every triangle with an edge over SLIVER_EDGE at its longest edge's midpoint until none is
    left (wide flat panels: underbody, floor). Slivers are dropped before this, so only wide ones remain."""
    pos, nrm, idx = list(map(tuple, pos)), list(map(tuple, nrm)), [tuple(t) for t in idx]
    out, mids = [], {}
    while idx:
        t = idx.pop()
        e = [np.linalg.norm(np.subtract(pos[t[k]], pos[t[(k + 1) % 3]])) for k in range(3)]
        k = int(np.argmax(e))
        if e[k] <= SLIVER_EDGE:
            out.append(t)
            continue
        a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
        key = (min(a, b), max(a, b))
        if key not in mids:
            mids[key] = len(pos)
            pos.append(tuple((np.add(pos[a], pos[b])) / 2))
            n = np.add(nrm[a], nrm[b])
            nrm.append(tuple(n / (np.linalg.norm(n) + 1e-9)))
        m = mids[key]
        idx += [(a, m, c), (m, b, c)]
    return np.array(pos).reshape(-1, 3), np.array(nrm).reshape(-1, 3), np.array(out, np.int64).reshape(-1, 3)


def thin(ob, vb, tb):
    mod = ob.modifiers.new("dec", "DECIMATE")
    ratio = 1.0
    for _ in range(24):
        mod.ratio = ratio
        pos, nrm, idx = corners(ob)
        if len(pos) <= vb and len(idx) <= tb:
            break
        ratio *= max(0.2, min(0.97, min(vb / max(len(pos), 1), tb / max(len(idx), 1)) * 0.98))
    return pos, nrm, idx, ratio


report = []
for grp, (vb, tb) in budgets.items():
    tags = list(parts.get(grp, {}))
    if not tags:
        print(f"group {grp}: empty")
        continue
    units = {}  # (tag, fine) -> triangle arrays
    for t in tags:
        for x in parts[grp][t]:
            units.setdefault((t, id(x) in FINE), []).append(x)
    obs = {u: part_mesh(ts, f"{grp}:{u[0]}:{u[1]}") for u, ts in units.items()}
    full = {u: corners(obs[u]) for u in units}
    nv = sum(len(f[0]) for f in full.values())
    nt = sum(len(f[2]) for f in full.values())
    # each part gets the share of the budget its size asks for; small parts are left whole when they can be
    fnv = sum(len(f[0]) for u, f in full.items() if u[1])
    fnt = sum(len(f[2]) for u, f in full.items() if u[1])
    kf = min(1.0, FINE_SHARE * vb / fnv, FINE_SHARE * tb / fnt) if fnv else 1.0
    # vertices and triangles each against their own budget (2026-12-24: one factor for both left 45% of it unused); 2% left for splitting
    kv, kt = min(1.0, (0.98 * vb - kf * fnv) / max(nv - fnv, 1)), min(1.0, (0.98 * tb - kf * fnt) / max(nt - fnt, 1))
    P_, N_, I_, T_ = [], [], [], []
    at = 0
    for u in units:
        t, ti, kuv, kut = u[0], tags.index(u[0]), kf if u[1] else kv, kf if u[1] else kt
        fv, ft = len(full[u][0]), len(full[u][2])
        pos, nrm, idx, ratio = thin(obs[u], max(3, int(fv * kuv)), max(1, int(ft * kut)))
        bad = slivers(pos, idx)
        idx = idx[~bad]
        n_before = len(idx)
        lo, hi = full[u][0].min(0) - 0.05, full[u][0].max(0) + 0.05  # decimate can throw a vertex far away: halving that triangle never ends
        far = ~((pos >= lo) & (pos <= hi)).all(1)[idx].all(1)
        if far.any():
            print(f"  {u}: {int(far.sum())} triangles thrown outside the part dropped")
            idx = idx[~far]
        pos, nrm, idx = split_long(pos, nrm, idx)
        split = len(idx) - n_before
        used = np.unique(idx)
        remap = np.full(len(pos), -1)
        remap[used] = np.arange(len(used))
        P_.append(pos[used]); N_.append(nrm[used]); I_.append(remap[idx] + at); T_.append(np.full(len(used), ti))
        at += len(used)
        report.append(f"  {grp:9s} {t + (' FINE' if u[1] else ''):34s} {ft:6d} -> {len(idx):6d} tris (ratio {ratio:.2f}, {int(bad.sum())} slivers dropped"
                      + (f", {split} triangles added splitting wide ones" if split else "") + ")")
    pos, nrm, idx, tag = np.concatenate(P_), np.concatenate(N_), np.concatenate(I_), np.concatenate(T_)
    nrm, hits = source_normals(pos, nrm)
    report.append(f"  {grp:9s} normals from the model: {hits} of {len(pos)}")
    # the budget is shared out by rounding down, so this always fits; check anyway
    assert len(pos) <= vb and len(idx) <= tb, (grp, len(pos), len(idx))
    np.savez(os.path.join(out_dir, grp + ".npz"), pos=pos.astype(np.float32), nrm=nrm.astype(np.float32),
             uv=np.zeros((len(pos), 2), np.float32), idx=idx.astype(np.uint32), tag=tag.astype(np.uint8), tags=np.array(tags))
    print(f"group {grp}: {nt} -> {len(idx)} tris, {nv} -> {len(pos)} verts (budget {vb}:{tb})")
print("\n".join(report))

# ---- badges: their own group, own UVs, roundels first ----------------------------------------------
if BADGE and "badge" in budgets:
    vb, tb = budgets["badge"]
    T = np.array([b[0] for b in BADGE], np.float64)
    T = (np.c_[T.reshape(-1, 3), np.ones(len(T) * 3)] @ FITN.T)[:, :3].reshape(-1, 3, 3)
    U = np.array([b[1] for b in BADGE], np.float64)
    # glTF frame (v down) for the choice: the roundel is the top-left quarter of the vecarz badge atlas
    cu, cv = U[:, :, 0].mean(1) % 1, (1 - U[:, :, 1].mean(1)) % 1
    # only the roundels (the other badges are cut-outs on quads, and the donor's badge texture is opaque),
    # not the wheel centre caps (same mesh; the donor's wheels stay, |x| past the body side). The vecarz
    # roundel is the disc centred at (0.25, 0.75) of its atlas, in the glTF frame of the image embedded in
    # the .glb (the loose PNGs that came with it are upside down)
    rc = CM.get("badge", {}).get("roundel", [0.25, 0.75, 0.26])
    order = np.nonzero(((cu - rc[0]) ** 2 + (cv - rc[1]) ** 2 < rc[2] ** 2) & (np.abs(T[:, :, 0].mean(1)) < 0.6) | CM.get("badge", {}).get("all", False))[0]
    key_of, pos, uv, idx = {}, [], [], []
    kept = 0
    for i in order:
        tri = []
        for k in range(3):
            key = (tuple(np.round(T[i, k], 5)), tuple(np.round(U[i, k], 5)))
            if key not in key_of:
                key_of[key] = len(pos)
                pos.append(T[i, k]); uv.append(U[i, k])
            tri.append(key_of[key])
        if len(pos) > vb or len(idx) + 1 > tb:
            break
        idx.append(tri)
        kept += 1
    used = sorted({v for t in idx for v in t})
    remap = {v: n for n, v in enumerate(used)}
    pos, uv = np.array([pos[v] for v in used]), np.array([uv[v] for v in used])
    idx = np.array([[remap[v] for v in t] for t in idx])
    nrm = np.zeros_like(pos)
    for a, b, c in idx:
        nn = np.cross(pos[b] - pos[a], pos[c] - pos[a])
        nrm[[a, b, c]] += nn
    n_round = len(pos)
    if parts.get("ring"):
        rp, rn, ri, _ = thin(part_mesh([t for ts in parts.pop("ring").values() for t in ts], "ring"),
                             vb - len(pos), tb - len(idx))
        rn, _ = source_normals(rp, rn)
        idx = np.concatenate([idx, ri + len(pos)])
        pos, nrm = np.concatenate([pos, rp]), np.concatenate([nrm, rn])
        uv = np.concatenate([uv, np.tile([CM["badge"]["ring_uv"][0], 1 - CM["badge"]["ring_uv"][1]], (len(rp), 1))])
        print(f"group badge: ring {len(ri)} tris, {len(rp)} verts")
    # the badge's bone: the part its centre lies on (the front roundel is on the bonnet)
    bone = "bodyshell"
    bones = np.array(["bonnet_mesh" if p_[1] > P["bonnet"]["y_min"] - 0.2
                      else "steeringwheel" if -1.0 < p_[1] < 1.2 else "bodyshell" for p_ in pos])
    bones[n_round:] = "bodyshell"
    tags = sorted(set(bones))
    if donor_gltf:
        tags_d = [donor_bone(t) for t in tags]
    else:
        tags_d = tags
    tag = np.array([tags.index(b) for b in bones])
    np.savez(os.path.join(out_dir, "badge.npz"), pos=pos.astype(np.float32), nrm=nrm.astype(np.float32),
             uv=uv.astype(np.float32), idx=idx.astype(np.uint32), tag=tag.astype(np.uint8),
             tags=np.array([f"badge@b.{t}" for t in tags_d]))
    print(f"group badge: {len(BADGE)} -> {kept} tris (roundels only), {len(pos)} verts (budget {vb}:{tb})")

unbudgeted = set(parts) - set(budgets)  # "ring" is here when there was no badge slot
if unbudgeted:
    print("no budget (dropped):", {g: sum(len(np.concatenate(v)) for v in parts[g].values()) for g in unbudgeted})
