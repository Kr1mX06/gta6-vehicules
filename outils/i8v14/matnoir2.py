"""matnoir.py : numero matiere (+canaux constants) des noirs exterieurs, par voiture."""
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
from collections import Counter
H='game/custom/i8v13/relu/hash_'
for v,p,L in(('BMW',H+'62367f8c81abab61',((2,1),(1,1),(0,1))),('PORSCHE',H+'92058099bf07c8f0',((2,1),(1,1))),('thrax','game/custom/super/thrax/fen/hi',((1,1),)),('tempesta','game/custom/super/tempesta/fen/hi',((1,1),)),('zorrusso','game/custom/super/zorrusso/fen/hi',((1,1),)),('italirsx','game/custom/super/italirsx/fen/hi',((1,1),))):
    c=V.load(p)
    for m,g in L:
        g=[x for x in c.models if x.index==m and not x.level][0].geometries[g];o=[]
        for k,ch in sorted(g.channels.items()):
            if k in(0,4,9,20,16,33):continue
            a=g.elements(k)
            if a is None:o.append((k,ch.code,ch.size));continue
            a=np.asarray(a).reshape(g.count,-1);o.append((k,Counter(map(lambda r:bytes(r).hex(),a)).most_common(5)))
        print('==',v,m,hex(g.shader_hash),g.count);[print('  ',x) for x in o]
