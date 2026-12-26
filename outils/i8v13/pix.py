import sys,numpy as np;sys.path.insert(0,'game/custom/i8v13');import zones_ar as Z
T,N,K,_=Z.tout('groups');kk=np.array([a+':'+b for a,b in K]);q=T.mean(1);z=(q[:,0]>.15)&(q[:,0]<.55)&(q[:,1]<-1.2)&(q[:,1]>-2)&(q[:,2]>.5);T,kk=T[z],kk[z];I=Z.raster(T,np.ones(len(T),bool),(0,.75,-.65),W=400)
ids,n=np.unique(I[I>=0],return_counts=True)
for i in np.argsort(-n):
    if kk[ids[i]]!='glass:glass' and n[i]>60:print(kk[ids[i]],n[i],T[ids[i]].round(3).tolist())
