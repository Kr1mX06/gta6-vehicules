"""mats.py <voiture> [groups] : panneaux noirs mats (hors case peinture) vus du dessus/arriere/cotes : aire vue, triangles, boite."""
import sys,glob,os,numpy as np
v=sys.argv[1];g=sys.argv[2] if len(sys.argv)>2 else 'groups';T=[];K=[];F=[]
for f in sorted(glob.glob(f'{v}/{g}/*.npz')):
    d=dict(np.load(f));n=os.path.basename(f)[:-4]
    if 'tags' not in d:continue
    I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));K+=[n+':'+str(d['tags'][x]).split('@')[0] for x in d['tag'][I[:,0]]]
T=np.concatenate(T);K=np.array(K);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;rng=np.random.default_rng(0);m=np.ceil(A*4e4).astype(int).clip(3,400);t=np.repeat(np.arange(len(T)),m);w=rng.dirichlet((1,1,1),len(t));p=np.einsum('ij,ijk->ik',w,T[t]);vu=np.zeros(len(T))
for D in((0,0,1),(0,-.8,.6),(.8,0,.6),(-.8,0,.6),(0,.8,.6),(.9,-.3,.2),(-.9,-.3,.2),(0,-1,.05)):
    D=np.array(D,float);D/=np.linalg.norm(D);x=np.cross(D,[0,1,0] if abs(D[2])>.9 else [0,0,1]);x/=np.linalg.norm(x);y=np.cross(D,x);c=np.floor(np.c_[p@x,p@y]/.008).astype(int);c-=c.min(0);h=c[:,0]*(c[:,1].max()+1)+c[:,1];z=p@D;B=np.full(h.max()+1,-9.);np.maximum.at(B,h,z);s=z>B[h]-.006;vu=np.maximum(vu,np.bincount(t,s,len(T))/m)
ext=vu>.25;noir=np.char.endswith(K,':black')&~np.char.startswith(K,'paint')&ext
_,k=np.unique(T.round(3).reshape(-1,3),axis=0,return_inverse=True);k=k.reshape(-1,3);lab=np.arange(k.max()+1)
while 1:
    q=lab[k[noir]].min(1);o=lab.copy();[np.minimum.at(lab,k[noir][:,j],q) for j in range(3)]
    if (o==lab).all():break
G=np.where(noir,lab[k[:,0]],-1);R=[]
for l in np.unique(G[G>=0]):
    s=G==l;a=(A*vu)[s].sum()
    if a>.02:b=T[s].reshape(-1,3);R.append((a,s.sum(),b.min(0).round(2).tolist(),b.max(0).round(2).tolist(),sorted(set(K[s]))))
R.sort(key=lambda r:-r[0]);print(v,'noir mat vu %.2f m2'%(A*vu)[noir].sum(),'tri',noir.sum(),'| haut (z>.75, vers le ciel) %.2f m2'%(A*vu)[noir&(T[...,2].mean(1)>.75)&(n[:,2]/A/2>.5)].sum())
for r in R[:9]:print('   %.3f m2 %d tri'%r[:2],*r[2:])
