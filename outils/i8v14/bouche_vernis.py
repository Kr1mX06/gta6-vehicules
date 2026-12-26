"""bouche_vernis.py <groups|groups_mid> [ecrit] : BMW, noir du dessus (toit, lunette, coffre) visible dehors mais sans couche brillante → ajoute (+1,5 mm, +2,5 mm si noir perce). Rejouable : part de glass.npz.avant_bouche. Apres toit_lamelles.py / bande.py."""
import numpy as np,sys,os,shutil
ec=sys.argv[-1]=='ecrit'
def touche(O,D,T,lo,hi,c=.08):
    """rayon O+D t rencontre un triangle entre lo et hi ? Triangles voisins seulement (case c en xy) : rayons courts ou verticaux"""
    R=np.zeros(len(O),bool);C=np.floor(O[:,:2]/c).astype(int);m,M=T[...,:2].min(1),T[...,:2].max(1);_,r=np.unique(C,axis=0,return_inverse=True);r=r.ravel();o_=np.argsort(r,kind='stable')
    for j in np.split(o_,np.flatnonzero(np.diff(r[o_]))+1):
        h=C[j[0]]*c;t_=T[(m<=h+c+.01).all(1)&(M>=h-.01).all(1)]
        if not len(t_):continue
        a=t_[:,0];e1=t_[:,1]-a;e2=t_[:,2]-a;o=O[j][:,None];d=D[j][:,None];p=np.cross(d,e2[None]);de=(e1*p).sum(2);de=np.where(abs(de)<1e-13,1e-13,de);s=o-a;u=(s*p).sum(2)/de;q=np.cross(s,e1[None]);w=(d*q).sum(2)/de;t=(e2*q).sum(2)/de;R[j]=((u>=-1e-4)&(w>=-1e-4)&(u+w<=1.0001)&(t>lo)&(t<hi)).any(1)
    return R
for g,mv,mt in(('groups',3049,3404),('groups_mid',2087,2382)):
    if g not in sys.argv:continue
    W=f'game/custom/i8v11/{g}/' if os.path.isdir('game/custom') else f'i8v11/{g}/';f=W+'glass.npz'
    if ec and not os.path.exists(f+'.avant_bouche'):shutil.copy2(f,f+'.avant_bouche')
    S={n:dict(np.load(open(W+n+'.npz','rb'))) for n in('paint','trim_a','trim_b')};v=dict(np.load(open(f+'.avant_bouche' if os.path.exists(f+'.avant_bouche') else f,'rb')))
    b=S['trim_b'];I=b['idx'].astype(int);P=b['pos'][I].astype(float);N=b['nrm'][I].astype(float);N/=np.linalg.norm(N,axis=2)[...,None]+1e-9;q=P.mean(1);T=np.array([str(t) for t in b['tags']])[b['tag'][I[:,0]]];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-12;n*=np.sign((n*N.mean(1)).sum(1))[:,None]
    k=np.flatnonzero((T=='black@b.bodyshell')&(n[:,2]>.2)&(q[:,2]>.55)&(q[:,1]<.5)&(A>2e-6));z=lambda t:t[(t[...,2].max(1)>.5)&(t[...,1].min(1)<.6)]
    B=np.array([[1/3]*3,[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]]);O=np.einsum('sk,tkc->tsc',B,P[k]).reshape(-1,3);D=np.repeat(n[k],4,0)
    VT=z(v['pos'][v['idx'].astype(int)].astype(float));X=np.concatenate([z(d['pos'][d['idx'].astype(int)].astype(float)) for d in S.values()])
    laque=touche(O,D,VT,-.0003,.006).reshape(-1,4);cache=np.zeros(laque.shape,bool)
    u_=(D*0+[0,0,1.]);cache|=(touche(O+D*.002,u_,X,.002,1.5)|touche(O+D*.002,u_,VT,.006,1.5)).reshape(-1,4)
    vis=~cache;nu=vis&~laque;L=k[nu.any(1)];ar=(A[k,None]*nu/4).sum();av=(A[k,None]*vis/4).sum()
    print(g,'noir visible %.0f cm2, sans laque %.0f cm2'%(av*1e4,ar*1e4),len(L),'tri');w=nu.sum(1)*A[k];j=np.argsort(-w)[:8];print('   gros',[(q[k[i]].round(2).tolist(),round(w[i]/4*1e4,1)) for i in j])
    L=k[np.argsort(-w)];L=L[:int((w>4e-6).sum())];h=.0015
    while 1:
        x=np.c_[(P[L]+N[L]*h).reshape(-1,3),N[L].reshape(-1,3)];_,i,r=np.unique(x.round(4),axis=0,return_index=True,return_inverse=True)
        if len(v['pos'])+len(i)<=mv and len(v['idx'])+len(L)<=mt:break
        L=L[:-5]
    r=r.ravel();o=len(v['pos']);c=[str(t) for t in v['tags']].index('glass@b.bodyshell')
    for y,e in dict(pos=x[i,:3],nrm=x[i,3:],uv=np.zeros((len(i),2)),tag=np.full(len(i),c)).items():v[y]=np.r_[v[y],e.astype(v[y].dtype)]
    v['idx']=np.r_[v['idx'],(r.reshape(-1,3)+o).astype(v['idx'].dtype)];V2=z(v['pos'][v['idx'].astype(int)].astype(float));l2=touche(O,D,V2,-.0003,.006).reshape(-1,4)
    print('   ajoute',len(L),'tri',len(i),'sommets → verre',len(v['pos']),len(v['idx']),'max',mv,mt,'| reste sans laque %.1f cm2'%((A[k,None]*(vis&~l2)/4).sum()*1e4))
    if ec:
        J=v['idx'].astype(int);s=((v['pos'][J].mean(1)-v['pos'].min(0))/.12).astype(int);v['idx']=v['idx'][np.lexsort((s[:,2],s[:,0],s[:,1],v['tag'][J[:,0]]))];np.savez(f,**v)
    np.savez(f'super/tmp_nu_{g}.npz' if not os.path.isdir('game/custom') else f'game/custom/super/tmp_nu_{g}.npz',P=P[k],nu=nu,vis=vis,ap=vis&~l2)
