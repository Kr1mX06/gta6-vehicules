# allege.py : groupe badge BMW proche : grandes pieces avant (calandre, 40 cm) prises du modele lointain -> tient dans case d'index 1.3
import numpy as np
O='game/custom/i8v13/'
def mor(d):
    p,F=d['pos'],d['idx'].astype(int);_,k=np.unique(p.round(4),axis=0,return_inverse=True);k=k.ravel();lab=np.arange(k.max()+1)
    for _ in range(200):
        m=lab[k[F]].min(1);o=lab.copy();[np.minimum.at(lab,k[F[:,j]],m) for j in range(3)]
        if (o==lab).all():break
    return lab[k]
def grand(d):L=mor(d);g=np.zeros(len(L),bool);[g.__setitem__(L==l,True) for l in np.unique(L) if np.ptp(d['pos'][L==l][:,0])>.3];return g
h,m=(dict(np.load(O+f)) for f in('badge_groups.npz','badge_groups_mid.npz'));gh,gm=grand(h),grand(m);assert list(h['tags'])==list(m['tags'])
# ecart entre pieces proche et lointaine
q=h['pos'][gh];F=m['idx'].astype(int);T=m['pos'][F[gm[F[:,0]]]].astype(float);w=np.random.default_rng(0).dirichlet((1,1,1),300);S=np.einsum('kj,tjc->tkc',w,T).reshape(-1,3)
e=np.array([np.linalg.norm(S-x,axis=1).min() for x in q]);print('ecart sommets proche -> lointain mm : median %.1f, max %.1f'%(np.median(e)*1000,e.max()*1000))
out={};nh=np.cumsum(~gh)-1;nm=np.cumsum(gm)-1+(~gh).sum()
for k in('pos','nrm','uv','tag'):out[k]=np.concatenate([h[k][~gh],m[k][gm]])
a=h['idx'].astype(int);a=nh[a[~gh[a[:,0]]]];b=nm[F[gm[F[:,0]]]];I=np.concatenate([a,b]);I=I[np.argsort(out['tag'][I[:,0]],kind='stable')]
np.savez(O+'badge_allege.npz',**out,idx=I.astype(h['idx'].dtype),tags=h['tags']);print('sommets',len(out['pos']),'tri',len(I))
