import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict
K=('bonnet','boot','door','window','bodyshell','bumper','steer','wing','mirror_l','chassis','interior')
for p in sys.argv[1:]:
    c=V.load(p);print('==',p[-50:]);D=defaultdict(list)
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            J=g.joints()
            if J is None or 25 not in g.channels or g.count<4:continue
            e=np.c_[g.elements(24),g.elements(25)];b=J[:,0]&0xfff
            for k in np.unique(b):
                n=c.bone_name(int(k))
                if n.startswith(K):D[n,hex(g.shader_hash)[2:6]].append(e[b==k])
    for (n,s),L in sorted(D.items()):
        e=np.concatenate(L).astype(int)
        if len(e)<60:continue
        print(f'  {n:22}{s} {len(e):6} ch24',[f'{a}-{b}-{h}' for a,b,h in zip(e.min(0)[:4],np.median(e,0)[:4].astype(int),e.max(0)[:4])],'ch25',[f'{a}-{b}-{h}' for a,b,h in zip(e.min(0)[4:],np.median(e,0)[4:].astype(int),e.max(0)[4:])],'y!=128: %.2f%%'%(100*(e[:,5]!=128).mean()))
