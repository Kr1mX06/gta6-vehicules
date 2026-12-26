"""bouche.py <dossier pres> <dossier loin> [ecrit] : trous de carrosserie en version moyenne distance (cotes, dessus, avant, arriere) rebouches avec les triangles de la version proche.
Part de <loin>/avant_bouche. Aucun trou = rien ecrit."""
import sys,glob,os,shutil,numpy as np
A,B=sys.argv[1:3];ec='ecrit' in sys.argv;g=.008;SAUF=('avant','badge_v11','lens','lamps','ecu')
INT=('garniture','planche','siege','sol','plafond','ecran','metal','cuir','coussin','volant','retro','carbone','ceinture','miroir')
def lit(W):
    r={}
    for f in sorted(glob.glob(W+'/*.npz')):
        n=os.path.basename(f)[:-4];d=dict(np.load(f))
        if 'tags' in d and not any(x in n for x in('avant','badge_v11')):r[n]=d
    return r
def plat(r):
    T=[];K=[];S=[]
    for n,d in r.items():I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));K+=[n+' '+x for x in d['tags'].astype(str)[d['tag'][I[:,0]]]];S+=[(n,i) for i in range(len(I))]
    return np.concatenate(T),np.array(K),S
O=np.array([-1.3,-2.8,-.6]);N_=np.ceil(np.array([2.6,5.6,2.])/g).astype(int)
def ras(T,ax,sg,ids):
    """couche la plus dehors : profondeur + triangle"""
    u,w=[a for a in(0,1,2) if a!=ax];Z=np.full((N_[u],N_[w]),-99.);Q=np.full(Z.shape,-1)
    for i in ids:
        t=T[i];p=(t[:,[u,w]]-O[[u,w]])/g;D=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(D)<1e-6:continue
        lo=np.ceil(p.min(0)).astype(int);hi=np.floor(p.max(0)).astype(int)
        if (hi<lo).any():continue
        X=np.arange(lo[0],hi[0]+1)[:,None];Y=np.arange(lo[1],hi[1]+1)[None];a=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/D;b=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/D
        z=(t[0,ax]*(1-a-b)+t[1,ax]*a+t[2,ax]*b)*sg;s=(slice(lo[0],hi[0]+1),slice(lo[1],hi[1]+1));k=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1+1e-6)&(z>Z[s]);Z[s]=np.where(k,z,Z[s]);Q[s]=np.where(k,i,Q[s])
    return Z,Q
if ec and not os.path.isdir(B+'/avant_bouche'):
    os.makedirs(B+'/avant_bouche');[shutil.copy2(f'{B}/{n}.npz',B+'/avant_bouche/') for n in lit(B)]
H=lit(A);M=lit(B+'/avant_bouche' if os.path.isdir(B+'/avant_bouche') else B);T,K,S=plat(H);t,k,s=plat(M);bon=np.array([not any(' '+z in x for z in INT) and not any(z in x.split()[0] for z in SAUF) and 'glass@' not in x for x in K]);dehors=np.array([not any(' '+z in x for z in INT) for x in k]);pris={}
def erode(m):
    r=m.copy();r[1:]&=m[:-1];r[:-1]&=m[1:];r[:,1:]&=m[:,:-1];r[:,:-1]&=m[:,1:];return r
for nom,ax,sg in(('droite',0,1),('gauche',0,-1),('dessus',2,1),('avant',1,1),('arriere',1,-1)):
    Z,Q=ras(T,ax,sg,range(len(T)));z,q=ras(t,ax,sg,range(len(t)));v=(Q>=0);v[v]=bon[Q[v]];trou=v&(z<Z-.015);vu=trou.copy();x=q>=0;moche=x.copy();moche[x]=~dehors[q[x]];net=erode(trou)
    ids,c=np.unique(Q[net],return_counts=True);[pris.__setitem__(i,max(pris.get(i,0),n)) for i,n in zip(ids,c)]
    print(f'  {nom:8} trous {net.sum()*g*g*1e4:5.0f} cm2, interieur visible dedans {(net&moche).sum()*g*g*1e4:5.0f}')
ids=np.array([i for i in pris if pris[i]>=2],int);G={}
for i in ids:G.setdefault(S[i][0],[]).append(i)
for n,l in G.items():
    d=H[n];m=M.get(n)
    if m is None:print('  pas de',n,'loin');continue
    I=d['idx'][[S[i][1] for i in l]].astype(int);u,j=np.unique(I,return_inverse=True);tg=d['tags'].astype(str)[d['tag'][u]];al=list(m['tags'].astype(str));al+=[x for x in np.unique(tg) if x not in al]
    e=dict(m);e['idx']=np.concatenate([m['idx'],(j.reshape(-1,3)+len(m['pos'])).astype(m['idx'].dtype)]);e['tag']=np.concatenate([m['tag'],np.array([al.index(x) for x in tg]).astype(m['tag'].dtype)]);e['tags']=np.array(al)
    for x in('pos','nrm','uv')+tuple(x for x in('uv1','tan') if x in m):e[x]=np.concatenate([m[x],d[x][u].astype(m[x].dtype)])
    print(f'  + {n:10} {len(l)} tri {len(u)} sommets -> {len(e["pos"])}/{len(e["idx"])}')
    if ec:np.savez(f'{B}/{n}.npz',**e)
