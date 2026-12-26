import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O;from PIL import Image
im=[]
for v in('furia','porsche'):
    c=V.load(f'final/{v}/hi');k=c.bone_by_name['steeringwheel'].index;W=O.mats(c)[k];C=W[:3,3]
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            if g.count<4 or g.joints() is None or (g.shader_hash>>16)==0xfa9c:continue
            P=g.positions().astype(float);T=np.array(g.triangles).reshape(-1,3);mf=c.palette_map(M);b=np.array([mf(int(x)) for x in g.joints()[:,0]])
            _,w=np.unique(P.round(4),axis=0,return_inverse=True);w=w.ravel();r=np.arange(w.max()+1);e=w[T]
            while 1:
                m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,j],m) for j in range(3)];n=n[n]
                if (n==r).all():break
                r=n
            il=r[w];d=np.linalg.norm(P-C,axis=1);id_=np.asarray(g.elements(24))[:,3] if 24 in g.channels else None
            for i in np.unique(il[d<.21]):
                s=il==i;t=s[T[:,0]].sum()
                if t<20 or d[s].max()>.35:
                    if t>=20 and (d[s]<.21).sum()>300:print(v,f'{M.index}.{g.index}','GROS ilot',i,'tri',int(t),'dont pres',int((d[s]<.21).sum()),'dist max',round(d[s].max(),2))
                    continue
                q=P[s];print(v,f'{M.index}.{g.index}','ilot',i,'tri',int(t),'os',c.bone_name(int(b[s][0])),'mat',int(id_[s][0]),'centre',q.mean(0).round(3),'taille',(q.max(0)-q.min(0)).round(3),'dist',d[s].min().round(3),d[s].max().round(3))
