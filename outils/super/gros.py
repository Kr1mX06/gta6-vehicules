"""gros.py <sortie> <voiture> ex,ey,ez ax,ay,az fov [avant] : gros plan modele final, couleur par matiere, feux/verre distingues"""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,confond as K,ouvre as O,ouvert9 as W;from PIL import Image
o,v=sys.argv[1:3];e,a=[np.array([float(x) for x in s.split(',')]) for s in sys.argv[3:5]];fov=float(sys.argv[5]);T,m,I=K.faces(V.load(f'avant1436/{v}' if sys.argv[6:]==['avant'] else f'final/{v}/hi'));h=I[:,2]
C=np.array([W.MAT.get(int(x),W.CAI[v] if x<6 or 58<x<63 else (110,110,112)) for x in m],float);C[m==23]=(255,0,255);C[h==0x3b2]=(255,170,0);C[h==0x2964]=(255,60,60);k=np.ones(len(T),bool);k[np.isin(h,(0xfa9c,0x3892))]=False
print({hex(x):int((h==x).sum()) for x in np.unique(h)});n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k&=((T.mean(1)-e)*n).sum(1)<0;d=np.linalg.norm(T.mean(1)-a,axis=1)<2.2;k&=d
Image.fromarray(O.raster(T[k],C[k],e,a,fov,1000,640)).save(o)
