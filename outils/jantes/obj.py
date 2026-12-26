import bpy,sys,numpy as np,mathutils
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
from collections import Counter
c=Counter()
for o in bpy.data.objects:
    if o.type=='MESH' and any('Wheel' in (m.material.name if m.material else '') for m in o.material_slots):
        q=np.array([o.matrix_world@mathutils.Vector(x) for x in o.bound_box]);p=o.parent;c[(p.name if p else '-',p.parent.name if p and p.parent else '-')]+=len(o.data.polygons)
        if len(o.data.polygons)>800:print('OBJ',o.name[:40],len(o.data.polygons),q.min(0).round(3),q.max(0).round(3))
print('PARENTS',c.most_common(12))
