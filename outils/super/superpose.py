"""superpose.py <dossier groupes> : surfaces de matieres differentes superposees (< 0,6 mm, meme sens), visibles du dehors = scintillement en jeu. Rend amas > 1,5 cm2."""
import sys,glob,os,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
for W in sys.argv[sys.argv.index('--')+1:]:
  exec(compile(open(__file__,encoding='utf8').read().split(chr(10)+'#COEUR')[1],'coeur','exec'))
raise SystemExit
#COEUR
import numpy as np
T=[];K=[];N=[]
for f in sorted(glob.glob(W+'/*.npz')):
    n=os.path.basename(f)[:-4]
    if 'avant' in n or n in('badge_v11',):continue
    d=dict(np.load(f))
    if 'tags' not in d:continue
    I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));N.append(d['nrm'][I].astype(float).mean(1));K+=[('peint2' if n.startswith('paint') and x.startswith('black') else 'peint' if x.startswith('paint') else x.split('@')[0])+('@porte' if 'door' in x else '') for x in d['tags'].astype(str)[d['tag'][I[:,0]]]]
T=np.concatenate(T);N=np.concatenate(N);K=np.array(K);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-15;n*=np.sign((n*N).sum(1))[:,None];o=(T.reshape(-1,3).min(0),T.reshape(-1,3).max(0))
rng=np.random.default_rng(0);e=5e4;m=np.floor(A*e+rng.random(len(A))).astype(int).clip(1,6000);j=np.repeat(np.arange(len(T)),m);p=np.einsum('ij,ijk->ik',rng.dirichlet((1,1,1),len(j)),T[j]);aire=(A/m)[j];vis=np.zeros(len(j),bool)
for D in((0,0,1),(0,-.8,.6),(.8,0,.6),(-.8,0,.6),(0,.8,.6),(1,0,.1),(-1,0,.1),(0,-1,.1),(0,1,.1),(.6,-.7,.3),(-.6,-.7,.3),(.6,.7,.3),(-.6,.7,.3)):
    D=np.array(D,float);D/=np.linalg.norm(D);x=np.cross(D,[0,1,0] if D[2]>.9 else [0,0,1]);x/=np.linalg.norm(x);y=np.cross(D,x);c=np.floor(np.c_[p@x,p@y]/.008).astype(int);c-=c.min(0);h=c[:,0]*(c[:,1].max()+1)+c[:,1];z=p@D;B=np.full(h.max()+1,-9.);np.maximum.at(B,h,z);vis|=(z>B[h]-.004)&(n[j]@D>.25)
s=np.flatnonzero(vis&(K[j]!='glass')&(K[j]!='lens'));P,F,Q=p[s],n[j[s]],K[j[s]];cl,q=np.unique(Q,return_inverse=True);R=np.zeros(len(s),bool);avec=np.full(len(s),-1)
cand=np.zeros(len(s),bool);sg=np.zeros(len(s))
for dec in(0,.5):
    c=np.floor(P/.004+dec).astype(np.int64);c-=c.min(0);h=(c[:,0]*(c[:,1].max()+1)+c[:,1])*(c[:,2].max()+1)+c[:,2];_,h=np.unique(h,return_inverse=True);mi=np.full(h.max()+1,999);ma=np.full(h.max()+1,-1);np.minimum.at(mi,h,q);np.maximum.at(ma,h,q);cand|=(mi<ma)[h]
t=BVHTree.FromPolygons([tuple(x) for x in T.reshape(-1,3)],[(3*x,3*x+1,3*x+2) for x in range(len(T))]);ci={x:i for i,x in enumerate(cl)};kn=np.array([ci.get(x,-1) for x in K])
for v in np.flatnonzero(cand):
    for h in t.find_nearest_range(Vector(P[v]),.002):
        if kn[h[2]]>=0 and kn[h[2]]!=q[v] and n[h[2]]@F[v]>.9:R[v]=True;avec[v]=kn[h[2]];g_=float((P[v]-np.array(h[0]))@F[v])*(1 if q[v]<kn[h[2]] else -1);sg[v]=0 if abs(g_)<1e-4 else np.sign(g_);break
r=np.flatnonzero(R);cle=lambda X,z:[tuple(x) for x in np.floor(X/z).astype(int).tolist()]
if len(r):
    H={};[H.__setitem__(x,H.get(x,0)+1) for x in cle(P[r],.012)];r=r[np.array([H[x]>=4 for x in cle(P[r],.012)])]   # surface pleine, pas simple bord commun
G=-np.ones(len(r),int);k=0;out=[]
if len(r):
    c3=cle(P[r],.03);S=set(c3);num={};k=0
    for x in S:
        if x in num:continue
        pile=[x];num[x]=k
        while pile:
            y=pile.pop()
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        z=(y[0]+dx,y[1]+dy,y[2]+dz)
                        if z in S and z not in num:num[z]=k;pile.append(z)
        k+=1
    lab=np.array([num[x] for x in c3])
    for l in np.unique(lab):
        x=r[lab==l];a=aire[s[x]].sum()/2*1e4
        w=sg[x];cr=min((w>=0).mean(),(w<=0).mean())
        if a>1.5 and cr>.15:out.append((a,'croise %.0f%%'%(100*cr),' + '.join(sorted(set(cl[q[x]])|set(cl[avec[x]]))),P[x].min(0).round(2).tolist(),P[x].max(0).round(2).tolist()))
out.sort(key=lambda x:-x[0]);print(W,'amas',len(out),'total %.0f cm2'%sum(x[0] for x in out))
for x in out[:9]:print('   %.0f cm2'%x[0],*x[1:])
