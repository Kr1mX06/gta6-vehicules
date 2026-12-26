"""blender -b -P logos_src.py -- <glb> <sortie.npz> : triangles bruts (repere monde du .glb) par materiau, pour refaire les logos en relief."""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=a[0]);out={}
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='MESH':continue
    me=o.data;me.calc_loop_triangles();n=len(me.vertices);c=np.zeros(3*n);me.vertices.foreach_get('co',c);M=np.array(o.matrix_world);P=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    I=np.zeros(3*len(me.loop_triangles),int);me.loop_triangles.foreach_get('vertices',I);L=np.zeros(len(I),int);me.loop_triangles.foreach_get('loops',L)
    uv=np.zeros(2*len(me.loops))
    if me.uv_layers:me.uv_layers[0].data.foreach_get('uv',uv)
    m=o.name+'|'+(me.materials[0].name if me.materials and me.materials[0] else '');out[m+'|p']=P[I].reshape(-1,3,3).astype('f4');out[m+'|u']=uv.reshape(-1,2)[L].reshape(-1,3,2).astype('f4')
np.savez(a[1],**out);print('OK',len(out)//2)
