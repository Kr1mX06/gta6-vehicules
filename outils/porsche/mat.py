import sys;sys.path.insert(0,'tools/research');sys.path.insert(0,'tools/import')
import numpy as np,vehfmt as V
from collections import Counter
c=V.load('game/donor/vehicles_cars_sport/raw_hash_92058099bf07c8f0')
print('os feux/capote',[b.name for b in c.bones if any(k in b.name for k in('light','softtop','top_','roof','glass','interior','Interior'))])
for m in c.models:
    pm=c.palette_map(m)
    for g in m.geometries:
        if (m.index,g.index) not in((1,0),(1,1),(1,6),(0,2),(0,11),(0,12),(0,13),(0,14),(2,1),(1,5),(1,4)):continue
        p=g.positions();b=np.array([pm(int(x)&0xFFF) for x in g.joints(20)[:,0]]) if 20 in g.channels else None
        l=np.array(g.elements(24)).reshape(g.count,-1);u=np.array(g.elements(28)).reshape(g.count,-1)
        print('==',m.index,g.index,'col24.3',Counter(l[:,3].tolist()).most_common(8),'col25.0',Counter(np.array(g.elements(25)).reshape(g.count,-1)[:,0].tolist()).most_common(6))
        if b is not None:
            for k,n in Counter(b.tolist()).most_common(30):
                nm=c.bones[int(k)].name;s=b==k
                if m.index==1 and g.index in(0,1) and not any(q in nm for q in('top','roof','spoiler','wing','bodyshell','windscreen')) and n<800:continue
                print('   ',nm,n,p[s].min(0).round(2),p[s].max(0).round(2),Counter(l[s,3].tolist()).most_common(3))
