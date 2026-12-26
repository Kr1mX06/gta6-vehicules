import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
c=V.load('game/custom/i8v13/relu/hash_92058099bf07c8f0');g=c.models[1].geometries[4];P=g.positions()*1000;T=np.array(g.triangles).reshape(-1,3)
A=[];K=[]
for M in c.models:
    if M.level:continue
    for x in M.geometries:
        if x.count<5 or (M.index,x.index)==(1,4):continue
        q=x.positions()*1000;t=np.array(x.triangles).reshape(-1,3);b=q[t];s=(b[...,0].min(1)<45)&(b[...,0].max(1)>-45)&(b[...,1].max(1)>1955)&(b[...,1].min(1)<2065)&(b[...,2].max(1)>150);A.append(b[s]);K+=[(f'{M.index}.{x.index}',int(np.asarray(x.elements(24))[t[i,0],3])) for i in np.flatnonzero(s)]
A=np.concatenate(A);f=P[T].mean(0)
n=np.array([0,.9,2.]);n=np.linalg.svd(P-P.mean(0))[2][2];n*=np.sign(n[2]);print('normale blason',n.round(3),'pieces proches',{k:K.count(k) for k in set(K)})
def haut(p,quoi=None):
    e1,e2=A[:,1]-A[:,0],A[:,2]-A[:,0];h=np.cross(n,e2);a=(e1*h).sum(1);a[abs(a)<1e-9]=1e-9;s=p+n*30-A[:,0];u=(s*h).sum(1)/a;q=np.cross(s,e1);w=(q@n)/a;r=(e2*q).sum(1)/a;ok=(u>=0)&(w>=0)&(u+w<=1);return sorted([(round(-(30+r[i]) if 0 else float(-r[i]*-1-(-0)) ,1),K[i]) for i in np.flatnonzero(ok)],key=lambda z:-z[0])[-0:]
for i in(0,4,3,5,24,25,26,27,28,30,32,38,42,48,58,59,2,70,96,92,89,86,83,75,63,64):
    e=haut(P[i]);print(i,P[i].round(1),[(round(30+z,1),k) for z,k in e][:3])
