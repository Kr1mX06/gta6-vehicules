"""panneau.py <dossier raw>... : canal 25.w (numero de panneau) et canal 24.x (numero de vitre) par os"""
import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict,Counter
R=defaultdict(Counter);G=defaultdict(Counter)
par='-v' in sys.argv
def dump(t):
    print('--',t)
    for n in sorted(R):print('  P',f'{n:24}',dict(sorted(R[n].items(),key=lambda x:-x[1])[:14]))
    for n in sorted(G):print('  V',f'{n:24}',dict(G[n].most_common(6)))
K=('bonnet','boot','door_','bodyshell','bumper','wing','mirror','roof','window','windscreen','spoiler','doorcard')
for p in [a for a in sys.argv[1:] if a!='-v']:
    try:c=V.load(p)
    except Exception as e:print(p,e);continue
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            J=g.joints()
            if J is None or 25 not in g.channels or g.count<4:continue
            b=J[:,0]&0xfff;gl=(g.shader_hash>>16)==0xfa9c
            if not gl and (g.shader_hash>>16)!=0x4aa3:continue
            v=g.elements(24)[:,0] if gl else g.elements(25)[:,3]
            for k in np.unique(b):
                n=c.bone_name(int(k))
                if n.startswith(K):(G if gl else R)[n].update(v[b==k].tolist())
    if par:dump(p[-50:]);R.clear();G.clear()
if not par:dump('total')
