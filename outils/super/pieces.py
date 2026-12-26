# liste objet x matiere d'un .glb : triangles + boite en repere voiture (metres, avant = -y source)
import bpy,sys,numpy as np
from mathutils import Vector as V
src=sys.argv[-1];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src);bpy.context.view_layer.update()
M=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icosphere')]
A=np.array([o.matrix_world@V(c) for o in M for c in o.bound_box]);lo,hi=A.min(0),A.max(0);print('DIM',lo,hi)
for o in sorted(M,key=lambda o:o.name):
    P=np.array([o.matrix_world@v.co for v in o.data.vertices]);m=o.data.materials[0] if o.data.materials else None
    t=''
    if m and m.use_nodes:t=','.join(n.image.name[:26] for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
    pa=o.parent.name[:22] if o.parent else ''
    print('P',o.name[:40],'|',m.name[:38] if m else '-','|',pa,'|',len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons),P.min(0).round(4),P.max(0).round(4),t)
