import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O;from collections import Counter;from volant import H,cercle
for v in H:
    c=V.load(f'final/{v}/hi');T,b,s=O.tris(c,{});k=c.bone_by_name['steeringwheel'].index;W=O.mats(c)[k];L=(T-W[:3,3])@W[:3,:3];q=L.mean(1);r=np.linalg.norm(L[:,:,[0,2]],axis=2)
    ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
    m=(r>.13).all(1)&(r<.2).all(1)&(abs(q[:,1])<.05);n=Counter()
    for i in np.flatnonzero(m):n[(c.bone_name(int(b[i])),int(s[i]))]+=ar[i]*1e4
    print(v,'os volant',W[:3,3].round(3),'couronne cm2 :',[(x,round(y)) for x,y in n.most_common(6)])
    w=b==k
    if w.any():
        y=L[w].reshape(-1,3);R=np.linalg.norm(y[:,[0,2]],axis=1);z=y[(R>.16)&(R<.2)&(y[:,2]>-.05)];A=np.c_[z[:,[0,2]],np.ones(len(z))];p=np.linalg.lstsq(A,z[:,1],rcond=None)[0] if len(z)>10 else [0,0,0];print('    plan couronne penche %.1f degres, profondeur %.0f mm'%(np.degrees(np.arctan(np.hypot(p[0],p[1]))),p[2]*1000))
