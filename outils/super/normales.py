"""normales.py <voiture> <groups|groups_mid> [ecrit] : normales lissees a travers aretes vives = reflets mous. Refait seulement coins qui devient de >20 deg de leur face :
moyenne ponderee par aire des faces voisines a <35 deg. Sommets coupes tant que place (slots.txt/limite), sinon normale des grandes faces. Rejouable : part de *.avant_nrm. APRES capot_net / bouche_vernis."""
import numpy as np,os,sys,shutil
LIM=float(os.environ.get('NRM_LIM','1.10'))   # croissance maxi si limite inconnue
def faces(d):
    I=d['idx'].astype(int);P=d['pos'][I].astype(float);c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(c,axis=1);n=c/(a[:,None]+1e-15);N=d['nrm'][I].astype(float);N/=np.linalg.norm(N,axis=2)[...,None]+1e-9;s=np.sign((N.sum(1)*n).sum(1));s[s==0]=1;return I,n*s[:,None],a/2,N
def corrige(d,vmax,seuil=20,garde=None):
    I,F,A,N=faces(d);m=len(I);ok=A>1e-9;_,w=np.unique(np.round(d['pos'].astype(float)/1e-4).astype(int),axis=0,return_inverse=True);w=w.ravel()
    cw=w[I].ravel();cf=np.repeat(np.arange(m),3);o=np.argsort(cw,kind='stable');cw,cf=cw[o],cf[o];deb=np.searchsorted(cw,np.arange(w.max()+2))
    dev=np.degrees(np.arccos(np.clip((N*F[:,None]).sum(2),-1,1)));mau=(dev>seuil)&ok[:,None]
    if garde:mau&=~garde(d['pos'][I].astype(float).mean(1))[:,None]
    Vm=np.zeros(len(d['pos']),bool);Vm[I[mau]]=True   # sommets touches
    C=N.copy()
    for t,k in zip(*np.nonzero(Vm[I]&ok[:,None])):
        f=cf[deb[w[I[t,k]]]:deb[w[I[t,k]]+1]];f=f[ok[f]];g=f[F[f]@F[t]>.82];x=(F[g]*A[g,None]).sum(0);C[t,k]=x/(np.linalg.norm(x)+1e-15)
    # sommets : regroupe coins de meme normale ; coupe par ordre d'aire gagnee
    par={};V=I.copy();src=[];nn=d['nrm'].astype(float).copy();b=len(nn);cand=[]
    tt,kk=np.nonzero(Vm[I])
    for t,k in zip(tt,kk):par.setdefault(I[t,k],[]).append((t,k))
    for v,L in par.items():
        G=[]
        for t,k in L:
            for g in G:
                if g[0]@C[t,k]>.985:g[1].append((t,k));g[2]+=A[t];break
            else:G.append([C[t,k],[(t,k)],A[t]])
        G.sort(key=lambda g:-g[2]);nn[v]=G[0][0];cand+=[(g[2]*(1-g[0]@G[0][0]),v,g) for g in G[1:]]
    cand.sort(key=lambda x:-x[0]);place=max(0,vmax-b);add=[]
    for v in {v for _,v,_ in cand[place:]}:   # sommet pas coupe : garde l'ancienne normale si elle sert mieux l'ensemble de ses faces
        L=[(t,k) for t,k in par[v] if ok[t]];e_=lambda n:sum(A[t]*(1-n@C[t,k]) for t,k in L);n0=nn[v]*0+d['nrm'][v]/(np.linalg.norm(d['nrm'][v])+1e-9)
        if L and e_(n0)<=e_(nn[v]):nn[v]=n0
    for x,v,g in cand[:place]:
        for t,k in g[1]:V[t,k]=b+len(add)
        add.append((v,g[0]))
    e={k:x.copy() for k,x in d.items()}
    if add:
        s=np.array([v for v,_ in add])
        for k in e:
            if k not in('idx','tags'):e[k]=np.r_[e[k],e[k][s]]
        nn=np.r_[nn,np.array([n for _,n in add])]
    e['nrm']=nn.astype(d['nrm'].dtype);e['idx']=V.astype(d['idx'].dtype);return e,len(cand),len(add)
def mes(d):
    _,F,A,N=faces(d);x=np.degrees(np.arccos(np.clip((N*F[:,None]).sum(2),-1,1)));return A[x.max(1)>20].sum()/A.sum()
def limites(v,g):
    import json,re
    if v=='bmw':return dict(paint=14820,paintdoor=4150,glass=2860,trim_b=12400,trimdoor=6800) if g=='groups' else dict(paint=11400,paintdoor=2150,glass=2050,trim_b=6800,trimdoor=2850)
    S='C:/ps5-autoloader/krims-menu/vimod/game/custom/super/';o=[{},{}];k=-1
    for l in open(S+v+'/slots.txt'):
        q=re.match(r'(\d+\.\d+) L0 sh \w+ v(\d+)',l)
        if q:k+=q[1]=='0.0';o[k][q[1]]=int(q[2])
    r=json.load(open(S+v+'/reglages.json'));p=json.load(open(S+f"../../../tools/import/profiles/{r.get('profil',v)}.json"));t=(p if g=='groups' else p['mid'])['model_transplant'];return {x.split(':')[1]:o[g!='groups'].get(x[4:].split(':')[0]) for x in t if isinstance(x,str) and x.startswith('put=')}
if __name__=='__main__':
    v,g=sys.argv[1:3];ec=sys.argv[-1]=='ecrit';W=('../i8v11' if v=='bmw' else v)+'/'+g+'/';Lm=limites(v,g)
    for n in('paint','paintdoor','glass','trim_b','trimdoor'):
        f=W+n+'.npz'
        if not os.path.exists(f):continue
        if ec and not os.path.exists(f+'.avant_nrm'):shutil.copy2(f,f+'.avant_nrm')
        with open(f+'.avant_nrm' if os.path.exists(f+'.avant_nrm') else f,'rb') as h:d=dict(np.load(h))
        lim=Lm.get(n);vm=max(len(d['pos']),int(lim*(1 if v=='bmw' else .97))) if lim else len(d['pos']);e,c,a=corrige(d,vm,20,(lambda c:(abs(c[:,0])>.6)&(c[:,2]<.28)&(c[:,1]>-.6)&(c[:,1]<1.15)) if v=='bmw' and n=='paint' else None)   # bas de caisse BMW : normales source meilleures
        print(f'{v} {g} {n}: devie {mes(d):.0%} -> {mes(e):.0%} | coupes voulues {c} faites {a} | sommets {len(d["pos"])} -> {len(e["pos"])} limite {lim}',flush=True)
        if ec:np.savez(f,**e)
