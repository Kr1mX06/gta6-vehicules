import sys,numpy as np;sys.argv=['x','x','0','thrax/fen/hi','1.3','x']
exec(open('matiere_ecu.py',encoding='utf8').read().split("if __name__")[0])
c=V.load('emerus/fen/hi');v=c.v;g=[m for m in c.models if (m.level,m.index)==(0,1)][0].geometries[3];k=cles(g.shader)
for n in k:print(n,k[n])
print({q:(hex(x.code),x.size) for q,x in g.channels.items()})
