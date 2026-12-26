import numpy as np,sys
for g in('groups','groups_mid'):
    W=f'game/custom/i8v11/{g}/';d=np.load(W+'trim_b.npz');I=d['idx'].astype(int);P=d['pos'][I].astype(float);N=d['nrm'][I].mean(1);T=np.array([str(x) for x in d['tags']])[d['tag'][I[:,0]]]
    G=np.load(W+'glass.npz');J=G['idx'].astype(int);Q=G['pos'][J].astype(float).mean(1);print(g,'verre tri',len(J))
    _,k=np.unique(P.reshape(-1,3).round(4),axis=0,return_inverse=True);k=k.reshape(-1,3);l=np.arange(k.max()+1)
    while 1:
        o=l.copy();q=l[k].min(1);[np.minimum.at(l,k[:,j],q) for j in range(3)]
        if (o==l).all():break
    L=l[k[:,0]];c=P.mean(1);A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for x in np.unique(L):
        s=L==x;b=P[s].reshape(-1,3)
        if b[:,2].max()<.72 or A[s].sum()<.01 :continue
        up=s&(N[:,2]>.3);cov=np.array([((Q-z)**2).sum(1).min()<.003**2 for z in c[s]]);print('  ile',int(s.sum()),'haut',int(up.sum()),'m2 %.2f'%A[s].sum(),b.min(0).round(2),b.max(0).round(2),'vernis',int(cov.sum()),'dont haut sans vernis',int((up[s]&~cov).sum()),set(T[s]))
