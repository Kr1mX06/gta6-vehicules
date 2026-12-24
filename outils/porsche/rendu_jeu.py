# rendu depuis donnees finales du jeu (fen/<hi|mid>) : couleur par emplacement, verifie styles + os
import sys;sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research')
import numpy as np,vehfmt as V
q=sys.argv[1];c=V.load(q);out={}
for m in c.models:
    if m.level:continue
    pm=c.palette_map(m)
    for g in m.geometries:
        if g.count<10:continue
        p=g.positions();t=np.array(g.triangles() if callable(getattr(g,'triangles',None)) else g.triangles).reshape(-1,3)
        uv=np.array(g.elements(28)).reshape(g.count,-1) if 28 in g.channels else np.zeros((g.count,2));look=np.array(g.elements(24)).reshape(g.count,-1)[:,3]
        b=np.array([c.bones[int(pm(int(x)&0xFFF))].name for x in g.joints(20)[:,0]]) if 20 in g.channels else np.array(['-']*g.count)
        k=f'{m.index}.{g.index}';out[k+'_p']=p;out[k+'_t']=t;out[k+'_l']=look
        if k=='1.4':out['uv']=uv
        print(k,g.count,len(t),hex(g.shader_hash),'look',dict(zip(*[x.tolist() for x in np.unique(look,return_counts=True)])),'os',dict(zip(*[x.tolist() for x in np.unique(b,return_counts=True)])),p.min(0).round(2),p.max(0).round(2))
np.savez(sys.argv[2],**out)
