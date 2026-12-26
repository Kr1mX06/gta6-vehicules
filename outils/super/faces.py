"""faces.py <dossier raw> <sortie> [ex ey ez ax ay az fov] : rendu ferme/ouvert SANS faces arriere (comme jeu), couleur par emplacement capot"""
import sys;sys.path[:0]=['tools/research','game/custom/super'];import numpy as np,vehfmt as V;from PIL import Image;import ouvre as O
c=V.load(sys.argv[1]);a=[float(x) for x in sys.argv[3:]] or [0,-3.6,2.2,0,-1.3,.55,35];e,at,f=np.array(a[:3]),a[3:6],a[6];I=[]
for rot in({},{'bonnet':(0,-50)}):
    T,b,s=O.tris(c,rot);C=np.array([O.COL.get(c.bone_name(int(q)),(150,150,150)) for q in b],float);bo=b==c.bone_by_name['bonnet_mesh'].index
    C[bo&(s%100>9)]=(90,200,255);C[bo&(s==101)]=(255,90,90);C[bo&(s==100)]=(255,220,0)
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);av=((T.mean(1)-e)*n).sum(1)<0
    for k in(np.ones(len(T),bool),av):I.append(O.raster(T[k],C[k],e,at,f,800,560))
Image.fromarray(np.vstack([np.hstack(I[:2]),np.hstack(I[2:])])).save(sys.argv[2])
