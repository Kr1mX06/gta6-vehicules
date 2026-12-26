"""os_complet.py <voiture> <hash hi> <hash mid> : chaque sommet, TOUTES influences (poids>0), os masque &0xFFF ; boite par os fini contre origine, anomalies."""
import sys,glob,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import defaultdict
def boites(c):
    o=defaultdict(list);fl=set()
    for M in c.models:
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4:continue
            P=g.positions();J=g.joints();W=g.weights()
            if J is not None:
                fl|=set(np.unique(J>>12).tolist())
                for k in range(J.shape[1]):
                    s=np.ones(g.count,bool) if W is None else W[:,k]>0
                    if W is None and k:break
                    for b in np.unique(J[s,k]):
                        i=np.where(s&(J[:,k]==b))[0]
                        # sommets reellement lus par sommet : paquets sans mot
                        v={x for m in g.meshlets if m.bone_word in(None,65535) for x in m.vertices} if any(m.bone_word not in(None,65535) for m in g.meshlets) else None
                        n=len(i) if v is None else sum(1 for x in i if x in v)
                        o[(M.level,c.bone_name(f(int(b)&0xFFF)))].append((f'{M.index}.{g.index}/J{k}',len(i),n,P[i].min(0),P[i].max(0)))
            for m in g.meshlets:
                if m.bone_word in(None,65535):continue
                Q=P[np.array(m.vertices)];o[(M.level,c.bone_name(f(m.bone_word&0xFFF)))].append((f'{M.index}.{g.index}/mot',len(Q),len(Q),Q.min(0),Q.max(0)))
    return o,fl
v,h,m=sys.argv[1:4];K=('fan','wheel','hub','brake','drive','prop','spoiler','wing','shock','strut','susp','lookat','wiper','pedal','needle','dial','link')
for q,r in(('fen/hi',h),('fen/mid',m)):
    c=V.load(f'game/custom/super/{v}/{q}');A,fa=boites(c);o=V.load(glob.glob(f'game/donor/*/export_brut/*/hash_{r}.fragment')[0]);B,fb=boites(o)
    print('=====',q,'drapeaux',fa,'origine',fb)
    for (l,n),L in sorted(A.items()):
        if l:continue
        lo=np.min([x[3] for x in L],0);hi=np.max([x[4] for x in L],0);b=B.get((l,n))
        if b:bl=np.min([x[3] for x in b],0);bh=np.max([x[4] for x in b],0);e=max(np.max(bl-lo),np.max(hi-bh))
        else:e=9
        if e>.25 or any(k in n for k in K):print(f'{n:28} ecart {e:.2f}',lo.round(2).tolist(),hi.round(2).tolist(),[(x[0],x[1],x[2]) for x in L][:5])
