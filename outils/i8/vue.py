# depuis l'oeil du conducteur : qui cache les cadrans ?  vue.py <raw> 
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
c=V.load(sys.argv[1]);eye=np.array([float(x) for x in sys.argv[2].split(',')]);T=[];D=[]
for m in c.models:
    if m.level:continue
    for g in m.geometries:
        p=g.positions();t=np.array(g.triangles).reshape(-1,3)
        if g.count<4:continue
        if g.shader_hash in(0xf119f925,0x5a693bbe):D.append((f'{m.index}.{g.index}',p[t]));continue
        T.append((f'{m.index}.{g.index}',p[t]))
A=np.concatenate([x for _,x in T]).astype(float);N=np.concatenate([[n]*len(x) for n,x in T])
for n,d in D:
    r={};ctr=d.mean(1)
    for q in ctr:
        v=q-eye;e1,e2=A[:,1]-A[:,0],A[:,2]-A[:,0];h=np.cross(v,e2);a=(e1*h).sum(1);a[abs(a)<1e-12]=1e-12;s=eye-A[:,0];u=(s*h).sum(1)/a;k=np.cross(s,e1);w=(v*k).sum(1)/a;t=(e2*k).sum(1)/a
        ok=(u>=0)&(w>=0)&(u+w<=1)&(t>.02)&(t<.9995);key=('centre' if q[0]>-.2 else 'compteurs',tuple(sorted(set(N[ok]))));r[key]=r.get(key,0)+1
    print(n,r)
