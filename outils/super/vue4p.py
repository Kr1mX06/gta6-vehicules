"""vue4p.py <dossier modele> <png> <r,g,b> : 4 portes, ferme / ouvert (portes, capot, hayon) comme le jeu"""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O,ouvert9 as W;from PIL import Image
d,o,k=sys.argv[1:4];W.CAI['x']=tuple(map(int,k.split(',')));c=V.load(d);N={b.name for b in c.bones}
P={n:(2,-60 if 'dside' in n else 60) for n in('door_dside_f','door_pside_f','door_dside_r','door_pside_r') if n in N};P.update({('bonnet' if 'bonnet' in N else 'Bonnet'):(0,45),'boot':(0,-70)})
A=W.scene(c,{},'x');B=W.scene(c,P,'x');w,h=760,470
im=[np.hstack([W.vue(*A,(-4.2,4.3,1.7),(0,.1,.3),46,w,h),W.vue(*A,(-4,-4.6,1.8),(0,-.2,.3),46,w,h)]),np.hstack([W.vue(*B,(-4.6,4.3,1.9),(0,.1,.4),50,w,h),W.vue(*B,(-4.2,-5,2),(0,-.2,.5),50,w,h)])]
Image.fromarray(np.vstack(im)).save(o)
