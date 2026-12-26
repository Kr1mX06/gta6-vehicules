import sys,glob;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V;from collections import Counter;from cages_ctrl import H
for v in sys.argv[1:]:
    for nom,f in(('ORIGINE',glob.glob(f'../../donor/*/raw_hash_{H[v]}')[0]),('nous',f'final/{v}/hi')):
        c=V.load(f);R={}
        for M in c.models:
            if M.level:continue
            for g in M.geometries:
                if g.count<4 or 24 not in g.channels or g.shader_hash>>16!=0x4aa3:continue
                m=np.asarray(g.elements(24))[:,3];s=(m<6)|((m>58)&(m<63))
                if not s.any():continue
                for k in g.channels:
                    if k in(0,4,9,16,20,33,24):continue
                    e=np.asarray(g.elements(k))[s];R.setdefault(k,Counter()).update(map(tuple,e.tolist()))
                R.setdefault(24,Counter()).update(map(tuple,np.asarray(g.elements(24))[s].tolist()))
        print('==',v,nom)
        for k in sorted(R):t=sum(R[k].values());print('  canal',k,'n',t,'differents',len(R[k]),[(a,f'{b/t:.0%}') for a,b in R[k].most_common(4)])
