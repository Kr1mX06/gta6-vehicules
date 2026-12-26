"""matpan.py <raw>... : pour chaque (os, numero panneau 25.w != 63) : matieres 24.w, emplacements ; niveau 0"""
import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict,Counter
K=('bonnet','boot','door_','bodyshell','bumper','wing_','mirror_l')
for p in sys.argv[1:]:
    c=V.load(p);print('==',p[-45:]);D=defaultdict(Counter);B={}
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            J=g.joints()
            if J is None or 25 not in g.channels or g.count<4 or (g.shader_hash>>16)!=0x4aa3:continue
            b=J[:,0]&0xfff;w=g.elements(25)[:,3];m=g.elements(24)[:,3];P=g.positions()
            for k in np.unique(b):
                n=c.bone_name(int(k))
                if not n.startswith(K):continue
                for q in np.unique(w[b==k]):
                    s=(b==k)&(w==q);D[n,int(q)].update(m[s].tolist())
                    lo,hi=P[s].min(0),P[s].max(0);o=B.get((n,int(q)));B[n,int(q)]=(lo,hi) if o is None else (np.minimum(lo,o[0]),np.maximum(hi,o[1]))
    for k in sorted(D):print('  ',f'{k[0]:20}{k[1]:4}',dict(D[k].most_common(5)),'boite',B[k][0].round(2),B[k][1].round(2))
