import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter
for p in sys.argv[1:]:
    c=V.load(p);print('==',p[-40:])
    for M in c.models:
        if M.level:continue
        print(' modele',M.index,'raw',M.raw.hex(),'mask',[hex(w) for w in M.palette_words])
        for g in M.geometries:
            J=g.joints()
            if J is None or g.count<4 or g.shader_hash!=0x4aa38282:continue
            for n in('bonnet_mesh','door_dside_f','steeringwheel'):
                k=c.bone_by_name[n].index;s=(J[:,0]&0xfff)==k
                if not s.any():continue
                r={ch:Counter(map(bytes.hex,map(bytes,g.elements(ch)[s]))).most_common(2) for ch in g.channels if ch in(16,20,24,25,26,27,28)}
                print('  ',f'{M.index}.{g.index}',n,int(s.sum()),'canaux',{q:(hex(x.code),x.size) for q,x in g.channels.items()},r)
                w=[m for m in g.meshlets if (J[m.vertices,0]&0xfff==k).all()];print('      paquets',[(hex(m.words[0]),hex(m.words[2]),hex(m.words[3]),m.bone_word) for m in w[:3]])
