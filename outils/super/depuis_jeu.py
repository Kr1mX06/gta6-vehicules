"""depuis_jeu.py <fen> <dossier sortie> [json emplacements] : donnees finales du jeu -> groupes pour rendu.py (couleur par id matiere, uv ecusson/cadrans)."""
import sys,os,json,shutil;sys.path.insert(0,'tools/research')
import vehfmt as V,numpy as np
q,O=sys.argv[1:3];c=V.load(q);shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
L={0:'paint',23:'black',105:'accent',34:'miroir',44:'ecran',46:'siege',47:'siege2',49:'sol',171:'retro',172:'garniture',184:'plafond',191:'coussin',192:'volant',193:'planche',57:'metal',10:'housing',121:'badge'}
if os.environ.get('DEUX'):L.update({i:'paint' for i in(0,1,2,3,4,5,59,60,61,62,65,66,69)})   # voiture d'origine : 1 id de peinture par panneau
S={0xFA9CC069:'glass',0x389206D1:'lens',0x29648098:'lamp',0x5A693BBE:'cadran'}
for m in c.models:
    if m.level:continue
    for g in m.geometries:
        if g.count<10:continue
        p=g.positions().astype(float);t=np.array(g.triangles).reshape(-1,3);f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);n=np.zeros_like(p);[np.add.at(n,t[:,k],f) for k in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        uv=np.frombuffer(np.array(g.elements(28)).reshape(g.count,-1)[:,:4].astype(np.uint8).tobytes(),np.int16).reshape(-1,2)/8192 if 28 in g.channels else np.zeros((g.count,2))
        s=S.get(g.shader_hash);b=np.array([c.bones[int(x)&0xFFF].name for x in g.joints(20)[:,0]]) if 20 in g.channels else np.array(['-']*g.count)
        look=np.array(g.elements(24)).reshape(g.count,-1)[:,3];nom=np.array([(s or L.get(int(l),'black'))+'@'+x for l,x in zip(look,b)]);tg,ti=np.unique(nom,return_inverse=True)
        ex='verre' if s=='glass' else 'badge' if 'badge' in tg[0] else 'cadran' if s=='cadran' else 'p';np.savez(f'{O}/{ex}_{m.index}_{g.index}.npz',pos=p,nrm=n,uv=uv,idx=t,tag=ti,tags=tg)
        if ex in('badge','cadran'):print(ex,m.index,g.index,'uv',uv.min(0).round(3),uv.max(0).round(3))
