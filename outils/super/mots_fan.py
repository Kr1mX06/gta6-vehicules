"""mots_fan.py <voiture> : paquets dont le mot d'os, ou un sommet, designe un os tournant (ventilateur, roue, moyeu, arbre...). Origine et fini."""
import sys,glob,numpy as np;sys.path.insert(0,'../../../tools/research');import vehfmt as V
K=('fan','wheel_','hub','brakedisc','drive','lookat','wiper','strut','spoiler','wing','shock','link_')
for v in sys.argv[1:]:
  for q in('raw','raw_mid','fen/hi','fen/mid'):
    try:c=V.load(f'{v}/{q}') if 'fen' in q else V.load(glob.glob(f'{v}/{q}/*')[0])
    except Exception as e:print(v,q,'ECHEC',str(e)[:80]);continue
    print('==',v,q,'os',len(c.bones),{b.name:b.index for b in c.bones if 'fan' in b.name})
    for M in c.models:
        f=c.palette_map(M)
        for g in M.geometries:
            P=g.positions();T=np.array(g.triangles);J=g.joints();J=None if J is None else J[:,0]
            for m in g.meshlets:
                n=c.bone_name(f(m.bone_word)) if m.bone_word not in(None,65535) else ''
                i=np.array(m.vertices)
                nj={c.bone_name(f(int(x))) for x in J[i]} if J is not None else set()
                h=[x for x in {n}|nj if any(k in x for k in K) and 'steering' not in x]
                if any('fan' in x for x in h) or (h and M.level==0 and 'fen' in q):print('  niv',M.level,f'{M.index}.{g.index}','mot',m.bone_word,n,'sommets',sorted(nj)[:4],len(i),P[i].min(0).round(2).tolist(),P[i].max(0).round(2).tolist())
