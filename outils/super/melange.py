"""melange.py : paquets a plusieurs os (mot 65535) de chaque voiture finie, niveau 0, avec materiau et os ; et d'origine."""
import sys,glob,os,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter
for v in ['vitello','emerus','furia','tempesta','thrax','zorrusso','italirsx']:
  for q in('fen/hi',):
    try:c=V.load(f'game/custom/super/{v}/{q}')
    except Exception as e:print(v,q,'?',str(e)[:60]);continue
    print('==',v,{b.name:b.index for b in c.bones if 'fan' in b.name})
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            w=[m.bone_word for m in g.meshlets];n=sum(x==65535 for x in w);z=sum(x is None for x in w)
            if g.count<4 or not(n or z):continue
            J=g.joints();ch=g.ch33();P=g.positions();T=np.array(g.triangles).reshape(-1,3)
            mi=0 if J is None else int((J[T][:,:,0]!=J[T][:,:1,0]).any(1).sum())
            L=np.linalg.norm(P[T]-P[np.roll(T,1,1)],axis=2).max()
            print('  ',f'{M.index}.{g.index}',hex(g.shader_hash),g.count,'paq',len(w),'melange',n,'sans mot',z,'os',None if J is None else {c.bone_name(f(int(k))):int(x) for k,x in Counter(J[:,0].tolist()).items()},'tri a cheval',mi,'arete max %.2f'%L,'ch33',None if ch is None else (ch.shape[1],Counter((ch[:,0]&0x7fff)[(ch[:,0]&0x8000)!=0].tolist()).most_common(4)),'canaux',{k:(x.code,x.size) for k,x in g.channels.items()})
