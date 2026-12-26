"""capot_rendu.py <voiture> <hi|mid> <sortie.png> : modele FINAL, capot moteur ouvert, 3 vues rapprochees ; + pieces du capot restees hors tole."""
import sys;from ouvert9 import *
v,q,s=sys.argv[1:4];c=V.load(f'final/{v}/{q}');b=c.bone_by_name['bonnet'].index;y=O.mats(c)[b][1,3];T,k,_=O.tris(c,{});ids=[i for i,x in enumerate(c.bones) if x.name in('bonnet','bonnet_mesh')];p=T[np.isin(k,ids)];a=45 if p[:,:,1].mean()>y else -45
G=scene(c,{'bonnet':(0,a)},v);m=p.mean((0,1));g=1 if m[1]>0 else -1;print(v,q,'tri capot',len(p),'angle',a,'boite',p.min((0,1)).round(2),p.max((0,1)).round(2))
I=[vue(*G,(-1.9,m[1]+g*2.6,1.7),(0,m[1],.75),40,640,420),vue(*G,(.9,m[1]+g*2.6,.75),(0,m[1],.95),36,640,420),vue(*G,(-2.8,m[1],1.1),(0,m[1],.9),34,640,420)]
Image.fromarray(np.hstack(I)).save(s)
