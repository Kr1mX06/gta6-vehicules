import sys,numpy as np;sys.path[:0]=['tools/import','tools/research'];import import_car as I,vehfmt as V
from pathlib import Path;from PIL import Image,ImageDraw
A=I.ROOT/'game/custom/i8v13/out/vehicles_cars_sport.rpf';C=[]
L=[('bmw','hash_62367f8c81abab61','1.3','game/custom/i8v11/groups/badge.npz','759',.5),('bmw_mid','hash_8301db4a578f18c5','1.3','game/custom/i8v11/groups_mid/badge.npz','759',.5),('911 seuil','hash_92058099bf07c8f0','1.3','game/custom/porsche/groups/ecu.npz','601',1),('911 seuil mid','hash_cef88580b8f15c31','1.3','game/custom/porsche/groups_mid/ecu.npz','601',1),('911 blason','hash_92058099bf07c8f0','1.4','game/custom/porsche/groups/badge.npz','601',1)]
vu=None
for nom,f,s,npz,t,ech in L:
    d_=I.ROOT/'game/custom/i8v13/relu'/f
    if f!=vu:I.raw_export(A,f,d_);vu=f
    c=V.load(str(d_));mi,gi=map(int,s.split('.'));g=[m for m in c.models if (m.level,m.index)==(0,mi)][0].geometries[gi];P=g.positions();T=np.array(g.triangles).reshape(-1,3);u=np.array(g.elements(28)).reshape(g.count,-1).copy().view('<i2').reshape(g.count,-1)[:,:2]/8192
    d=np.load(npz);q=d['pos'][d['idx'].astype(int)].mean(1);c1=P[T].mean(1);e=[np.linalg.norm(c1-x,axis=1).min() for x in q]
    ids=np.unique(np.array(g.elements(24)).reshape(g.count,-1)[:,3]);j=np.array(g.elements(20)).reshape(g.count,-1)[:,0] if 20 in g.channels else []
    print(nom,'tri',len(T),'attendus',len(q),'ecart mm %.2f'%(max(e)*1000),'ids',ids.tolist(),'os',{c.bones[int(b)].name:int((j==b).sum()) for b in np.unique(j)})
    if 'mid' in nom:continue
    im=np.asarray(Image.open(f'game/custom/super/tex/v10/{t}.png').convert('RGB'));H,W=im.shape[:2]
    # vues par piece : projection sur plan moyen, couleur image
    k=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();lab=np.arange(k.max()+1)
    for _ in range(200):
        m=lab[k[T]].min(1);o=lab.copy();[np.minimum.at(lab,k[T[:,i]],m) for i in range(3)]
        if (o==lab).all():break
    G=lab[k[T[:,0]]];cen={l:P[T[G==l]].reshape(-1,3).mean(0) for l in np.unique(G)};fait=[]
    for l in cen:
        if any(np.linalg.norm(cen[l]-cen[z])<.25 and abs(cen[l][0]-cen[z][0])<.03 and nom!='911 blason' and abs(cen[l][0])>.7 for z in fait):continue
        fait.append(l);w=[z for z in cen if z==l or abs(cen[l][0])>.7 and abs(cen[l][0]-cen[z][0])<.03];t_=T[np.isin(G,w)];p=P[t_];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]).sum(0);n/=np.linalg.norm(n)
        up=np.array([0,0,1.]) if abs(n[2])<.8 else (np.array([-np.sign(cen[l][0]),0,0]) if abs(cen[l][0])>.7 else np.array([0,-np.sign(cen[l][1]),0]));y=up-n*(up@n);y/=np.linalg.norm(y);x=np.cross(y,n);xy=np.stack([p@x,-(p@y)],2);a=xy.reshape(-1,2);lo,hi=a.min(0),a.max(0);z=230/max(hi-lo);I_=np.full((240,240,3),60,'u1')
        for tri,uv in zip((xy-(lo+hi)/2)*z+120,u[t_]):
            b0=np.floor(tri.min(0)).astype(int).clip(0,239);b1=np.ceil(tri.max(0)).astype(int).clip(0,239);X,Y=np.meshgrid(np.arange(b0[0],b1[0]+1),np.arange(b0[1],b1[1]+1));M=np.c_[tri,np.ones(3)].T
            if abs(np.linalg.det(M))<1e-9:continue
            B=np.linalg.inv(M)@np.stack([X.ravel(),Y.ravel(),np.ones(X.size)]);ok=(B>=-1e-6).all(0);w_=B[:,ok].T@uv*[ech*2 if ech==.5 else 1,1];I_[Y.ravel()[ok],X.ravel()[ok]]=im[(w_[:,1]*H).astype(int)%H,(w_[:,0]*W).astype(int)%W]
        q_=Image.fromarray(I_);C.append(q_)
o=Image.new('RGB',(5*244,(len(C)+4)//5*244))
for i,q in enumerate(C):o.paste(q,(i%5*244,i//5*244))
o.save(__import__('os').path.expanduser('~/vimod_essais/sup/relit.png'))
