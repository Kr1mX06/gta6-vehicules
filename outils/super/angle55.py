import sys;sys.path[:0]=['tools/research','game/custom/super'];import numpy as np,vehfmt as V;from PIL import Image;import ouvre as O
c=V.load('game/custom/super/vitello/fen/hi');I=[]
for e,at in(((-1.7,-2.2,1.55),(.35,-1.0,.6)),((1.7,-2.2,1.55),(-.35,-1.0,.6))):
    for a in(0,-55):
        T,b,s=O.tris(c,{'bonnet':(0,a)});C=np.array([O.COL.get(c.bone_name(int(q)),(150,150,150)) for q in b],float);bo=b==c.bone_by_name['bonnet_mesh'].index
        C[(s==100)&bo]=(255,220,0);C[(s==100)&~bo]=(190,170,60);C[bo&(s==101)]=(255,90,90);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);E=np.array(e);k=(((T.mean(1)-E)*n).sum(1)<0)&(s!=12)
        I.append(O.raster(T[k],C[k],E,at,60,640,360))
Image.fromarray(np.vstack([np.hstack(I[:2]),np.hstack(I[2:])])).save(__import__('os').path.expanduser('~/vimod_essais/a55.png'))
