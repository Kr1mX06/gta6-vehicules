"""mesure : pour vitres feux arriere BMW, hauteur (mm, le long normale vitre) des pieces opaques au-dessus/dessous"""
import sys,numpy as np
G='../i8v11/groups/';d=np.load(G+'lens_r.npz');P=d['pos'].astype(float);T=d['idx'].astype(int);tn=[str(x) for x in d['tags']]
w=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();r=np.arange(w.max()+1);e=w[T]
while 1:
    m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,j],m) for j in range(3)];n=n[n]
    if (n==r).all():break
    r=n
L=r[w]
O=[];K=[]
for f in('housing','lamps','trim_a','trim_b','paint','glass'):
    x=np.load(G+f+'.npz');p=x['pos'].astype(float)[x['idx'].astype(int).reshape(-1,3)];c=p.mean(1);k=(c[:,1]<-1.6)&(c[:,2]>.2)&(c[:,2]<.75);O.append(p[k]);K+=[f]*k.sum()
O=np.concatenate(O);K=np.array(K);A=O[:,0];E1=O[:,1]-A;E2=O[:,2]-A
rng=np.random.default_rng(0)
for i in np.unique(L):
    t=T[L[T[:,0]]==i];v=P[np.unique(t)]
    if v[:,1].mean()>-1:continue
    q=P[t];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(n,axis=1);n/=a[:,None]+1e-15
    j=rng.choice(len(t),min(80,len(t)*20),p=a/a.sum());b=rng.dirichlet((1,1,1),len(j));p=np.einsum('kj,kjc->kc',b,q[j]);D=n[j];H=np.full(len(j),np.nan);N=[]
    for s in range(len(j)):
        pv=np.cross(D[s],E2);dt=(E1*pv).sum(1);dt[abs(dt)<1e-14]=1e-14;tv=p[s]-A;u=(tv*pv).sum(1)/dt;qv=np.cross(tv,E1);vv=(qv@D[s])/dt;h=(E2*qv).sum(1)/dt;z=(u>=0)&(vv>=0)&(u+vv<=1)&(abs(h)<.03)
        if z.any():k=np.flatnonzero(z)[h[z].argmax()];H[s]=h[k]*1000;N.append(K[k])
    print(tn[d['tag'][t[0,0]]][5:],'tri',len(t),'aire cm2 %.0f'%(a.sum()*5000),v.min(0).round(3),v.max(0).round(3),'n',np.average(n,axis=0,weights=a).round(2),'dessus mm',np.nanpercentile(H,[5,25,50,75,95]).round(1) if N else None,'vide %.2f'%np.isnan(H).mean(),dict(zip(*np.unique(N,return_counts=True))) if N else '')
