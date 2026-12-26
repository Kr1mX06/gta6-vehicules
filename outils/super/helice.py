"""helice.py <voitures> : tout sommet lie (meme faiblement) a un os autre que ceux attendus, et mots d'os par paquet, y compris roues/moyeux/ventilateurs."""
import sys,numpy as np;sys.path.insert(0,'../../../tools/research');import vehfmt as V
from collections import defaultdict
OK=('bodyshell','chassis','interior','steeringwheel')
for v in sys.argv[1:]:
  for q in('hi','mid'):
    c=V.load(f'{v}/fen/{q}');print('==',v,q,'os roue/tournants:',[b.name for b in c.bones if any(k in b.name for k in('wheel','hub','fan','prop','spin','rotor','susp','brake'))])
    A=defaultdict(list);X=defaultdict(int)
    for M in c.models:
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<10:continue
            P=g.positions()
            for m in g.meshlets:
                w=getattr(m,'bone_word',None)
                if w is not None:X[(M.level,M.index,g.index,c.bone_name(f(w)) if w<4096 else w)]+=1
            try:B=g.bones_of_vertex(f)
            except Exception as e:print('  sans poids',M.level,M.index,g.index,g.count,str(e)[:60]);continue
            if B is None:print("  sans poids",M.level,M.index,g.index,g.count,P.min(0).round(2).tolist(),P.max(0).round(2).tolist());continue
            for p,d in zip(P,B):
                for k,w in d.items():
                    n=c.bone_name(k)
                    if n in OK or 'door' in n or 'light' in n or 'mirror' in n or not w:continue
                    A[(n,M.level,M.index,g.index)].append((*p,w))
    for k,p in sorted(A.items(),key=str):p=np.array(p);print('  ',*k,len(p),'s poids max',p[:,3].max(),p[:,:3].min(0).round(2).tolist(),p[:,:3].max(0).round(2).tolist())
    s=defaultdict(int)
    for k,n in X.items():s[k[3]]+=n
    print('   mots:',dict(s))
