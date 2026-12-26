"""repartit.py <voiture> <groups|groups_mid> : groupe trop gros pour 1 emplacement -> plusieurs (reglages "repartition" :
source, nouveau groupe, sommets max, triangles max, prefixes d'os, matieres). Ilots entiers, les plus gros d'abord ; jamais couper un ilot."""
import sys,json,numpy as np
v,g=sys.argv[1:3];W=f'game/custom/super/{v}/';J=json.load(open(W+'reglages.json'))
def sous(d,s):
    I=d['idx'].astype(int)[s];u,i=np.unique(I,return_inverse=True);return {k:(i.reshape(-1,3).astype('u4') if k=='idx' else x if k=='tags' else x[u]) for k,x in d.items()}
for src,neuf,mv,mt,os_,mat in J.get('repartition',{}).get(g,[]):
    d=dict(np.load(f'{W}{g}/{src}.npz'));I=d['idx'].astype(int);tg=d['tags'].astype(str)[d['tag'][I[:,0]]];f=np.array([t.split('@b.')[0] for t in tg]);b=np.array([t.split('@b.')[-1] for t in tg])
    ok=np.zeros(len(I),bool)
    for o in os_:ok|=np.char.startswith(b,o)
    r1=ok if os_ else ok;pr=np.where(np.array([any(x.startswith(o) for o in os_[:2]) for x in b])&~np.isin(b,['interior','bodyshell']),0,np.where(np.isin(f,mat),1,9))   # 0 = os demande, 1 = matiere demandee
    if os_ in(['interior'],['bodyshell']):pr=np.where(ok&np.isin(f,mat),1,9)
    _,w=np.unique(d['pos'].round(4),axis=0,return_inverse=True);w=w.ravel();r=np.arange(w.max()+1);e=w[I]
    while 1:
        m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,k],m) for k in range(3)];n=n[n]
        if (n==r).all():break
        r=n
    il=r[e[:,0]];cle=il*20000+np.unique(tg,return_inverse=True)[1];s=np.zeros(len(I),bool);nv=nt=0
    L=[]
    for k,p in {(k,p) for k,p in zip(cle.tolist(),pr.tolist()) if p<9}:
        z=np.nonzero(cle==k)[0];L.append((p,-len(z),k,z))
    for p,_,k,z in sorted(L,key=lambda x:x[:3]):
        a=len(np.unique(I[z]))
        if nv+a<=mv and nt+len(z)<=mt:s[z]=True;nv+=a;nt+=len(z)
    A,B=sous(d,s),sous(d,~s);assert len(A['pos'])<=mv;np.savez(f'{W}{g}/{neuf}.npz',**A);np.savez(f'{W}{g}/{src}.npz',**B);P=J['places'][g].get(src)
    print(g,neuf,len(A['pos']),len(A['idx']),'max',mv,mt,'| reste',src,len(B['pos']),len(B['idx']),'max',P)
