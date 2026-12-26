"""blender -b -P allege_vernis.py -- <groups> <som max> <tri max> : allege couche de vernis coffre, normales reprises de la piece, ecart au-dessus de la piece controle."""
import bpy,sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
g,sm,tm=sys.argv[sys.argv.index('--')+1:];sm,tm=int(sm),int(tm);W=f'game/custom/i8v11/{g}/';G=dict(np.load(W+'glass_avant_coffre.npz'));b=np.load(W+'trim_b.npz');s=np.load(f'game/custom/i8v13/verni_{g}.npy');I=b['idx'].astype(int)[s];P=b['pos'][I].astype(float);N=b['nrm'][I].astype(float)
u,r=np.unique(P.reshape(-1,3).round(5),axis=0,return_inverse=True);F=r.reshape(-1,3);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F,P,N=F[ok],P[ok],N[ok]
R=BVHTree.FromPolygons([tuple(x) for x in u],[tuple(map(int,f)) for f in F]);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sens=np.sign((fn*N.mean(1)).sum(1));fn*=sens[:,None];fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
def base(ratio):
    m=bpy.data.meshes.new('v');m.from_pydata([tuple(x) for x in u],[],[tuple(map(int,f)) for f in F]);o=bpy.data.objects.new('v',m);bpy.context.collection.objects.link(o);d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();V=np.array([v.co[:] for v in e.vertices]);T=np.array([t.vertices[:] for t in e.loop_triangles]);bpy.data.objects.remove(o);return V,T
def coins(V,T):
    p=V[T];c=p.mean(1);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;A=np.zeros_like(p)
    for t in range(len(T)):
        i=R.find_nearest(Vector(c[t]))[2]
        if n[t]@fn[i]<0:n[t]*=-1;T[t]=T[t][::-1];p[t]=p[t][::-1]
        for k in range(3):
            q=p[t,k]*.97+c[t]*.03;h=[(x[3],x[2]) for x in R.find_nearest_range(Vector(q),.004)] or [(0,R.find_nearest(Vector(q))[2])];j=min(h,key=lambda z:z[0]+.006*(1-fn[z[1]]@n[t]))[1]
            a=P[j];M=np.c_[a[1]-a[0],a[2]-a[0]];w=np.linalg.lstsq(M,q-a[0],rcond=None)[0].clip(0,1);z=N[j,0]*(1-w.sum())+N[j,1]*w[0]+N[j,2]*w[1];z/=np.linalg.norm(z)+1e-12;A[t,k]=z if z@n[t]>.2 else n[t]
    L={}      # une normale par sommet et par face lisse (aretes vives gardees)
    for t in range(len(T)):
        for k in range(3):
            for c in L.setdefault(int(T[t,k]),[]):
                if c[0]@A[t,k]>.94*np.linalg.norm(c[0]):c[0]=c[0]+A[t,k];c[1].append((t,k));break
            else:L[int(T[t,k])].append([A[t,k].copy(),[(t,k)]])
    for l in L.values():
        for z,w in l:
            for t,k in w:A[t,k]=z/np.linalg.norm(z)
    return p,A
for ratio in np.arange(.95,.2,-.05):
    V,T=base(float(ratio));p,A=coins(V,T);q=p+A*.0015;Q=np.round(np.c_[q.reshape(-1,3),A.reshape(-1,3)*.05],4);_,i,rr=np.unique(Q,axis=0,return_index=True,return_inverse=True)
    print('ratio %.2f'%ratio,'tri',len(T),'som',len(i),flush=True)
    if len(G['pos'])+len(i)<=sm and len(G['idx'])+len(T)<=tm:break
else:raise SystemExit('trop gros')
# points de la piece restes au-dessus du vernis : releve
w=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.5,.5,0],[0,.5,.5],[.5,0,.5]]);S=BVHTree.FromPolygons([tuple(x) for x in q.reshape(-1,3)],[(3*k,3*k+1,3*k+2) for k in range(len(q))]);H=[]
for t in range(len(P)):
    for x in w@P[t]:
        l=S.ray_cast(Vector(x-fn[t]*.01),Vector(fn[t]),.03);H.append(l[3]-.01 if l[0] else np.nan)
H=np.array(H);print('hauteur vernis mm : min %.2f  p1 %.2f  med %.2f  max %.2f ; sous piece %.2f%% ; sans vernis %.2f%%'%(*(1000*np.nanpercentile(H,(0,1,50,100))),100*np.nanmean(H<0),100*np.isnan(H).mean()))
rr=rr.ravel();k=len(G['pos']);t=G['tags'].tolist().index('glass@b.bodyshell')
for a,v in(('pos',q.reshape(-1,3)),('nrm',A.reshape(-1,3)),('uv',np.zeros((len(q)*3,2)))):G[a]=np.concatenate([G[a],v[i].astype('f4')])
G['tag']=np.r_[G['tag'],np.full(len(i),t,G['tag'].dtype)];G['idx']=np.concatenate([G['idx'],(rr.reshape(-1,3)+k).astype(G['idx'].dtype)]);np.savez(W+'glass.npz',**G);print(g,'verre som',len(G['pos']),'tri',len(G['idx']))
