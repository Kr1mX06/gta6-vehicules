"""bmw_biais.py <hi|mid> <png> [modele] : angle capture 22:54, couleur par piece/os, blanc = fond visible au travers"""
import sys;from ouvert9 import *
q,s=sys.argv[1:3];d=sys.argv[3] if len(sys.argv)>3 else f'final/bmw/{q}';c=V.load(d);T=[];C=[]
for M in c.models:
    if M.level:continue
    f=c.palette_map(M)
    for g in M.geometries:
        if g.count<4:continue
        P=g.positions().astype(float);t=np.array(g.triangles).reshape(-1,3);h=g.shader_hash>>16
        b=np.array([c.bone_name(min(f(int(k)),len(c.bones)-1)) for k in(lu(g) if g.joints() is not None else np.zeros(g.count,int))])[t[:,0]] if 1 else 0
        do=np.array(['door' in x or 'window' in x for x in b]);col=np.tile((70.,140,215) if h==0xfa9c else (200.,165,40) if h==0x4aa3 else (170.,60,60),(len(t),1));col[~do]*=.55
        if h==0xfa9c:print(M.index,g.index,'os verre',{x:int((b==x).sum()) for x in np.unique(b)})
        T.append(P[t]);C.append(col)
T=np.concatenate(T);C=np.concatenate(C);sens=float(np.sign(1));I=[]
E=np.array((-3.1,-4.6,.75));n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
for cul in(True,False):
    k=((T.mean(1)-E)*n).sum(1)<0 if cul else np.ones(len(T),bool);I.append(O.raster(T[k],C[k],E,(-.75,-.45,.72),11,900,560))
Image.fromarray(np.hstack(I)).save(s)
