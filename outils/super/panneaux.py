# panneaux.py -- <glb> <sortie.txt> : iles (pieces detachees) par objet, repere modele metres, +Y avant ; + vides (roues)
import bpy,sys,numpy as np
from mathutils import Matrix
src,out=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src);bpy.context.view_layer.update()
M0=np.array(Matrix.Rotation(np.pi,4,'Z')@Matrix.Scale(100,4));f=open(out,'w',encoding='utf8')
for o in bpy.data.objects:
    if o.type=='EMPTY':
        p=M0@np.array(o.matrix_world)[:,3];print('VIDE',o.name,'enfants',len(o.children_recursive),p[:3].round(3),file=f)
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith(('Icosphere','polySurface')):continue
    me=o.data;n=len(me.vertices);W=M0@np.array(o.matrix_world)
    co=np.empty(n*3);me.vertices.foreach_get('co',co);co=np.c_[co.reshape(-1,3),np.ones(n)]@W.T
    e=np.empty(len(me.edges)*2,np.int64);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    lab=np.arange(n)
    while True:
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]);new=lab.copy();np.minimum.at(new,e[:,0],m);np.minimum.at(new,e[:,1],m);new=new[new]
        if (new==lab).all():break
        lab=new
    me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,np.int64);me.loop_triangles.foreach_get('vertices',t);tl=lab[t.reshape(-1,3)[:,0]]
    print('OBJ',o.name,'|',me.materials[0].name if me.materials else '-',len(tl),file=f)
    u,inv,c=np.unique(tl,return_inverse=True,return_counts=True)
    order=np.argsort(lab,kind='stable');sl=lab[order]
    for k in np.argsort(-c):
        i=order[np.searchsorted(sl,u[k]):np.searchsorted(sl,u[k],side='right')];q=co[i,:3]
        print('  ',c[k],q.min(0).round(2),q.max(0).round(2),file=f)
