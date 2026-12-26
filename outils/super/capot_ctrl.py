"""capot_ctrl.py <voiture> [groups] : morceaux noirs colles aux capots (bonnet/boot) : taille, distance a la tole du capot, soudure avec la caisse (= coupe en plein milieu)."""
import sys,numpy as np
class cKDTree:   # plus proche voisin, numpy seul
    def __init__(s,p):s.p=p.astype('f4')
    def query(s,q):
        q=q.astype('f4');o=np.empty(len(q))
        for i in range(0,len(q),256):o[i:i+256]=np.sqrt(((q[i:i+256,None]-s.p[None])**2).sum(2).min(1))
        return (o,)
def charge(v,g):
    P=[];N=[];Q=[]
    for n in('paint','trim_a','trim_b','glass'):
        d=np.load(f'{v}/{g}/{n}.npz');T=np.array([str(t) for t in d['tags']]);I=d['idx'].astype(int);P.append(d['pos'][I].astype(float));N+=list(T[d['tag'][I[:,0]]]);Q+=[(n,i) for i in range(len(I))]
    return np.concatenate(P),np.array(N),Q
def iles(P):
    _,w=np.unique(P.reshape(-1,3).round(4),axis=0,return_inverse=True);w=w.reshape(-1,3);l=np.arange(w.max()+1)
    while 1:
        m=l[w].min(1);n=l.copy()
        for j in range(3):np.minimum.at(n,w[:,j],m)
        n=n[n]
        if (n==l).all():return l[w[:,0]],w
        l=n
def pts(P,k=12):
    r=np.random.default_rng(0);u=r.random((len(P),k,2));m=u.sum(2)>1;u[m]=1-u[m];return (P[:,None,0]+u[...,:1]*(P[:,None,1]-P[:,None,0])+u[...,1:]*(P[:,None,2]-P[:,None,0])).reshape(-1,3)
if __name__=='__main__':
    v=sys.argv[1];g=sys.argv[2] if len(sys.argv)>2 else 'groups';P,N,Q=charge(v,g)
    for os_ in('bonnet_mesh','boot_mesh'):
        c=np.array([x.endswith('@b.'+os_) for x in N]);noir=c&np.array([not x.startswith(('paint','glass')) for x in N])
        if not noir.any():continue
        t=cKDTree(pts(P[c&~noir],8));hors=np.array([x.endswith(('@b.bodyshell','@b.chassis')) and not x.startswith(('paint','glass')) for x in N]);ho=set(map(tuple,P[hors].reshape(-1,3).round(4)))
        L,_=iles(P[noir]);R=[]
        for k in np.unique(L):
            q=P[noir][L==k];d=t.query(pts(q,5))[0];s=np.array([tuple(x) in ho for x in q.reshape(-1,3).round(4)]);R.append((len(q),float(np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1).sum()/2),d.mean(),d.max(),int(s.sum()),q.min((0,1)).round(2).tolist(),q.max((0,1)).round(2).tolist()))
        R.sort(key=lambda r:-r[1]);print(v,g,os_,'noirs',int(noir.sum()),'morceaux',len(R),'dont soudes caisse',sum(r[4]>0 for r in R),'tri',sum(r[0] for r in R if r[4]>0),'loin >3cm',sum(r[0] for r in R if r[2]>.03))
        for r in R[:26 if len(sys.argv)>3 else 0]:print('   %4d tri %.3f m2 moy %.3f max %.3f soude %d'%r[:5],*r[5:])
