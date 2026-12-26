"""verif_ecu.py <voiture...> : ecussons relus DANS l'archive finie (fen/hi) : positions, uv, os ; dessin a plat avec image -> <v>/verif_ecu.png"""
import sys,json,numpy as np;from PIL import Image,ImageDraw
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research');import vehfmt as V
for v in sys.argv[1:]:
    J=json.load(open(f'{v}/reglages.json'))['couleur'];o=None
    for q,g_ in(('hi','groups'),('mid','groups_mid')):
        c=V.load(f'{v}/fen/{q}');mi,gi=map(int,J[q].split('.'));m=[m for m in c.models if (m.level,m.index)==(0,mi)][0];g=m.geometries[gi];P=g.positions();d=np.load(f'{v}/{g_}/ecu.npz')
        uv=np.frombuffer(g.channels[28].data if hasattr(g.channels[28],'data') else g.raw(28),'<i2').reshape(len(P),-1)[:,:2]/8192 if 0 else None
        T=getattr(g,'triangles',None);T=T() if callable(T) else T
        A=np.array([P[t] for t in T]) if T is not None else None;c0=d['pos'][d['idx'].astype(int)].mean(1);c1=A.mean(1) if A is not None else P
        e=np.array([np.linalg.norm(c1-x,axis=1).min() for x in c0]);print(v,q,'triangles',len(c1),'attendus',len(c0),'ecart max mm %.2f'%(e.max()*1000))
