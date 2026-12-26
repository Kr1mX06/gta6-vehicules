"""id_origine.py : pour chaque matiere, sur toutes voitures d'origine : surface moyenne par zone (exterieur visible bas/haut, chassis) et os principaux"""
import sys,glob,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict,Counter
B=defaultdict(Counter);N=defaultdict(set)
F=['cc782a6096986729','0814dd16a74f787f','eb5015bffbc30a47','7164f988d9c2a34d','db9f66b029a10184','028aedf71471c6fd','58ab37f8234ffabd','62367f8c81abab61','92058099bf07c8f0']
for h in F:
    q=glob.glob('game/donor/*/raw_hash_'+h)
    if not q:print('manque',h);continue
    c=V.load(q[0])
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            J=g.joints()
            if J is None or 25 not in g.channels or g.count<4 or (g.shader_hash>>16)!=0x4aa3:continue
            m=g.elements(24)[:,3];b=J[:,0]&0xfff;T=np.array(g.triangles).reshape(-1,3);P=g.positions();a=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2
            for k in np.unique(m):
                s=m[T[:,0]]==k;N[int(k)].add(h[:4])
                for bb in np.unique(b[T[s,0]]):B[int(k)][c.bone_name(int(bb))]+=a[s&(b[T[:,0]]==bb)].sum()
for k in sorted(B):
    if k in(0,1,2,3,4,5,59,60,61,62) or k<40 or 64<k<160:print(k,len(N[k]),'voitures %.1f m2'%sum(B[k].values()),[(x,round(float(v),1)) for x,v in B[k].most_common(6)])
