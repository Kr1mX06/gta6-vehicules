import sys,numpy as np,vraies_matieres as Z,collections;V=Z.V
for d in sys.argv[1:]:
    c=V.load(d)
    for m in c.models:
        if m.level:continue
        for g in m.geometries:
            if 24 not in g.channels or g.shader_hash>>16!=0x4aa3:continue
            E=np.asarray(g.elements(24))
            for k in(7,44,105):
                s=E[:,3]==k
                if s.sum()<40:continue
                print(d[-22:],f'{m.index}.{g.index} id{k} n={int(s.sum())}',{q:[(np.asarray(g.elements(q)).reshape(g.count,-1).view('u1').reshape(g.count,-1)[s][0].tobytes().hex() if 0 else collections.Counter(map(bytes,np.ascontiguousarray(g.elements(q)).view('u1').reshape(g.count,-1)[s])).most_common(1)[0][0].hex()),len(np.unique(np.ascontiguousarray(g.elements(q)).view('u1').reshape(g.count,-1)[s],axis=0))] for q in(9,24,25,28,29,30,31) if q in g.channels})
