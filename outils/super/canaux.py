import sys,numpy as np;sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research');import vehfmt as V
for f in sys.argv[1:]:
    c=V.load(f);R={}
    for m in c.models:
        if m.level:continue
        for g in m.geometries:
            if not all(q in g.channels for q in(24,25,29,30,31)):continue
            e=lambda q:np.array(g.elements(q)).reshape(g.count,-1);i=e(24)[:,3];P=g.positions();s=lambda q:np.ascontiguousarray(e(q)).copy().view('<i2').reshape(g.count,-1)/8192
            for k in np.unique(i):
                if k in(120,10,23,121,105,172,57):R.setdefault(int(k),[]).append((P[i==k],e(25)[i==k],s(29)[i==k],s(30)[i==k],s(31)[i==k],e(24)[i==k][:,:3]))
    print('==',f.split('/')[-1])
    for k,L in sorted(R.items()):
        P,a,b,d,h,t=(np.concatenate([x[j] for x in L]).astype(float) for j in range(6));A=np.c_[P,np.ones(len(P))]
        fit=lambda y:round(float(1-((y-A@np.linalg.lstsq(A,y,rcond=None)[0])**2).sum()/(((y-y.mean(0))**2).sum()+1e-9)),2) if len(y)>8 else None
        print(k,'n',len(P),'c25 octets min/med/max',[tuple(int(z) for z in np.percentile(a[:,j],(0,50,100))) for j in range(4)],'c24',[int(t[:,j].max()) for j in range(3)],'| 29 lin',fit(b),'30',fit(d),d.min(0).round(2),d.max(0).round(2),'31',fit(h),h.min(0).round(2),h.max(0).round(2))
