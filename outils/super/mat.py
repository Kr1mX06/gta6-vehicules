# mat.py <raw> : par emplacement, identifiant matiere (couleur.w) -> nombre, boite, os principaux
import sys;sys.path[:0]=['tools/research','tools/import']
import vehfmt as V,numpy as np
from collections import Counter
c=V.load(sys.argv[1])
for m in c.models:
    if m.level:continue
    pm=c.palette_map(m)
    for g in m.geometries:
        if 24 not in g.channels:continue
        p=g.positions();l=np.array(g.elements(24)).reshape(g.count,-1)[:,3];b=np.array([pm(int(x)&0xFFF) for x in g.joints(20)[:,0]]) if 20 in g.channels else np.zeros(g.count,int)
        print('==',f'{m.index}.{g.index}',g.count)
        for k,n in Counter(l.tolist()).most_common(40):
            s=l==k;print('  id',k,n,p[s].min(0).round(2),p[s].max(0).round(2),[(c.bones[i].name,q) for i,q in Counter(b[s].tolist()).most_common(3)])
