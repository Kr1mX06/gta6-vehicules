import bpy,sys,numpy as np
sys.path.insert(0,'.')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in sorted([o for o in bpy.data.objects if o.type=='MESH'],key=lambda o:o.name):
    m=o.data.materials[0].name
    if not any(k in m for k in('1228010001','Glass_Light','Glass_006','Light1')):continue
    me=o.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);w=np.array(o.matrix_world)
    p=(co.reshape(-1,3)@w[:3,:3].T+w[:3,3])*100;p[:,:2]*=-1
    _,inv=np.unique(p.round(4),axis=0,return_inverse=True);inv=inv.ravel();par=np.arange(inv.max()+1)
    def f(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    T=np.array([list(q.vertices) for q in me.polygons]);
    for a,b,c in inv[T]:
        a,b,c=f(a),f(b),f(c);par[b]=a;par[f(c)]=a
    r=np.array([f(x) for x in inv]);tr=r[T[:,0]]
    u,k=np.unique(tr,return_counts=True);L=sorted(zip(k,u),reverse=True)
    print('##',o.name[:60],m,'tri',len(T),'soudes',len(par),'morceaux',len(L))
    for kk,uu in L[:5]:
        q=p[r==uu];print('     ',kk,len(np.unique(inv[r==uu])),q.min(0).round(2),q.max(0).round(2))
