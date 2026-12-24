import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
c=V.load(sys.argv[1]);T=[]
for m in c.models:
    if m.level:continue
    for g in m.geometries:
        if g.count<10:continue
        p=g.positions().astype(float);T.append(p[np.array(g.triangles).reshape(-1,3)])
A=np.concatenate(T);A=A[A[:,:,1].min(1)<-1.7];B=A[:,:,[0,2]]
for z in np.arange(.2,-.24,-.02):
    o=[]
    for x in(-.17,-.1,.003,.1,.17):
        q=np.array([x,z]);a,b,d=B[:,0],B[:,1],B[:,2];D=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(d[:,0]-a[:,0])*(b[:,1]-a[:,1]);D[abs(D)<1e-12]=1e-12
        w1=((q[0]-a[:,0])*(d[:,1]-a[:,1])-(d[:,0]-a[:,0])*(q[1]-a[:,1]))/D;w2=((b[:,0]-a[:,0])*(q[1]-a[:,1])-(q[0]-a[:,0])*(b[:,1]-a[:,1]))/D;s=(w1>=0)&(w2>=0)&(w1+w2<=1)
        o.append(round((A[s,0,1]*(1-w1[s]-w2[s])+A[s,1,1]*w1[s]+A[s,2,1]*w2[s]).min(),3) if s.any() else None)
    print(round(z,2),o)
