"""blender -b -P bas_allege.py -- <entree.npz> <sortie.npz> : P,F,K (classe ; 3 = dessous, sert seulement a fermer), n -> coque fermee (volume rempli depuis dehors, pas 2,8 cm) plaquee sur la voiture, allegee, classe par face"""
import bpy,sys,numpy as np;from mathutils import Vector;from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:];z=np.load(a[0]);P,F,K,n=z['P'],z['F'],z['K'],int(z['n']);h=.028;T=P[F]
r=np.random.default_rng(0);ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;c=np.minimum((ar/(.011**2)).astype(int)+3,60000);i=np.repeat(np.arange(len(T)),c);u,v=r.random((2,len(i)));q=u+v>1;u[q],v[q]=1-u[q],1-v[q];S=T[i,0]+u[:,None]*(T[i,1]-T[i,0])+v[:,None]*(T[i,2]-T[i,0])
lo=P.min(0)-6*h;N=np.ceil((P.max(0)+6*h-lo)/h).astype(int);s=np.zeros(N,bool);x=((S-lo)/h).astype(int);s[tuple(x.T)]=True
k=s.any(2);kb=int((np.percentile(P[:,2],2)+.06-lo[2])/h);dedans=np.zeros(N[:2],bool)   # plancher ferme sous la caisse
for y in range(N[1]):
    w=np.flatnonzero(k[:,y])
    if len(w):dedans[w[0]:w[-1]+1,y]=True
s[:,:,kb]|=dedans
def gonfle(m,k=1):
    for _ in range(k):
        q=m.copy()
        for d in range(3):
            g=[slice(None)]*3;f=[slice(None)]*3;g[d]=slice(1,None);f[d]=slice(None,-1);q[tuple(g)]|=m[tuple(f)];q[tuple(f)]|=m[tuple(g)]
        m=q
    return m
s0=s;s=gonfle(s,2)   # ferme jeux de portes, calandre
o=np.zeros(N,bool);o[0]=o[-1]=True;o[:,0]=o[:,-1]=True;o[:,:,0]=o[:,:,-1]=True;o&=~s
while 1:
    m=o.copy()
    for d in range(3):
        g=[slice(None)]*3;f=[slice(None)]*3;g[d]=slice(1,None);f[d]=slice(None,-1);m[tuple(g)]|=o[tuple(f)];m[tuple(f)]|=o[tuple(g)]
    m&=~s
    if m.sum()==o.sum():break
    o=m
o=gonfle(o,2)&~s0;p=~o;Q=[];co=np.array([[0,0],[1,0],[1,1],[0,1]])
for d in range(3):
    e=[(d+1)%3,(d+2)%3]
    for sg in(0,1):
        w=np.roll(p,1 if sg==0 else -1,d);b=np.argwhere(p&~w)
        t=np.repeat(b[:,None],4,1).astype(int);t[:,:,d]+=sg;t[:,:,e[0]]+=co[:,0];t[:,:,e[1]]+=co[:,1];Q.append(t if sg else t[:,::-1])
Q=np.concatenate(Q);uq,iv=np.unique(Q.reshape(-1,3),axis=0,return_inverse=True);iv=iv.reshape(-1,4);X=uq*h+lo
me=bpy.data.meshes.new('x');me.from_pydata(X.tolist(),[],iv.tolist());ob=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(ob)
vis=K<3
q=ob.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.024;q=ob.modifiers.new('l','SMOOTH');q.iterations=6;q.factor=.6;bpy.context.view_layer.update();import bmesh
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();bm=bmesh.new();bm.from_mesh(e);B=BVHTree.FromPolygons(P.tolist(),F[vis].tolist())
for x in bm.verts:   # plaque sur la vraie surface, seulement si proche et du meme cote
    j=B.find_nearest(x.co,.05)
    if j[0] is not None and abs(j[1].dot(x.normal))>.45:x.co=x.co.lerp(j[0],.9)
bmesh.ops.triangulate(bm,faces=bm.faces[:]);me=bpy.data.meshes.new('y');bm.to_mesh(me);nm=sum(not x.is_manifold for x in bm.edges);bm.free();ob=bpy.data.objects.new('y',me);bpy.context.scene.collection.objects.link(ob);A_=sum(p.area for p in me.polygons);print('aire m2 %.1f'%A_,'soude',len(me.polygons),'bords non fermes',nm)
for _ in range(4):   # allegement en plusieurs passes : 1 seule reste bloquee
    q=ob.modifiers.new('d','DECIMATE');q.use_collapse_triangulate=True;q.ratio=max(.02,min(1,n/len(ob.data.polygons)));bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();ob.data=me;print('passe',len(me.polygons))
    if len(me.polygons)<=n*1.03:break
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.012);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
bpy.context.view_layer.update()
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();V=np.zeros(3*len(e.vertices));e.vertices.foreach_get('co',V);V=V.reshape(-1,3);G=np.zeros(3*len(e.loop_triangles),int);e.loop_triangles.foreach_get('vertices',G);G=G.reshape(-1,3)
Kv=K[vis];M=[]
for t in V[G]:
    vo=[0.]*3
    for w in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
        j=B.find_nearest(Vector((np.array(w)[:,None]*t).sum(0)))
        vo[int(Kv[j[2]])]+=1 if j[3]<.06 else .1
    M.append(int(np.argmax(vo)))
M=np.array(M);nz=np.cross(V[G][:,1]-V[G][:,0],V[G][:,2]-V[G][:,0]);M[(nz[:,2]<-.8*np.linalg.norm(nz,axis=1))]=1
print('ALLEGE coque',len(iv)*2,'->',len(M));np.savez(a[1],P=V,F=G,K=M)
