import numpy as np,sys
for g in('groups','groups_mid'):
  for f in('trim_b_avant_coffre','trim_b'):
    b=np.load(f'game/custom/i8v11/{g}/{f}.npz');I=b['idx'].astype(int);k=b['tags'].tolist().index('black@b.bodyshell');P=b['pos'][I[b['tag'][I[:,0]]==k]].astype(float);q=P.mean(1);A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2e-4
    z=(q[:,1]<-1)&(q[:,1]>-1.95)&(q[:,2]>.5)&(A>8);Q=q[z];print(g,f,z.sum(),[(Q[i].round(3).tolist(),round(A[z][i],1)) for i in range(len(Q)) if ((Q-Q[i]*[-1,1,1])**2).sum(1).min()>.03**2][:12])
