"""beige.py [ecrit] : RS6, 2 panneaux de haut-parleur sur planche de bord en matiere siege claire (id 47) -> noir planche (id 193, sinon 44)"""
import sys,numpy as np,paq,autres_capots
E=sys.argv[-1]=='ecrit';W=[]
for q in('hi','mid'):
    c,_,base=paq.charge('rs6',q)
    for m in c.models:
        if m.level:continue
        for g in m.geometries:
            if g.count<4 or not all(k in g.channels for k in(24,25)):continue
            l=np.asarray(g.elements(24))[:,3];P=g.positions();z=(l==47)&(P[:,1]>.70)&(P[:,1]<1.05)&(P[:,2]>.5)&(P[:,2]<.62)
            if not z.any():continue
            T=np.array(g.triangles).reshape(-1,3);t=T[z[T].any(1)];assert z[t].all(),'triangle partage';I=np.where(z)[0];n=next(i for i in(193,44) if (l==i).any());cand=np.where(l==n)[0];D=bytearray(g.data)
            for i in I:
                s=cand[np.linalg.norm(P[cand]-P[i],axis=1).argmin()]
                for k in(24,25,29,30,31):
                    if k in g.channels:C=g.channels[k];D[C.offset+C.size*i:C.offset+C.size*(i+1)]=g.data[C.offset+C.size*s:C.offset+C.size*(s+1)]
            print(q,f'{m.index}.{g.index}','sommets',len(I),'tri',len(t),'->',n,P[I].min(0).round(2).tolist(),P[I].max(0).round(2).tolist(),'autres id47',int(((l==47)&~z).sum()));W.append((base+g.data_at,bytes(g.data),bytes(D)))
with open(paq.SP,'r+b' if E else 'rb') as f:
    for p,x,y in W:f.seek(p);assert f.read(len(x))==x
    if E:
        np.savez_compressed('avant_beige.npz',**{f'{i}_{p}':np.frombuffer(x,np.uint8) for i,(p,x,_) in enumerate(W)})
        for p,_,y in W:f.seek(p);f.write(y)
        print('ECRIT')
