import numpy as np,glob,os
for g in('groups','groups_mid'):
    for f in('glass_avant_coffre','glass'):
        b=np.load(f'game/custom/i8v11/{g}/{f}.npz');P=b['pos'][b['idx'].astype(int)].astype(float);q=P.mean(1);A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2e-4
        z=(q[:,1]<-1.0)&(q[:,1]>-1.95)&(A>8);Q=q[z];print(g,f,z.sum(),'aire x<0 %.0f x>0 %.0f'%(A[z][Q[:,0]<0].sum(),A[z][Q[:,0]>0].sum()),[(Q[i].round(3).tolist(),round(A[z][i],1)) for i in range(len(Q)) if ((Q-Q[i]*[-1,1,1])**2).sum(1).min()>.03**2][:8])
    o=np.array([.352,-1.6,3.]);
    for f in sorted(glob.glob(f'game/custom/i8v11/{g}/*.npz')):     # rayon de vue par le pixel suspect
        n=os.path.basename(f)
        if 'avant' in n or 'v11' in n:continue
        b=np.load(f);
        if 'tags' not in b:continue
        I=b['idx'].astype(int);P=b['pos'][I].astype(float);d=np.array([0,.75,-.65]);d/=np.linalg.norm(d)
        for zz in(.70,.66):
            o=np.array([.352,-1.65,zz])-d*2;e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0];h=np.cross(d,e2);a=(e1*h).sum(1);a[abs(a)<1e-12]=1e-12;s=o-P[:,0];u=(s*h).sum(1)/a;qq=np.cross(s,e1);v=(qq@d)/a;t=(e2*qq).sum(1)/a;w=(u>=0)&(v>=0)&(u+v<=1)&(t>0)
            for i in np.flatnonzero(w):print('  ',g,zz,n,str(b['tags'][b['tag'][I[i,0]]]),'t %.3f'%t[i],P[i].round(3).tolist())
