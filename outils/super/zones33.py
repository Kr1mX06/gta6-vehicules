import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter
for p in sys.argv[1:]:
    c=V.load(p);print('==',p[-40:])
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            J=g.joints()
            if g.count<4:continue
            h=g.ch33();ch={k:(hex(x.code),x.size) for k,x in g.channels.items() if k in(16,20,33)}
            print(f' {M.index}.{g.index} v{g.count} bone_words{int(g.has_bone_words)} rec {g.record.hex()} {ch}')
            if h is None or J is None:continue
            b=np.array([c.bone_name(f(int(k))) for k in J[:,0]])
            for n in('bonnet_mesh','boot_mesh','door_dside_f','bodyshell','steeringwheel'):
                q=h[b==n]
                if len(q):print('     ',n,len(q),'form',h.shape,h.dtype,[(tuple(map(int,k)),x) for k,x in Counter(map(tuple,q.tolist())).most_common(5)],'drapeau 0x8000:',int((q[:,0]&0x8000>0).sum()))
