"""ouvert9.py <sortie prefixe> <voitures...> : modele FINAL (sort.py), lecture des os comme le jeu, faces arriere cachees, ferme / portes / capots ouverts, couleur par matiere."""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O;from PIL import Image,ImageDraw
CAI=dict(vitello=(225,185,30),tempesta=(225,95,25),furia=(190,20,25),emerus=(235,120,30),thrax=(70,110,190),zorrusso=(150,155,165),italirsx=(200,25,30),bmw=(215,220,228),porsche=(190,30,40))
MAT={105:(38,38,42),7:(52,52,54),9:(48,48,50),10:(60,58,55),23:(150,152,158),6:(75,75,78),44:(25,25,28),57:(205,208,215),193:(62,56,52),46:(80,66,56),47:(95,80,68),48:(75,60,50),49:(50,50,52),184:(95,95,98),172:(66,66,70),120:(240,240,240),34:(190,205,215),192:(45,42,40),191:(50,46,44),208:(70,62,58),55:(40,38,38)}
def lu(g):
    J=np.asarray(g.joints()).copy();j=g.channels[20]
    if j.code==0x39 and 16 not in g.channels and not np.frombuffer(g.index_data[:4],'<u4')[0]>>17&1:J[:,0]=np.frombuffer(np.ascontiguousarray(g.elements(20)).tobytes(),'u1')[:g.count]
    return J[:,0]
def scene(c,rot,v):
    D=O.mats(c,rot)@np.linalg.inv(O.mats(c));T=[];C=[]
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4 or g.joints() is None:continue
            b=np.array([min(f(int(k)),len(c.bones)-1) for k in lu(g)]);P=np.c_[g.positions(),np.ones(g.count)];Q=np.einsum('nij,nj->ni',D[b],P)[:,:3];t=np.array(g.triangles).reshape(-1,3);h=g.shader_hash>>16
            if h==0xfa9c:
                n=np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]]);col=np.tile((70.,95,105),(len(t),1));k=np.arange(len(t))%2==0;t,col=t[k],col[k]
                if v in('emerus','thrax','bmw','italirsx','porsche'):pass
            elif h==0x4aa3 and 24 in g.channels:
                m=np.asarray(g.elements(24))[t[:,0],3];col=np.array([MAT.get(int(x),CAI[v] if x<6 or 58<x<63 else (110,110,112)) for x in m],float)
            else:col=np.tile((170.,165,160),(len(t),1))
            T.append(Q[t]);C.append(col)
    return np.concatenate(T),np.concatenate(C)
def vue(T,C,e,at,fov,w=430,h=270):
    E=np.array(e,float);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=((T.mean(1)-E)*n).sum(1)<0;return O.raster(T[k],C[k],E,at,fov,w,h)
if __name__=='__main__':
    for v in sys.argv[2:]:
        c=V.load(f'final/{v}/hi');N={b.name for b in c.bones};pap=v in('vitello','emerus','thrax','zorrusso');P={}
        for s,g in(('door_dside_f',1),('door_pside_f',-1)):
            if s in N:P[s]=(0,-55) if v=='vitello' else (0,-50) if v in('emerus','zorrusso') else (2,55*g*-1)
        K={}
        for n in('bonnet','boot'):
            if n in N:
                T0=[g for g in ()];b=c.bone_by_name[n].index;y=O.mats(c)[b][1,3];K[n]=(0,y)
        k2={}
        for n,(a,y) in K.items():
            T,b,_=O.tris(c,{});ids=[i for i,x in enumerate(c.bones) if x.name in(n,n+'_mesh')];p=T[np.isin(b,ids)]
            if len(p):k2[n]=(0,45 if p[:,:,1].mean()>y else -45)
        A=scene(c,{},v);B=scene(c,P,v);G=scene(c,k2,v)
        I=[vue(*A,(3.6,-4.6,1.7),(0,-.2,.25),42),vue(*B,(-3.9,2.9,1.5),(-.2,.3,.4),42),vue(*B,(-3.6,.2,.8),(-.3,.3,.35),44),vue(*G,(-2.6,-4.3,2.0),(0,-1.1,.55),36),vue(*G,(2.4,4.3,1.8),(0,1.2,.5),36)]
        im=Image.fromarray(np.hstack(I));ImageDraw.Draw(im).text((6,4),v+' '+str(k2),fill=(255,255,255));im.save(sys.argv[1]+v+'.png');print(v,k2,flush=True)
