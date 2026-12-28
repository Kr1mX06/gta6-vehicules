# noir lie au capot : epaisseur sous la tole peinte, iles
import sys,numpy as np,paq
class cKDTree:
    def __init__(s,A):s.A=A.astype(np.float32)
    def query(s,Q):return [np.concatenate([np.sqrt(((q[:,None]-s.A[None])**2).sum(2).min(1)) for q in np.array_split(Q.astype(np.float32),max(1,len(Q)//200))])]
def lid(v,q,noms):
    c=paq.charge(v,q)[0];B=c.bones;S={b.index for b in B if b.name in noms};O=[]
    for m in c.models:
        if m.level:continue
        pm=c.palette_map(m)
        for g in m.geometries:
            J=g.joints(20)
            if J is None or g.count<4:continue
            j=np.array([y if not isinstance(y:=pm(int(x)&0xFFF),tuple) else -1 for x in J[:,0]]);T=np.array(g.triangles).reshape(-1,3);s=np.isin(j,list(S));t=T[s[T].all(1)]
            if len(t):look=np.asarray(g.elements(24))[:,3];O.append((m.index,g.index,g,t,g.positions(),look))
    return c,O
def iles(P,t):
    k={};w=np.array([k.setdefault(tuple(np.rint(p*2e4).astype(int)),len(k)) for p in P]);par=list(range(len(k)))
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for a,b,d in w[t]:par[f(a)]=f(b);par[f(b)]=f(d)
    return np.array([f(x) for x in w[t[:,0]]])
if __name__=='__main__':
    v,q,*noms=sys.argv[1:];c,O=lid(v,q,noms);pt=[]
    for a,b,g,t,P,l in O:
        s=l[t[:,0]]==0
        if s.any():T=P[t[s]];pt+=[T.mean(1)]+[T[:,i]*.5+T[:,(i+1)%3]*.5 for i in range(3)]+[T[:,i] for i in range(3)]
    K=cKDTree(np.concatenate(pt))
    for a,b,g,t,P,l in O:
        r=iles(P,t);print(v,q,f'{a}.{b}','tri',len(t))
        for u in sorted(set(r),key=lambda u:-(r==u).sum())[:16]:
            x=t[r==u];T=P[x];d=K.query(T.mean(1))[0];A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;print('   tri',len(x),'aire %.4f'%A.sum(),'id',sorted(set(l[x[:,0]].tolist())),T.reshape(-1,3).min(0).round(2).tolist(),T.reshape(-1,3).max(0).round(2).tolist(),'ecart tole cm moyen %.1f max %.1f'%(d.mean()*100,d.max()*100))
