"""capot_net.py <voiture> <groups|groups_mid> <tri envers max> [ecrit] : capots (bonnet/boot). (1) petits morceaux parasites (moteur, cadre) attrapes par la decoupe → rendus a la caisse, memes places donc meme aspect ferme ; (2) envers noir des lamelles et du cadre, invisible de dessus. Rejouable : part de *.avant_capot. A refaire apres lot.sh."""
import sys,os,shutil;import capot_ctrl as K,numpy as np
v,g,cap=sys.argv[1],sys.argv[2],int(sys.argv[3]);W=f'{v}/{g}/';ec=sys.argv[-1]=='ecrit';D={}
for n in('paint','trim_a','trim_b','glass'):
    f=W+n+'.npz'
    if ec and not os.path.exists(f+'.avant_capot'):shutil.copy2(f,f+'.avant_capot')
    f=f+'.avant_capot' if os.path.exists(f+'.avant_capot') else f
    with open(f,'rb') as h:D[n]=dict(np.load(h))
    D[n]['tags']=np.array([str(t) for t in D[n]['tags']])
def tri(n):d=D[n];I=d['idx'].astype(int);return I,d['pos'][I].astype(float),d['tags'][d['tag'][I[:,0]]]
def num(n,t):
    d=D[n]
    if t not in list(d['tags']):d['tags']=np.r_[d['tags'],[t]]
    return list(d['tags']).index(t)
FIN={'furia':('trim_b','glass'),'italirsx':('paint',)}.get(v)   # capots coupes triangle par triangle : pieces qui font la tole
aire=lambda q:np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
for o in('bonnet_mesh','boot_mesh'):
    ref=[]
    for n in('paint','glass'):
        I,P,N=tri(n);s=np.array([x.endswith('@b.'+o) for x in N])
        if s.any():
            P=P[s];L,_=K.iles(P);ref+=[P[L==k] for k in np.unique(L) if aire(P[L==k]).sum()>.03]
    if FIN and o=='bonnet_mesh':
        ref=[]
        for n in FIN:
            I,P,N=tri(n);P=P[[x.endswith('@b.'+o) for x in N]];L,_=K.iles(P);ref.append(P[L==max(np.unique(L),key=lambda k:aire(P[L==k]).sum())])
        I,P,N=tri('trim_b');a=np.array([x=='accent@b.'+o for x in N])
        if a.any():ref.append(P[a])   # entrees d'air du capot
        t=K.cKDTree(K.pts(np.concatenate(ref),14))
        for n in('trim_a','trim_b','paint','glass'):
            I,P,N=tri(n);s=np.flatnonzero([x.endswith('@b.'+o) for x in N])
            if not len(s):continue
            q=np.concatenate([P[s],P[s].mean(1,keepdims=True)],1);dd=t.query(q.reshape(-1,3))[0].reshape(-1,4).max(1)
            c=np.cross(P[s][:,1]-P[s][:,0],P[s][:,2]-P[s][:,0]);dd[(n=='glass')&(abs(c[:,1])>.9*np.linalg.norm(c,axis=1))&(P[s][...,1].mean(1)>-.55)]=1   # lunette arriere
            j=s[dd>.045];d=D[n]
            if not len(j):continue
            u,r=np.unique(I[j],return_inverse=True);z=len(d['pos'])   # sommets partages avec le capot : copies
            for x in d:
                if x not in('idx','tags'):d[x]=np.r_[d[x],d[x][u]]
            for k in np.unique(d['tag'][z:]):
                y=str(d['tags'][k]);l=num(n,y.split('@')[0]+'@b.bodyshell');m=d['tag'][z:]==k;d['tag'][z:][m]=l
            I[j]=r.reshape(-1,3)+z;w,r=np.unique(I,return_inverse=True)
            for x in d:
                if x not in('idx','tags'):d[x]=d[x][w]
            d['idx']=r.reshape(-1,3).astype(d['idx'].dtype);print(v,g,o,n,'loin de la tole, rendus caisse',len(j),'tri, restent',len(s)-len(j))
    if not ref:continue
    t=K.cKDTree(K.pts(np.concatenate(ref),14))
    for n in('trim_a','trim_b','paint'):
        I,P,N=tri(n);s=np.flatnonzero([x.endswith('@b.'+o) for x in N])
        if not len(s):continue
        L,_=K.iles(P[s]);b=0;nb=0;mi=[]
        for k in np.unique(L):
            j=s[L==k];q=P[j];A=aire(q).sum()
            if A>.05:continue
            d=t.query(K.pts(q,6))[0]
            if d.mean()>.02 or d.max()>.035:
                if A<5e-4:mi+=list(j);continue   # miette < 5 cm2
                for x in np.unique(I[j]):
                    y=str(D[n]['tags'][D[n]['tag'][x]]);D[n]['tag'][x]=num(n,y.split('@')[0]+'@b.bodyshell')
                b+=len(j);nb+=1
        if mi:
            I2=np.delete(I,mi,0);u,r=np.unique(I2,return_inverse=True)
            for x in D[n]:
                if x not in('idx','tags'):D[n][x]=D[n][x][u]
            D[n]['idx']=r.reshape(-1,3).astype(D[n]['idx'].dtype)
        print(v,g,o,n,'rendus caisse',b,'tri',nb,'morceaux, miettes otees',len(mi),'tri, restent',len(s)-b-len(mi))
    if o=='boot_mesh':continue   # coffre avant : doublure deja entiere
    # envers : lamelles (verre) + faces noires tournees vers le haut
    Ig,Pg,Ng=tri('glass');Ib,Pb,Nb=tri('trim_b');Ip,Pp,Np=tri('paint');X=[]
    for I,P,N,n in((Ig,Pg,Ng,'glass'),(Ib,Pb,Nb,'trim_b'))+(((Ip,Pp,Np,'paint'),) if v=='italirsx' else ()):
        s=np.array([x.endswith('@b.'+o) for x in N])
        if not s.any():continue
        c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(c,axis=1)+1e-12;s&=(c[:,2]/a>.35)&(a>(2e-6 if n=='paint' else 2e-4))
        X+=[(a[i],n,i) for i in np.flatnonzero(s)]
    X.sort(key=lambda r:-r[0]-(r[1]=='paint'));X=X[:cap];d=D['trim_b']
    if X:
        lab='black@b.'+o;l=num('trim_b',lab)
        for n in('glass','trim_b','paint'):
            i=np.array([r[2] for r in X if r[1]==n],int)
            if not len(i):continue
            e=D[n];u,r=np.unique(e['idx'].astype(int)[i],return_inverse=True);nn=e['nrm'][u].astype(float);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;z=len(d['pos'])
            p=e['pos'][u]-nn*.002;U=np.zeros((len(u),2),d['uv'].dtype);dd=dict(pos=p,nrm=-nn,uv=U,tag=np.full(len(u),l))
            for k,x in dd.items():d[k]=np.r_[d[k],x.astype(d[k].dtype)]
            d['idx']=np.r_[d['idx'],(r.reshape(-1,3)[:,::-1]+z).astype(d['idx'].dtype)]
    print(v,g,o,'envers',len(X),'tri ; trim_b',len(d['idx']),'tri',len(d['pos']),'sommets')
for n,d in D.items():
    print('  total',n,len(d['pos']),'sommets',len(d['idx']),'tri')
    d['idx']=d['idx'][np.argsort(d['tag'][d['idx'][:,0].astype(int)],kind='stable')]
    if ec:np.savez(W+n+'.npz',**d)
    else:os.makedirs(f'{v}/essai_{g}',exist_ok=True);np.savez(f'{v}/essai_{g}/{n}.npz',**d)
