"""blender -b -P allege_noir.py -- <groups> <proportion gardee> <som verre max> <tri verre max>
Noir arriere BMW (y<-.75) allege d'un seul tenant (bords et avant intacts), puis vernis = memes triangles vus de dehors, +1,5 mm."""
import bpy,sys,os,shutil,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
g,ratio,sm,tm=sys.argv[sys.argv.index('--')+1:];ratio,sm,tm=float(ratio),int(sm),int(tm);W=f'game/custom/i8v11/{g}/'
if not os.path.exists(W+'trim_b_avant_coffre.npz'):shutil.copy2(W+'trim_b.npz',W+'trim_b_avant_coffre.npz')
b=dict(np.load(W+'trim_b_avant_coffre.npz'));G=dict(np.load(W+'glass_avant_coffre.npz'));I=b['idx'].astype(int);k=b['tags'].tolist().index('black@b.bodyshell');nb=np.flatnonzero(b['tag'][I[:,0]]==k);vus=np.isin(nb,np.load(f'game/custom/i8v13/verni_{g}.npy'))
P=b['pos'][I[nb]].astype(float);N=b['nrm'][I[nb]].astype(float);u,r=np.unique(P.reshape(-1,3).round(5),axis=0,return_inverse=True);F=r.reshape(-1,3);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F,P,N,vus=F[ok],P[ok],N[ok],vus[ok]
q=P.mean(1);ar=(q[:,1]<-.5)&(q[:,1]>-2.3)&(q[:,2]>.15);E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);e,ne=np.unique(E,axis=0,return_counts=True);libre=np.ones(len(u),bool);libre[F[~ar].ravel()]=False;libre[e[ne!=2].ravel()]=False;print(g,'noir',len(F),'arriere',ar.sum(),'vus',vus.sum(),'sommets libres',libre.sum(),'/',len(u))
fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sg=np.sign((fn*N.mean(1)).sum(1));F[sg<0]=F[sg<0][:,::-1];fn*=sg[:,None];fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;R=BVHTree.FromPolygons([tuple(x) for x in u],[tuple(map(int,f)) for f in F])
m=bpy.data.meshes.new('v');m.from_pydata([tuple(x) for x in u],[],[tuple(map(int,f)) for f in F]);o=bpy.data.objects.new('v',m);bpy.context.collection.objects.link(o);vg=o.vertex_groups.new(name='l');vg.add(np.flatnonzero(libre).tolist(),1.,'REPLACE')
d=o.modifiers.new('d','DECIMATE');d.use_collapse_triangulate=True;d.vertex_group='l';d.vertex_group_factor=1.;cible=ratio*ar.sum()+(~ar).sum();d.ratio=cible/len(F)
x=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();x.calc_loop_triangles();V=np.array([v.co[:] for v in x.vertices]);T=np.array([t.vertices[:] for t in x.loop_triangles])
C=set(map(tuple,V.round(5)));print('tri',len(T),'fixes perdus',sum(tuple(z) not in C for z in u[~libre].round(5)))
p=V[T];c=p.mean(1);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);aire=np.linalg.norm(n,axis=1);n/=aire[:,None]+1e-12;A=np.zeros_like(p);vu=np.zeros(len(T),bool)
for t in range(len(T)):
    L=R.find_nearest_range(Vector(c[t]),.003) or [R.find_nearest(Vector(c[t]))];j=max(L,key=lambda z:n[t]@fn[z[2]]-z[3]*60)[2]
    vu[t]=vus[j]
    for s in range(3):
        y=p[t,s]*.97+c[t]*.03;h=[(z[3],z[2]) for z in R.find_nearest_range(Vector(y),.004)] or [(0,j)];i=min(h,key=lambda z:z[0]+.006*(1-fn[z[1]]@n[t]))[1];a=P[i];w=np.linalg.lstsq(np.c_[a[1]-a[0],a[2]-a[0]],y-a[0],rcond=None)[0].clip(0,1);z=N[i,0]*(1-w.sum())+N[i,1]*w[0]+N[i,2]*w[1];z/=np.linalg.norm(z)+1e-12;A[t,s]=z if z@n[t]>.2 else n[t]
pied=(abs(c[:,0])<.14)&(c[:,1]>-.92)&(c[:,1]<-.6)&(n[:,2]>.9)&~vu;print('pied antenne',pied.sum());vu|=pied  # trou de l'ancien vernis de toit
L={}
for t in range(len(T)):
    for s in range(3):
        for z in L.setdefault(int(T[t,s]),[]):
            if z[0]@A[t,s]>.94*np.linalg.norm(z[0]):z[0]=z[0]+A[t,s];z[1].append((t,s));break
        else:L[int(T[t,s])].append([A[t,s].copy(),[(t,s)]])
for l in L.values():
    for z,w in l:
        for t,s in w:A[t,s]=z/np.linalg.norm(z)
S=BVHTree.FromPolygons([tuple(z) for z in V],[tuple(map(int,z)) for z in T]);dv=np.array([S.find_nearest(Vector(z))[3] for z in np.r_[q[vus],P[vus].reshape(-1,3)]]);print('ecart forme faces vues mm : med %.2f p99 %.2f max %.2f'%(1000*np.median(dv),1000*np.percentile(dv,99),1000*dv.max()))
def pose(d,p,A,tag):
    _,i,rr=np.unique(np.round(np.c_[p.reshape(-1,3),A.reshape(-1,3)*.05],4),axis=0,return_index=True,return_inverse=True);k=len(d['pos'])
    for a,v in(('pos',p.reshape(-1,3)),('nrm',A.reshape(-1,3)),('uv',np.zeros((len(p)*3,2)))):d[a]=np.concatenate([d[a],v[i].astype('f4')])
    d['tag']=np.r_[d['tag'],np.full(len(i),tag,d['tag'].dtype)];d['idx']=np.concatenate([d['idx'],(rr.reshape(-1,3)+k).astype(d['idx'].dtype)])
av=(len(b['pos']),len(I));g0=(len(G['pos']),len(G['idx']));ks=b['tag']!=k;nu=np.cumsum(ks)-1;b['idx']=nu[I[b['tag'][I[:,0]]!=k]].astype(b['idx'].dtype)
for a in('pos','nrm','uv','tag'):b[a]=b[a][ks]
pose(b,p,A,k);pose(G,p[vu]+A[vu]*.0015,A[vu],G['tags'].tolist().index('glass@b.bodyshell'));print(g,'noir som/tri',av,'->',(len(b['pos']),len(b['idx'])),'| verre',g0,'->',(len(G['pos']),len(G['idx'])),'limite',(sm,tm))
if len(G['pos'])>sm or len(G['idx'])>tm:raise SystemExit('VERRE TROP GROS')
np.savez(W+'trim_b.npz',**b);np.savez(W+'glass.npz',**G);print('ECRIT')
