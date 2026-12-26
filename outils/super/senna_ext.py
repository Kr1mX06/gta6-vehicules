"""blender -b --factory-startup --disable-autoexec -P senna_ext.py -- <voiture> : (Senna) pieces exterieures rangees en plastique interieur ou noir mat -> noir brillant de la peinture ;
version moyenne distance : normales reprises de la version proche. Part toujours de <groupes>/avant_ext. A refaire apres lot.sh, PUIS repare_relief.py (relief cuir uv1/tan de l interieur)."""
import sys,glob,os,shutil,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
v=sys.argv[sys.argv.index('--')+1];LIM={'groups':{'paint':(31023,41162),'paintdoor':(8026,11525),'trim_b':(30377,29015)},'groups_mid':{'paint':(20438,23084),'paintdoor':(5233,6854),'trim_b':(22853,18849)}}
NOMS=('paint','paintdoor','trim_a','trim_b','trimdoor','hab_a','hab_b','glass')
def charge(g):
    s=f'{v}/{g}/';b=s+'avant_ext/'
    if not os.path.isdir(b):
        os.makedirs(b);[shutil.copy2(s+n+'.npz',b+n+'.npz') for n in NOMS]
    r={}
    for n in NOMS:
        d=dict(np.load(b+n+'.npz'));I=d['idx'].astype(int);r[n]=dict(P=d['pos'][I].astype(float),N=d['nrm'][I].astype(float),U=d['uv'][I].astype(float),K=d['tags'].astype(str)[d['tag'][I[:,0]]].astype('U60'));assert (d['tag'][I]==d['tag'][I[:,:1]]).all()
    return r
def ecrit(g,n,q):
    tags,t=np.unique(q['K'],return_inverse=True);t=t.ravel();M=np.c_[q['P'].reshape(-1,3).round(6),(q['N']/np.maximum(np.linalg.norm(q['N'],axis=2,keepdims=True),1e-9)).reshape(-1,3).round(2),q['U'].reshape(-1,2).round(5),np.repeat(t,3)]
    _,i,k=np.unique(M,axis=0,return_index=True,return_inverse=True);nn=q['N'].reshape(-1,3)[i];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);k=k.reshape(-1,3)
    o=dict(np.load(f'{v}/{g}/avant_ext/{n}.npz'));L=LIM[g].get(n);print(f'  {g} {n} {len(o["pos"])}/{len(o["idx"])} -> {len(i)}/{len(k)}',L or '')
    if L:assert len(i)<=L[0] and len(k)<=L[1],'TROP'
    np.savez(f'{v}/{g}/{n}.npz',pos=q['P'].reshape(-1,3)[i].astype(o['pos'].dtype),nrm=nn.astype(o['nrm'].dtype),uv=q['U'].reshape(-1,2)[i].astype(o['uv'].dtype),idx=k.astype(o['idx'].dtype),tag=np.repeat(t,3)[i].astype(o['tag'].dtype),tags=tags)
def nface(T,N):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-15;return n*np.where((n*N.mean(1)).sum(1)<0,-1,1)[:,None],A/2
def arbre(T):return BVHTree.FromPolygons([tuple(x) for x in T.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(T))])
def dehors(r,n,s):
    """part de chaque triangle qui voit le ciel, au-dessus de sa face"""
    T=np.concatenate([r[m]['P'] for m in r]);B=arbre(T);F,_=nface(r[n]['P'][s],r[n]['N'][s]);C=r[n]['P'][s].mean(1);o=np.zeros(len(s))
    for D in((0,0,1),(.7,0,.7),(-.7,0,.7),(0,.7,.7),(0,-.7,.7),(.9,0,.3),(-.9,0,.3)):
        D=Vector(D).normalized()
        for i in range(len(s)):
            if Vector(F[i]).dot(D)>.1 and B.ray_cast(Vector(C[i])+Vector(F[i])*.002,D,6)[0] is None:o[i]+=1
    return o>0
def deplace(r,a,b,s,tag):
    q=r[a];m=np.zeros(len(q['P']),bool);m[s]=True;t=np.array(tag if not isinstance(tag,str) else [tag]*len(s)).astype('U60')
    w=r[b];uv=w['U'][np.char.startswith(w['K'],'black')];uv=uv.reshape(-1,2).mean(0) if len(uv) else UV
    for k,x in(('P',q['P'][s]),('N',q['N'][s]),('U',np.broadcast_to(uv,(len(s),3,2)).copy()),('K',t)):w[k]=np.concatenate([w[k],x])
    r[a]={k:x[~m] for k,x in q.items()}
