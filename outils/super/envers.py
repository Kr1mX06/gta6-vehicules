import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvert9 as O
D=dict(vitello='super/raw_hash_cc782a6096986729',tempesta='super/raw_hash_0814dd16a74f787f',furia='super/raw_hash_eb5015bffbc30a47',bmw='sport/raw_hash_62367f8c81abab61',porsche='sport/raw_hash_92058099bf07c8f0')
tn=lambda g:np.array(g.triangles).reshape(-1,3)
for n,d in D.items():
    a=V.load(f'final/{n}/hi');b=V.load('../../donor/vehicles_cars_'+d);B={f'{M.index}.{g.index}':g for M in b.models if not M.level for g in M.geometries};nm=[x.name for x in a.bones]
    for M in a.models:
        if M.level:continue
        f=a.palette_map(M)
        for g in M.geometries:
            if g.count<4 or g.joints() is None or g.shader_hash>>16!=0x4aa3:continue
            J=O.lu(g);T=tn(g);bn=np.array([nm[min(f(int(k)),len(nm)-1)] for k in J]);o=B.get(f'{M.index}.{g.index}');P=g.positions();N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])/2
            for k in('bonnet_mesh','boot_mesh'):
                s=(bn[T]==k).all(1)
                if s.sum():
                    z=N[s][:,2];print(n,f'{M.index}.{g.index}',k,'tri',int(s.sum()),'dessus',z[z>0].sum().round(2),'dessous',(-z[z<0].sum()).round(2),'| tris',len(T),'/',len(tn(o)) if o else 0,'som',g.count,'/',o.count if o else 0,flush=True)
