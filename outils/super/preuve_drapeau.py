"""Rejoue sur PC ce que le jeu lit sans drapeau 0x20000 (os 2 octets lus comme 1 octet) : gauche lecture juste, droite lecture fausse."""
import sys;sys.path[:0]=['tools/research','game/custom/super'];import numpy as np,vehfmt as V;from PIL import Image;import ouvre as O
c=V.load('game/custom/super/vitello/fen/hi')
def faux(g):
    j=g.channels.get(20);w=int(np.frombuffer(g.index_data[:4],'<u4')[0]);J=np.asarray(g.joints()).copy()
    if j.code==0x39 and 16 not in g.channels and not w>>17&1:J[:,0]=np.frombuffer(np.ascontiguousarray(g.elements(20)).tobytes(),'u1')[:g.count]
    return J
print('taille canal 20',{(hex(g.channels[20].code),g.channels[20].size) for M in c.models for g in M.geometries if 20 in g.channels})
k=c.bone_by_name['bonnet_mesh'].index
for M in c.models:
    if M.level:continue
    for g in M.geometries:
        if g.count<4 or g.joints() is None or 20 not in g.channels:continue
        a=np.asarray(g.joints())[:,0]&0xfff;b=faux(g)[:,0]&0xfff
        if (a==k).any():print(f'{M.index}.{g.index} capot moteur : sommets',int((a==k).sum()),'encore sur capot en lecture fausse',int((b[a==k]==k).sum()),'os lus',{c.bone_name(int(q)):int((b[a==k]==q).sum()) for q in np.unique(b[a==k])[:8]})
I=[];orig=V.Geometry.joints if hasattr(V,'Geometry') else type(c.models[0].geometries[0]).joints;K=type(c.models[0].geometries[0])
for mode in(0,1):
    if mode:
        cache={id(g):faux(g) for M in c.models for g in M.geometries if 20 in g.channels and g.joints() is not None};K.joints=lambda s:cache.get(id(s),None) if id(s) in cache else orig(s)
    row=[]
    for rot,e,at in(({'bonnet':(0,-55)},(-1.7,-2.2,1.55),(.35,-1.0,.6)),({'door_dside_f':(0,-50)},(-4.2,1.8,1.3),(-.5,.4,.4))):
        T,b,s=O.tris(c,rot);C=np.array([O.COL.get(c.bone_name(int(q)),(150,150,150)) for q in b],float);C[s==100]=(230,190,30)
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);E=np.array(e);q=(((T.mean(1)-E)*n).sum(1)<0)&(s!=12);row.append(O.raster(T[q],C[q],E,at,60,640,360))
    I.append(np.hstack(row))
Image.fromarray(np.vstack(I)).save(sys.argv[1])
