"""blender -b -P remplit.py -- <contours.npz> <sortie.npz> : contours 2D (nom_k = n x 2) -> triangles 2D pleins, trous compris."""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];z=np.load(a[0]);out={}
for nom in sorted({k.rsplit('_',1)[0] for k in z.files}):
    cu=bpy.data.curves.new(nom,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
    for k in z.files:
        if k.rsplit('_',1)[0]!=nom:continue
        p=z[k];s=cu.splines.new('POLY');s.points.add(len(p)-1);s.points.foreach_set('co',np.c_[p,np.zeros(len(p)),np.ones(len(p))].ravel());s.use_cyclic_u=True
    o=bpy.data.objects.new(nom,cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();me.calc_loop_triangles();c=np.zeros(3*len(me.vertices));me.vertices.foreach_get('co',c);i=np.zeros(3*len(me.loop_triangles),int);me.loop_triangles.foreach_get('vertices',i)
    out[nom+'_v']=c.reshape(-1,3)[:,:2];out[nom+'_t']=i.reshape(-1,3);print(nom,len(out[nom+'_v']),len(out[nom+'_t']))
np.savez(a[1],**out)
