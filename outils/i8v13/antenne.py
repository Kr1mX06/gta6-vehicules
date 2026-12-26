import sys,numpy as np;sys.path.insert(0,'game/custom/i8v13');import zones_ar as Z
T,N,K,ix=Z.tout('groups');q=T.mean(1);m=(abs(q[:,0])<.25)&(q[:,1]>-1.1)&(q[:,1]<-.4)&(q[:,2]>.85);T=T[m];ix=ix[m];K=[k for k,z in zip(K,m) if z]
I=Z.raster(T,np.ones(len(T),bool),(0,.75,-.65),400);v=np.load('game/custom/i8v13/verni_groups.npy');n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
for t,c in zip(*np.unique(I[I>=0],return_counts=True)):
    if K[t]==('trim_b','black') and c>60:
        g=[j for j in range(len(T)) if K[j][1]=='glass' and np.linalg.norm(T[j].mean(0)-T[t].mean(0))<.15];h=T[t].mean(0);D=[]
        for j in g:
            a,b,c_=T[j];M=np.c_[b[:2]-a[:2],c_[:2]-a[:2]]
            if abs(np.linalg.det(M))<1e-9:continue
            w=np.linalg.solve(M,h[:2]-a[:2])
            if min(*w,1-w.sum())>=0:D.append(round(1000*(a[2]+w[0]*(b-a)[2]+w[1]*(c_-a)[2]-h[2]),2))
        print(t,c,'px',T[t].round(3).tolist(),n[t].round(2).tolist(),'verre au-dessus mm',D)
