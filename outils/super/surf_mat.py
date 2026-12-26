"""surf_mat.py <raw>... : surface exterieure par matiere (24.w) avec octets 24/25 dominants, slots trim, niveau 0"""
import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict,Counter
for p in sys.argv[1:]:
    c=V.load(p);S=defaultdict(float);E=defaultdict(Counter);B={}
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            J=g.joints()
            if J is None or 25 not in g.channels or g.count<4 or (g.shader_hash>>16) not in(0x4aa3,0x4d2b):continue
            f=c.palette_map(M);T=np.array(g.triangles).reshape(-1,3);P=g.positions();a=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2
            m=g.elements(24)[T[:,0],3];e=np.c_[g.elements(24),g.elements(25)][T[:,0]];Q=P[T].mean(1)
            for k in np.unique(m):
                s=m==k;q=(int(k),f'{g.shader_hash>>16:x}',f'{M.index}.{g.index}');S[q]+=a[s].sum()
                for r,w in zip(map(bytes,e[s]),a[s]):E[q][r.hex()]+=w
                B[q]=(Q[s].min(0).round(1).tolist(),Q[s].max(0).round(1).tolist())
    print('==',p[-45:])
    for q,s in sorted(S.items(),key=lambda x:-x[1])[:26]:print('  mat %3d %s %5s %6.2f m2'%(*q,s),[(x[:8]+' '+x[8:],round(float(w/s),2)) for x,w in E[q].most_common(2)],B[q])
