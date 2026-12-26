# blender -b --factory-startup --disable-autoexec -P extrait.py -- <map.json> <model> <out.npz> : roue avant gauche ET arriere gauche du modele, repere moyeu (x = vers exterieur, metres)
import bpy,sys,json,math,mathutils,numpy as np
mp,src,out=sys.argv[sys.argv.index('--')+1:];CM=json.load(open(mp,encoding='utf8'));imp=CM['import']
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
M0=mathutils.Matrix.Rotation(math.radians(imp.get('turn_z_deg',0)),4,'Z')@mathutils.Matrix.Scale(imp.get('scale',1),4)
W=CM['wheels'];ob=set();H=[mathutils.Vector(h) for h in W.get('hubs',[])]
for n in W.get('empties',[]):
    e=bpy.data.objects[n];H.append(M0@e.matrix_world.translation);ob|=set(e.children_recursive)
ob|={o for o in bpy.data.objects if any(k in o.name for k in W.get('objects',[])+(['3DWheel'] if 'aventador' in mp else []))}
ob|={c for o in bpy.data.objects for k in imp.get('drop_empties',[]) if k in o.name for c in o.children_recursive}
dg=bpy.context.evaluated_depsgraph_get();R={};print('MOYEUX',[tuple(round(x,3) for x in h) for h in H])
for bout,h in(('av',min((h for h in H if h.y>0),key=lambda h:h.x)),('ar',min((h for h in H if h.y<0),key=lambda h:h.x))):
    P=[];N=[];U=[];M=[];ms=[]
    for o in ob:
        if o.type!='MESH':continue
        m=o.evaluated_get(dg).to_mesh();m.calc_loop_triangles();n=len(m.vertices)
        if not n:continue
        A=np.array(M0@o.matrix_world);v=np.empty(n*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@A[:3,:3].T+A[:3,3]-np.array(h)
        t=len(m.loop_triangles);iv=np.empty(t*3,int);m.loop_triangles.foreach_get('vertices',iv);il=np.empty(t*3,int);m.loop_triangles.foreach_get('loops',il);mi=np.empty(t,int);m.loop_triangles.foreach_get('material_index',mi)
        ln=np.empty(len(m.loops)*3);m.corner_normals.foreach_get('vector',ln);ln=ln.reshape(-1,3)@np.linalg.inv(A[:3,:3]);ln/=np.linalg.norm(ln,axis=1)[:,None]+1e-12
        uv=np.zeros(len(m.loops)*2)
        if m.uv_layers:m.uv_layers[0].data.foreach_get('uv',uv)
        T=v[iv].reshape(-1,3,3);c=T.mean(1);k=(abs(c[:,0])<.35)&(np.hypot(c[:,1],c[:,2])<.42)
        if not k.any():continue
        if np.linalg.det(A[:3,:3])<0:T=T[:,::-1];il=il.reshape(-1,3)[:,::-1].reshape(-1)
        P.append(T[k]);N.append(ln[il].reshape(-1,3,3)[k]);U.append(uv.reshape(-1,2)[il].reshape(-1,3,2)[k])
        for q in mi[k]:
            nm=o.name.split('.')[0]+'|'+(o.material_slots[q].material.name if q<len(o.material_slots) and o.material_slots[q].material else '-')
            if nm not in ms:ms.append(nm)
            M.append(ms.index(nm))
    P=np.concatenate(P);N=np.concatenate(N);P[...,0]*=-1;N[...,0]*=-1;P=P[:,::-1];N=N[:,::-1];U=np.concatenate(U)[:,::-1];M=np.array(M)
    R.update({bout+'_pos':P.astype('f4'),bout+'_nrm':N.astype('f4'),bout+'_uv':U.astype('f4'),bout+'_mat':M.astype('i2'),bout+'_noms':np.array(ms)})
    for i,n in enumerate(ms):
        q=P[M==i].reshape(-1,3);r=np.hypot(q[:,1],q[:,2]);print('MAT',bout,n,'tri',int((M==i).sum()),'rayon %.3f-%.3f x %.3f..%.3f'%(r.min(),r.max(),q[:,0].min(),q[:,0].max()))
np.savez_compressed(out,**R)
