"""blender -b -P allege.py -- <entree.npz> <sortie.npz> : P{i},U{i},F{i},n{i}=triangles voulus -> pieces allegees, dessin (uv) garde."""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];z=np.load(a[0]);out={}
for k in [k[1:] for k in z.files if k[0]=='n']:
    P,U,F=z['P'+k],z['U'+k],z['F'+k];me=bpy.data.meshes.new(k);me.from_pydata(P.tolist(),[],F.tolist());me.update();ly=me.uv_layers.new();vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);ly.data.foreach_set('uv',U[vi].ravel())
    o=bpy.data.objects.new(k,me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=float(z['n'+k])/len(F);m.use_collapse_triangulate=True;bpy.context.view_layer.update()
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();n=len(e.loop_triangles);V=np.zeros(3*len(e.vertices));e.vertices.foreach_get('co',V);V=V.reshape(-1,3);L=np.zeros(3*n,int);e.loop_triangles.foreach_get('loops',L);w=np.zeros(len(e.loops),int);e.loops.foreach_get('vertex_index',w);u=np.zeros(2*len(e.loops));e.uv_layers.active.data.foreach_get('uv',u)
    out['P'+k]=V[w[L]].reshape(-1,3,3);out['U'+k]=u.reshape(-1,2)[L].reshape(-1,3,2);print(k,len(F),n)
np.savez(a[1],**out)
