import sys,paq,autres_capots
from ordre import saut
for v in sys.argv[1:]:
    for q in('hi','mid'):
        c,_,_=paq.charge(v,q);print(v,q,[(m.level,m.index,g.index,saut(g)) for m in c.models for g in m.geometries if saut(g)],flush=True)
