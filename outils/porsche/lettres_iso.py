# isole ilots (lettres) ; dessine source / final hi / final mid
import sys,numpy as np;sys.path.insert(0,'game/custom/porsche/outils')
from lettres_vue import SRC
from PIL import Image,ImageDraw
def ilots(P,T):
    _,w=np.unique(P.round(5),axis=0,return_inverse=True);w=w.ravel();f=np.arange(w.max()+1)
    def r(a):
        while f[a]!=a:f[a]=f[f[a]];a=f[a]
        return a
    for t in w[T]:
        a,b,c=map(r,t);f[b]=a;f[r(c)]=a
    return np.array([r(a) for a in w[T[:,0]]])
def dessine(L,cx,cz,sens,ech=2600,W=1500,H=330):
    im=Image.new('RGB',(W,H),(120,112,104));d=ImageDraw.Draw(im);F=[]
    for P,T in L:
        n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        for q,m in zip(P[T],n):F.append((q[:,1].mean(),q,m))
    for _,q,m in sorted(F,key=lambda f:-f[0]):
        s=[(W/2+sens*(a[0]-cx)*ech,H/2-(a[2]-cz)*ech) for a in q];v=int(25+200*abs(m[1])**3);d.polygon(s,fill=(v,v,v))
    return im
nm,mt,P,T=[s for s in SRC if s[0].startswith('parc_ar') and s[1]=='MI_Exhaust1'][0]
Q=np.c_[P[:,0],P[:,2],P[:,1]]      # x, y arriere negatif, z haut
R=ilots(P,T);LET=[]
if __name__=='__main__':
    for i in np.unique(R):
        t=T[R==i];q=Q[t].reshape(-1,3);lo,hi=q.min(0),q.max(0)
        if abs(lo[0])<.32 and abs(hi[0])<.32 and lo[1]<-1.9 and hi[2]-lo[2]<.08:print(i,len(t),lo.round(4),hi.round(4))
    for v in('groups','groups_mid'):
        d=np.load(f'game/custom/porsche/{v}/trim_b.npz',allow_pickle=True);p=d['pos'].astype(float);t=d['idx'].reshape(-1,3);r=ilots(p,t);print(v)
        for i in np.unique(r):
            q=p[t[r==i]].reshape(-1,3);lo,hi=q.min(0),q.max(0)
            if abs(lo[0])<.32 and abs(hi[0])<.32 and lo[1]<-1.9 and hi[2]-lo[2]<.08:print(' ',i,(r==i).sum(),lo.round(4),hi.round(4))
