# slots.py <archive> <frag...> : export brut + releve des emplacements
import sys;sys.path[:0]=['tools/research','tools/import']
import vehfmt as V,import_car as I
from collections import Counter
from pathlib import Path
A=I.ROOT/'game/donor'/sys.argv[1]/(sys.argv[1]+'.rpf')
for h in sys.argv[2:]:
    D=A.parent/('raw_hash_'+h)
    if not D.exists():I.raw_export(A,'hash_'+h,D)
    c=V.load(str(D));print('=====',h,'os',len(c.bones),'modeles',len(c.models))
    for b in c.bones:
        if any(k in b.name for k in('wheel','door_','bonnet','boot','steer','seat_dside_f','seat_pside_f','plate','mirror_','spoiler')):print('  os',b.index,b.name,[round(x,3) for x in b.translation])
    for m in c.models:
        for g in m.geometries:
            p=g.positions();w=Counter(c.bones[z.bone_word].name if z.bone_word<len(c.bones) else hex(z.bone_word) for z in g.meshlets if z.bone_word is not None).most_common(5)
            print(f'{m.index}.{g.index} L{m.level} sh {g.shader_hash:08X} v{g.count} t{len(g.triangles)}',p.min(0).round(2),p.max(0).round(2),w)
