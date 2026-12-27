import sys,numpy as np,paq
sys.argv=['x'];exec(open(paq.R+'tools/research/bounds_check.py').read().split('for path in')[0].split('import vehfmt')[-1]) if 0 else None
def half(h):return float(np.array([h],'<u2').view('<f2')[0])
for v in('rs6','m5','tempesta','bmw','porsche'):
    for q in('hi','mid'):
        c,g,_=paq.charge(v,q);P=g.positions();e=0;w31=0
        for m in g.meshlets:
            a,_,b,z=m.words;ex=b>>28;C=np.array([(x-2048)*2.**(ex-4) for x in(b&0xfff,b>>12&0xfff,z&0xfff)]);e=max(e,np.linalg.norm(P[m.vertices]-C,axis=1).max()-half(a>>16))
        tw=np.frombuffer(g.index_data,'<u4')[3+4*len(g.meshlets):][:len(g.triangles)]
        for m in g.meshlets:
            h=-1
            for x in tw[m.first_triangle:m.first_triangle+m.nt]:
                t=[int(x)>>s&127 for s in(0,7,14)];h=max(h,*t);w31=max(w31,h-min(t));assert max(t)<m.nv
        B=np.array(g.box);print(v,q,'depassement sphere mm %.3f'%(e*1000),'recul max',w31,'boite contient',bool((P.min(0)>=B[0]-1e-5).all() and (P.max(0)<=B[1]+1e-5).all()))
