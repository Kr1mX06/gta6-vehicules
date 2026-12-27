"""vernis_toit.py <voiture> <groups|groups_mid> <tri max> <z mini> [ecrit] : couche de verre a +1,5 mm sur les grands panneaux noirs mats du haut (toit, capot moteur), panneaux lisses entiers seulement."""
import sys,glob,os,shutil,numpy as np
v,g,cap,z0=sys.argv[1:5];cap=int(cap);z0=float(z0);W=f'{v}/{g}/';D={};T=[];K=[];S=[];N=[]
if not os.path.exists(W+'glass_avant_toit.npz.pris'):shutil.copy2(W+'glass.npz',W+'glass_avant_toit.npz.pris')
for f in sorted(glob.glob(W+'*.npz')):
    d=dict(np.load(f if not f.endswith('glass.npz') else W+'glass_avant_toit.npz.pris'));n=os.path.basename(f)[:-4]
    if 'tags' not in d:continue
    I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));N.append(d['nrm'][I].astype(float));t=d['tags'].astype(str)[d['tag'][I[:,0]]];K+=[n+':'+x for x in t]
T=np.concatenate(T);N=np.concatenate(N);K=np.array(K);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-15;n*=np.sign((n*N.mean(1)).sum(1))[:,None]
rng=np.random.default_rng(0);m=np.ceil(A*6e4).astype(int).clip(4,900);t=np.repeat(np.arange(len(T)),m);p=np.einsum('ij,ijk->ik',rng.dirichlet((1,1,1),len(t)),T[t]);vu=np.zeros(len(T))
COTE=os.environ.get('COTE')   # COTE=1 : aussi pare-chocs, bas de caisse, diffuseur (faces de cote)
for X in((0,0,1),(0,-.8,.6),(.8,0,.6),(-.8,0,.6),(0,.8,.6))+(((0,1,.05),(0,-1,.05),(1,0,.05),(-1,0,.05),(.7,.7,.05),(-.7,.7,.05),(.7,-.7,.05),(-.7,-.7,.05)) if COTE else ()):
    X=np.array(X,float);x=np.cross(X,[0,1,0] if X[2]>.9 else [0,0,1]);x/=np.linalg.norm(x);y=np.cross(X,x);c=np.floor(np.c_[p@x,p@y]/.006).astype(int);c-=c.min(0);h=c[:,0]*(c[:,1].max()+1)+c[:,1];z=p@X;B=np.full(h.max()+1,-9.);np.maximum.at(B,h,z);vu=np.maximum(vu,np.bincount(t,z>B[h]-.005,len(T))/m)
noir=np.array([':black@' in k and not k.startswith('paint') and k.split('@')[1] in(('b.bodyshell','b.boot_mesh') if COTE else ('b.bodyshell',)) for k in K]);c_=T.mean(1);X_=[float(x) for x in os.environ.get('SANS','9,9,9,9').split(',')];noir&=~((c_[:,1]>X_[0])&(c_[:,1]<X_[1])&(c_[:,2]>X_[2])&(c_[:,2]<X_[3]))   # SANS=y0,y1,z0,z1 : zone laissee
s=np.flatnonzero(noir&(vu>.3)&(T[...,2].mean(1)>z0)&(n[:,2]>(-.3 if COTE else .15))&(A>1e-9))
_,k=np.unique(T[s].round(4).reshape(-1,3),axis=0,return_inverse=True);k=k.reshape(-1,3);E={}
for i,f in enumerate(k):
    for a,b in((0,1),(1,2),(2,0)):E.setdefault((min(f[a],f[b]),max(f[a],f[b])),[]).append(i)
r=list(range(len(s)))
def R(i):
    while r[i]!=i:r[i]=r[r[i]];i=r[i]
    return i
for l in E.values():
    for j in l[1:]:
        if n[s[l[0]]]@n[s[j]]>.82:r[R(l[0])]=R(j)
G=np.array([R(i) for i in range(len(s))]);P=sorted(((A[s[G==q]].sum(),(G==q).sum(),q) for q in np.unique(G)),reverse=True);G0=dict(np.load(W+'glass_avant_toit.npz.pris'));place=cap-len(G0['idx']);pris=[];print(v,g,'noir haut vu',len(s),'tri %.2f m2'%A[s].sum(),'place',place)
B_={q:T[s[G==q]].reshape(-1,3).mean(0) for _,_,q in P};NB={q:c for _,c,q in P};AI={q:a for a,_,q in P};vu_=set()
for a,c,q in P:
    if a<(.012 if COTE else .05):break
    if q in vu_:continue
    L=[q]
    if COTE and abs(B_[q][0])>.08:   # piece de cote : jumelle obligatoire, sinon voiture pas symetrique
        w=B_[q]*[-1,1,1];o=min((x for x in B_ if x!=q and x not in vu_),key=lambda x:np.linalg.norm(B_[x]-w),default=None)
        if o is None or np.linalg.norm(B_[o]-w)>.06 or abs(AI[o]-a)>.35*a:print('   seule %.3f m2'%a,B_[q].round(2));vu_.add(q);continue
        L.append(o)
    n_=sum(NB[x] for x in L);ok=n_<=place;vu_|=set(L);print('  ','PRIS' if ok else 'non ','%.3f m2 %d tri x%d'%(a,n_,len(L)),B_[q].round(2).tolist())
    if ok:place-=n_;pris+=L
f=s[np.isin(G,pris)];print('  laque',len(f),'tri %.2f m2'%A[f].sum())
if sys.argv[5:]==['ecrit'] and len(f):
    q,M=T[f].reshape(-1,3),N[f].reshape(-1,3);M=M/np.linalg.norm(M,axis=1)[:,None];_,i,j=np.unique(np.c_[q,M*.05].round(5),axis=0,return_index=True,return_inverse=True);e=len(G0['pos'])
    for a,w in(('pos',q+M*.0015),('nrm',M),('uv',np.zeros((len(q),2)))):G0[a]=np.concatenate([G0[a],w[i].astype(G0[a].dtype)])
    tag=G0['tags'].astype(str).tolist().index('glass@b.bodyshell');G0['tag']=np.r_[G0['tag'],np.full(len(i),tag,G0['tag'].dtype)];G0['idx']=np.concatenate([G0['idx'],(j.reshape(-1,3)+e).astype(G0['idx'].dtype)]);(np.savez(W+'glass.npz',**G0) if not COTE else (shutil.copy2(W+'glass_avant_toit.npz.pris',W+'glass.npz'),np.savez(W+'toit.npz',pos=G0['pos'][e:],nrm=G0['nrm'][e:],uv=G0['uv'][e:],idx=j.reshape(-1,3).astype('u4')),os.replace(W+'toit.npz',W+'toit.npz.pris')));print('  ECRIT verre som',len(G0['pos']),'tri',len(G0['idx']))
