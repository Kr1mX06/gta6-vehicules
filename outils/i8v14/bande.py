"""bande.py [ecrit] : complete la couche brillante (+1,5 mm) sur bande noire toit/pare-brise BMW : triangles oublies = taches claires en jeu."""
import numpy as np,sys,os,shutil;sys.path.insert(0,'tools/research');import vehfmt as V
for g,h,slot in(('groups','62367f8c81abab61',10),('groups_mid','8301db4a578f18c5',11)):
    W=f'game/custom/i8v11/{g}/'
    if not os.path.exists(W+'glass_avant_bande.npz'):shutil.copy2(W+'glass.npz',W+'glass_avant_bande.npz')
    d=np.load(W+'trim_b.npz');I=d['idx'].astype(int);P=d['pos'][I].astype(float);N=d['nrm'][I].astype(float);N/=np.linalg.norm(N,axis=2)[...,None];c=P.mean(1);n=N.mean(1)
    G=dict(np.load(W+'glass_avant_bande.npz'));J=G['idx'].astype(int);QP=G['pos'][J].astype(float);k=[str(x) for x in G['tags']].index('glass@b.bodyshell')
    z=np.flatnonzero((c[:,1]>.1)&(c[:,1]<.45)&(c[:,2]>.8)&(n[:,2]>.5)&(abs(c[:,0])<.62))
    # couvert = une couche verre passe a moins de 4 mm au-dessus du centre
    e1,e2=QP[:,1]-QP[:,0],QP[:,2]-QP[:,0];L=[]
    for t in z:
        v=n[t]/np.linalg.norm(n[t]);p=np.cross(v,e2);a=(e1*p).sum(1);a[abs(a)<1e-12]=1e-12;s=c[t]-v*.0005-QP[:,0];u=(s*p).sum(1)/a;q=np.cross(s,e1);w=(q@v)/a;r=(e2*q).sum(1)/a
        if not((u>-1e-3)&(w>-1e-3)&(u+w<1.001)&(r>0)&(r<.0045)).any():L.append(t)
    L=np.array(L,int);A=np.linalg.norm(np.cross(P[L,1]-P[L,0],P[L,2]-P[L,0]),axis=1)/2
    q=np.c_[(P[L]+N[L]*.0015).reshape(-1,3),N[L].reshape(-1,3)];_,i,r=np.unique(q.round(4),axis=0,return_index=True,return_inverse=True);r=r.ravel()
    D=V.load('game/donor/vehicles_cars_sport/raw_hash_'+h);F=V.load('game/custom/i8v13/relu/hash_'+h);gl=[x for x in D.models[0].geometries if x.shader_hash not in(0x4aa38282,)]
    f=[x for x in F.models[0].geometries if x.count==len(G['pos'])]
    for x in f:
        o=D.models[0].geometries[x.index];print(g,'verre 0.%d place som %d octets %d | utilise %d %d (%d tri)'%(x.index,o.count,len(o.index_data),x.count,len(x.index_data),len(J)))
    print(g,'bande',len(z),'oublies',len(L),'aire cm2 %.0f'%(1e4*A.sum()),'sommets +',len(i),A.round(5).tolist()[:40])
    if g=='groups' and sys.argv[1:]==['ecrit']:
        cq=QP.mean(1);an=(abs(cq[:,0])<.06)&(cq[:,1]>-.95)&(cq[:,1]<-.68)&(cq[:,2]>.905)&(np.array([str(x) for x in G['tags']])[G['tag'][J[:,0]]]=='glass@b.bodyshell')&(QP[...,2].max(1)>.915);print('antenne retires',int(an.sum()))
        L=L[np.argsort(-A)][:int(an.sum())+14];q=np.c_[(P[L]+N[L]*.0015).reshape(-1,3),N[L].reshape(-1,3)];_,i,r=np.unique(q.round(4),axis=0,return_index=True,return_inverse=True);r=r.ravel()
        X=G['idx'][~an];uu,iv=np.unique(X,return_inverse=True)
        for kk in('pos','nrm','uv','tag'):G[kk]=G[kk][uu]
        G['idx']=iv.reshape(-1,3).astype(X.dtype)
        b=len(G['pos']);G['pos']=np.r_[G['pos'],q[i,:3].astype('f4')];G['nrm']=np.r_[G['nrm'],q[i,3:].astype('f4')];G['uv']=np.r_[G['uv'],np.zeros((len(i),2),'f4')];G['tag']=np.r_[G['tag'],np.full(len(i),k,G['tag'].dtype)];G['idx']=np.r_[G['idx'],(r.reshape(-1,3)+b).astype(G['idx'].dtype)];np.savez(W+'glass.npz',**G);print('ECRIT',len(L),'tri ; total som/tri',len(G['pos']),len(G['idx']))
