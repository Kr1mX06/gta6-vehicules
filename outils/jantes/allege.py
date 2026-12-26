# blender -b -P allege.py -- <in.npz> <out.npz> <tri> : soude puis allege (decimate) une jante normalisee
import bpy,sys,numpy as np
a,o,t=sys.argv[sys.argv.index('--')+1:];d=np.load(a);P=d['pos'];p,j=np.unique(P.reshape(-1,3).round(5),axis=0,return_inverse=True);j=j.reshape(-1,3);j=j[(j[:,0]!=j[:,1])&(j[:,1]!=j[:,2])&(j[:,0]!=j[:,2])];_,u=np.unique(np.sort(j,1),axis=0,return_index=True);j=j[np.sort(u)]
bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('a');m.from_pydata(p.tolist(),[],j.tolist());b=bpy.data.objects.new('a',m);bpy.context.collection.objects.link(b);n=len(j);t=int(t)
if n>t:
    q=b.modifiers.new('d','DECIMATE');q.ratio=t/n;q.use_collapse_triangulate=True
e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();v=np.array([x.co for x in e.vertices]);f=np.array([x.vertices for x in e.loop_triangles]);np.savez(o,pos=v,idx=f);print('ALLEGE',n,'->',len(f),'sommets',len(v))