R={g:charge(g) for g in LIM};w=R['groups']['paint'];u=w['U'][np.char.startswith(w['K'],'black')].reshape(-1,2);UV=u.mean(0);print('uv noir peinture',u.min(0),u.max(0))
for g,r in R.items():
    print('==',g)
    for a in('hab_b','trim_a','hab_a'):
        q=r[a];c=q['P'].mean(1);F,_=nface(q['P'],q['N']);e=np.char.startswith(q['K'],'ecran')
        s=np.flatnonzero(e&(c[:,2]>.55)&(c[:,1]<.95)&(c[:,1]>-.8)&(F[:,2]>-.2));s=s[dehors(r,a,s)];k=np.char.partition(q['K'][s],'@b.')[:,2]
        print('  ',a,{str(o):int((k==o).sum()) for o in np.unique(k)})
        # une passe par os, indices recalcules
        T={'interior':('paint','black@b.bodyshell'),'doorcard_dside_f':('paintdoor','black@b.door_dside_f'),'doorcard_pside_f':('paintdoor','black@b.door_pside_f')}
        for b in('paint','paintdoor'):
            y=np.array([T.get(z,('',''))[0]==b for z in k],bool)
            if y.any():
                w=r[b];uv=UV;w_=dict(P=q['P'][s[y]],N=q['N'][s[y]],U=np.broadcast_to(uv,(y.sum(),3,2)).copy(),K=np.array([T[z][1] for z in k[y]]).astype('U60'));r[b]={m:np.concatenate([w[m],w_[m]]) for m in w}
        m=np.ones(len(q['P']),bool);m[s[np.isin(k,list(T))]]=False;r[a]={z:x[m] for z,x in q.items()}
    q=r['trim_b'];c=q['P'].mean(1);F,_=nface(q['P'],q['N']);s=np.flatnonzero((q['K']=='black@b.bodyshell')&(abs(q['P'][...,0]).max(1)<.17)&(c[:,1]>.8)&(c[:,1]<1.95)&(c[:,2]>.15)&(F[:,2]>.15));s=s[dehors(r,'trim_b',s)];print('   arete capot',len(s),'tri');deplace(r,'trim_b','paint',s,'black@b.bodyshell')
H=R['groups'];m=R['groups_mid'];T=np.concatenate([H[n]['P'] for n in NOMS if n!='glass']);N=np.concatenate([H[n]['N'] for n in NOMS if n!='glass']);F,_=nface(T,N);B=arbre(T);Q=np.concatenate([np.full(len(H[n]['P']),n=='paint') &np.char.startswith(H[n]['K'],'black') for n in NOMS if n!='glass'])
# moyenne distance : noir mat qui est noir brillant de pres
q=m['trim_b'];c=q['P'].mean(1);G,A=nface(q['P'],q['N']);s=[]
for i in np.flatnonzero(q['K']=='black@b.bodyshell'):
    h=[x for x in B.find_nearest_range(Vector(c[i]),.02) if F[x[2]]@G[i]>.6]
    if h and Q[min(h,key=lambda x:x[3])[2]]:s.append(i)
s=np.array(s,int);s=s[dehors(m,'trim_b',s)];s=s[np.argsort(-A[s])];pl=LIM['groups_mid']['paint'][1]-len(m['paint']['P']);print('moyen : mat a rendre brillant',len(s),'tri %.2f m2, place %d'%(A[s].sum(),pl));s=s[:pl];print('  pris %.2f m2'%A[s].sum());deplace(m,'trim_b','paint',s,'black@b.bodyshell')
# normales de la version proche
for n in('paint','paintdoor','trim_b'):
    q=m[n];G,A=nface(q['P'],q['N']);C=q['P'].mean(1);X=q['N'].copy();f=0
    for i in range(len(q['P'])):
        for j in range(3):
            p=q['P'][i,j]*.97+C[i]*.03;h=[x for x in B.find_nearest_range(Vector(p),.02) if F[x[2]]@G[i]>.5]
            if not h:f+=1;continue
            x=min(h,key=lambda x:x[3]);a,b,e=T[x[2]];y=np.array(x[0]);d=np.linalg.lstsq(np.c_[b-a,e-a],y-a,rcond=None)[0].clip(0,1);z=N[x[2]][0]*(1-d.sum())+N[x[2]][1]*d[0]+N[x[2]][2]*d[1];l=np.linalg.norm(z)
            if l>.1 and z@G[i]/l>.2:X[i,j]=z/l
    k=np.unique(np.c_[q['P'].reshape(-1,3).round(6),q['N'].reshape(-1,3).round(3),np.repeat(np.unique(q['K'],return_inverse=True)[1].ravel(),3)],axis=0,return_inverse=True)[1].ravel();x=X.reshape(-1,3);S=np.zeros((k.max()+1,3));np.add.at(S,k,x*np.repeat(A,3)[:,None]);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-12
    l=(S[k]*x).sum(1)>.8;x[l]=S[k][l];print('   coins gardes nets',(~l).sum());q['N']=x.reshape(-1,3,3);print('normales',n,len(X)*3,'sans modele',f)
for g,r in R.items():
    for n in NOMS:
        if n!='glass':ecrit(g,n,r[n])
