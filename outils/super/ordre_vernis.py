"""ordre_vernis.py : vernis BMW, triangles ranges par voisinage (tampon de paquets plus petit) ; apres normales.py bmw. Geometrie identique."""
import numpy as np
def liste(I,W=31):
    L=[];p={};n=0
    for t in I.tolist():
        for v in t:
            if v not in p or n-p[v]>W-2:p[v]=n;n+=1
    return n
def range_(I,W=28):
    I=[tuple(t) for t in I.tolist()];inc={}
    for k,t in enumerate(I):
        for v in t:inc.setdefault(v,set()).add(k)
    reste=set(range(len(I)));o=[];p={};n=0;rec=[]
    while reste:
        C={k for v in rec if n-p[v]<=W for k in inc[v]}
        if C:k=max(C,key=lambda k:(sum(v in p and n-p[v]<=W for v in I[k]),-sum(len(inc[v]) for v in I[k]),-min(p.get(v,0) for v in I[k]),-k))
        else:k=min(reste,key=lambda k:(sum(len(inc[v]) for v in I[k]),k))
        for v in I[k]:
            if v not in p or n-p[v]>W:p[v]=n;n+=1;rec.append(v)
            inc[v].discard(k)
        rec=rec[-W-2:];reste.discard(k);o.append(k)
    return o
for g in('groups','groups_mid'):
    f=f'../i8v11/{g}/glass.npz'
    with open(f,'rb') as h:d=dict(np.load(h))
    I=d['idx'].astype(int);t=d['tag'][I[:,0]];o=np.concatenate([np.nonzero(t==k)[0][range_(I[t==k])] for k in np.unique(t)]);assert sorted(o)==list(range(len(I)))
    print(g,'liste',liste(I),'->',liste(I[o]));d['idx']=d['idx'][o];np.savez(f,**d)
