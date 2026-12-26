"""matnoir.py : numero matiere (+canaux constants) des noirs exterieurs, par voiture."""
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
from collections import Counter
for v,p,L in(('vitello','game/custom/super/vitello/fen/hi',((2,1),(1,1),(0,1))),('furia','game/custom/super/furia/fen/hi',((2,1),(1,1))),('emerus','game/custom/super/emerus/fen/hi',((2,1),(1,1))),('orig vitello','game/donor/vehicles_cars_super/raw_hash_cc782a6096986729',((2,1),(1,1)))):
    c=V.load(p)
    for m,g in L:
        g=[x for x in c.models if x.index==m and not x.level][0].geometries[g];o=[]
        for k,ch in sorted(g.channels.items()):
            if k in(0,4,9,20,16,33):continue
            a=g.elements(k)
            if a is None:o.append((k,ch.code,ch.size));continue
            a=np.asarray(a).reshape(g.count,-1);o.append((k,Counter(map(lambda r:bytes(r).hex(),a)).most_common(5)))
        print('==',v,m,hex(g.shader_hash),g.count);[print('  ',x) for x in o]
