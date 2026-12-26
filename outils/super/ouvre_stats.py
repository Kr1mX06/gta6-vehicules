import sys,glob,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter
K=('bonnet','boot','door','window','steer','hatch','wing','spoiler')
def dump(tag,p):
    c=V.load(p);print('==',tag,[(b.index,b.name,c.bone_name(b.parent) if b.parent>=0 else '-') for b in c.bones if any(k in b.name for k in K)])
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4:continue
            J=g.joints();T=np.array(g.triangles).reshape(-1,3);w=Counter(m.bone_word for m in g.meshlets)
            n=lambda k:c.bone_name(f(int(k)))
            if J is None:o=None
            else:o={n(k):x for k,x in Counter(J[T[:,0],0].tolist()).most_common(14)}
            W=g.weights();sou=0 if W is None else int((W[:,0]<255).sum())
            bad=0
            if J is not None:
                for m in g.meshlets:
                    if m.bone_word not in(None,65535) and any(int(k)!=m.bone_word for k in J[m.vertices,0]):bad+=1
            print(f' {M.index}.{g.index} sh{g.shader_hash:08x} v{g.count} t{len(T)} melange-poids {sou} paquets {len(g.meshlets)} 0xffff {w[65535]} mot!=sommet {bad} mots',[(k if k in(None,65535) else c.bone_name(k),x) for k,x in w.most_common(6)],'os',o)
for v in sys.argv[1:]:
    if '/' in v:dump('DON',v)
    else:dump(v,f'game/custom/super/{v}/fen/hi')
