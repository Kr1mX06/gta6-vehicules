import sys;sys.path.insert(0,'tools/research');sys.path.insert(0,'tools/import')
import numpy as np,vehfmt as V
from collections import Counter
D='game/donor/vehicles_cars_sport/raw_hash_'
for n,h in(('COQ hi','62367f8c81abab61'),('COMET a','cef88580b8f15c31'),('COMET b','92058099bf07c8f0'),('COMET c','f061c09618df81f2')):
    c=V.load(D+h);print('=====',n,h,'os',len(c.bones),'modeles',len(c.models))
    for m in c.models:
        for g in m.geometries:
            p=g.positions();w=Counter(c.bones[z.bone_word].name if z.bone_word<len(c.bones) else hex(z.bone_word) for z in g.meshlets if z.bone_word is not None).most_common(4)
            print(f'{m.index}.{g.index} L{m.level} sh {g.shader_hash:08X} v{g.count} t{len(g.triangles)} ch{sorted(g.channels)}',p.min(0).round(2),p.max(0).round(2),[(a,b) for a,b in w])
