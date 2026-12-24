# reproduit positions d'origine depuis zones (cellule + 3 voies) : grille Comet = grille Coquette ?
import sys;sys.path.insert(0,'tools/research')
import numpy as np,vehfmt as V
from collections import defaultdict,Counter
c=V.load(sys.argv[1]);P=defaultdict(list);W=defaultdict(list);B=defaultdict(Counter)
for m in c.models:
    if m.level:continue
    pm=c.palette_map(m)
    for g in m.geometries:
        if 33 not in g.channels or 20 not in g.channels:continue
        e=np.array(g.elements(33)).reshape(g.count,-1);p=g.positions();b=[c.bones[int(pm(int(x)&0xFFF))].name for x in g.joints(20)[:,0]]
        for i in range(g.count):P[int(e[i,0])].append(p[i]);W[int(e[i,0])].append(e[i,1:4]/255);B[int(e[i,0])][b[i]]+=1
def w8(p):
    u,v,w=p.T;return np.stack([(u if i&1 else 1-u)*(v if i&2 else 1-v)*(w if i&4 else 1-w) for i in range(8)],1)
for k in sorted(P):
    p=np.array(P[k]);a=w8(np.array(W[k]));q,_,r,_=np.linalg.lstsq(a,p,rcond=1e-3);err=np.linalg.norm(a@q-p,axis=1)
    print(k,len(p),'rang',r,'err',err.max().round(3),np.median(err).round(4),p.min(0).round(2),p.max(0).round(2),B[k].most_common(4))
