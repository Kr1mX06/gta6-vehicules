"""baie.py <voitures...> <png> : baie moteur, capot ote, faces arriere cachees (comme jeu), magenta = trou jusqu'au sol/dehors"""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O,ouvert9 as W;from PIL import Image
L=[]
for v in sys.argv[1:-1]:
    c=V.load(f'final/{v}/hi');A,C=[],[]
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4 or g.joints() is None or g.shader_hash>>16==0xfa9c:continue
            b=np.array([c.bone_name(f(int(k))) for k in W.lu(g)]);P=g.positions();t=np.array(g.triangles).reshape(-1,3);n=b[t[:,0]];y=P[t].mean(1)[:,1];lid=np.char.startswith(np.char.lower(n.astype(str)),('bonnet'))|np.char.startswith(n.astype(str),'boot');lid&=y<-.3
            m=np.asarray(g.elements(24))[t[:,0],3] if 24 in g.channels and g.shader_hash>>16==0x4aa3 else np.full(len(t),255);col=np.array([W.MAT.get(int(x),W.CAI.get(v,(200,60,60)) if x<6 or 58<x<63 else (110,110,112)) for x in m],float)*1.6;k=~lid;A.append(P[t][k]);C.append(col[k].clip(0,255))
    T,K=np.concatenate(A).astype(float),np.concatenate(C);y=-1.0
    R=[]
    for e,a in (((-1.0,-2.3,1.9),(.1,y-.1,.2)),((1.0,-2.3,1.9),(-.1,y-.1,.2)),((0,-1.1,2.6),(0,y-.12,0))):
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=((T.mean(1)-np.array(e))*n).sum(1)<0;im=O.raster(T[k],K[k],np.array(e),a,46,640,460);im[(im==20).all(2)]=(255,0,255);R.append(im)
    L.append(np.hstack(R))
Image.fromarray(np.vstack(L)).save(sys.argv[-1])
