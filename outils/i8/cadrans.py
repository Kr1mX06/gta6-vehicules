# ilots des emplacements compteurs/ecrans d'un fragment d'origine
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
c=V.load(sys.argv[1])
for m in c.models:
    if m.level:continue
    pm=c.palette_map(m)
    for g in m.geometries:
        if g.shader_hash not in(0xf119f925,0x5a693bbe):continue
        p=g.positions();t=np.array(g.triangles).reshape(-1,3);r=np.arange(len(p))
        _,k=np.unique(p.round(4),axis=0,return_inverse=True);k=k.ravel();r=np.arange(k.max()+1)
        for _ in range(60):
            q=r[k[t]].min(1);n=r.copy()
            for i in range(3):np.minimum.at(n,k[t[:,i]],q)
            if (n==r).all():break
            r=n
        uv=np.array(g.elements(28)).reshape(g.count,-1);print('==',m.index,g.index,hex(g.shader_hash),g.count,'os',{c.bones[int(pm(int(x)&0xFFF))].name for x in g.joints(20)[:,0]} if 20 in g.channels else '-')
        for v in np.unique(r[k]):
            s=r[k]==v;f=t[s[t[:,0]]];nn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]).sum(0);print(int(s.sum()),len(f),p[s].min(0).round(3),p[s].max(0).round(3),'n',(nn/(np.linalg.norm(nn)+1e-12)).round(2),'uv',uv[s].min(0).round(3),uv[s].max(0).round(3))
for b in c.bones:
    if b.name in('dials','steeringwheel','steeringcolumn','interior'):print(b.name,[x for x in dir(b) if not x.startswith('_')])
