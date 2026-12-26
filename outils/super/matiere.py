"""matiere.py <reglages.json> <groupe entree> <groupe sortie> <place sommets trim_a> : matieres d'origine de l'habitacle par triangle,
grain (projection boite 0,165/m), volant sur son os (incline comme l'os), glaces de retro, ecussons sur leur os."""
import sys,json,shutil,os,numpy as np
J=json.load(open(sys.argv[1]));A,B=sys.argv[2:4];CAP=int(sys.argv[4]);shutil.rmtree(B,ignore_errors=True);shutil.copytree(A,B)
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def ilots(d):
    _,w=np.unique(d['pos'].round(4),axis=0,return_inverse=True);w=w.ravel();r=np.arange(w.max()+1);e=w[d['idx'].astype(int)]
    while 1:
        m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,k],m) for k in range(3)];n=n[n]
        if (n==r).all():return r[w]
        r=n
def ouvre(n):
    d=dict(np.load(f'{B}/{n}.npz'));I=d['idx'].astype(int);P=d['pos'].astype(float);d['tags']=np.char.replace(d['tags'].astype(str),'@b.Interior','@b.interior');M=d['tags'].astype(str)[d['tag'][I[:,0]]].astype(object)
    c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);return d,I,P,nz(d['nrm'].astype(float)),M,nz(c),np.linalg.norm(c,axis=1)/2
def retag(d,M):
    g,mi=np.unique(M.astype(str),return_inverse=True);I=d['idx'].astype(int);key,inv=np.unique(np.c_[I.ravel(),np.repeat(mi,3)],axis=0,return_inverse=True)
    for k in d:
        if k in('pos','nrm','uv'):d[k]=d[k][key[:,0]]
    d.update(tag=key[:,1].astype('u1'),tags=g,idx=inv.reshape(-1,3).astype('u4'))
def grain(P,n):
    ax=np.abs(n).argmax(-1);U=np.array([1,0,0])[ax];V=np.array([2,2,1])[ax];i=np.arange(len(P));uv=.165*np.stack([P[i,U],P[i,V]],1);e=np.eye(3)
    t=nz(e[U]-n*(e[U]*n).sum(1,keepdims=True));s=np.sign((np.cross(n,t)*e[V]).sum(1));s[s==0]=1;return uv,np.c_[t,s]
def eclate(d,I,P,N,m,M,aire0,cap,garde):
    """sommets separes par matiere et axe de projection ; au-dela de la place, un sommet garde son axe principal. garde = triangles sans grain"""
    g,mi=np.unique(M.astype(str),return_inverse=True);_,w=np.unique(P.round(4),axis=0,return_inverse=True);w=w.ravel()[I];W3=abs(m)*(aire0[:,None]+1e-7)
    cs=abs(m)/(abs(m).sum(1,keepdims=True)+1e-9);a=cs.copy()
    for _ in range(12):
        b=sum(np.stack([np.bincount(w[:,j],a[:,c],w.max()+1) for c in range(3)],1)[w[:,k]] for j in range(3) for k in range(3));b/=b.sum(1,keepdims=True)+1e-9;a=.3*cs+.7*b
    a[abs(m)<.35]=0;ax=a.argmax(1);ax[garde]=0
    aire=np.repeat(W3.sum(1),3);vm,vi=np.unique(np.c_[I.ravel(),np.repeat(mi,3)],axis=0,return_inverse=True);vi=vi.ravel();A3=np.stack([np.bincount(vi,aire*(np.repeat(ax,3)==c),len(vm)) for c in range(3)],1)
    na=(A3>0).sum(1);o=np.argsort(A3.sum(1)-A3.max(1));ex=int(na.sum())-cap;colle=np.zeros(len(vm),bool)
    if ex>0:l=o[na[o]>1];c=np.cumsum(na[l]-1);assert c[-1]>=ex,(len(vm),cap);colle[l[:np.searchsorted(c,ex)+1]]=True
    X=np.where(colle[vi],A3.argmax(1)[vi],np.repeat(ax,3));u,inv=np.unique(np.c_[I.ravel(),np.repeat(mi,3),X],axis=0,return_inverse=True);assert len(u)<=cap
    X=X.reshape(-1,3);T=W3.sum(1);h=~garde;print('  grain: sommets',len(u),'/',cap,'couture %.1f%%'%(100*T[h&(X!=X[:,:1]).any(1)].sum()/T[h].sum()),'etire %.1f%%'%(100*T[h&(np.take_along_axis(abs(m),X[:,:1],1)[:,0]<.3)].sum()/T[h].sum()))
    o=u[:,0];uv1,tan=grain(P[o],np.eye(3)[u[:,2]]);n=N[o];tan[:,:3]=nz(tan[:,:3]-n*(tan[:,:3]*n).sum(1,keepdims=True));s=np.zeros(len(u),bool);s[inv.ravel()[np.repeat(garde,3)]]=True;uv1[s]=np.nan;tan[s]=np.nan
    d.update(pos=P[o].astype('f4'),nrm=n.astype('f4'),uv=d['uv'][o].astype('f4'),uv1=uv1.astype('f4'),tan=tan.astype('f4'),tag=u[:,1].astype('u1'),tags=g,idx=inv.reshape(-1,3).astype('u4'))
def plat(P,I,s,m,ar,c=.985,e=.004):
    """plus grande face plane tournee vers l'arriere parmi s"""
    q=P[I].mean(1);best=(0,None)
    for j in np.nonzero(s&(m[:,1]<-.75))[0]:
        z=s&(m@m[j]>c)&(abs((q-q[j])@m[j])<e)
        if ar[z].sum()>best[0]:best=(ar[z].sum(),z)
    return best
# --- volant : centre et axe pris sur l'ecusson
C=np.array(J['volant_centre']);b,I,P,N,M,m,ar=ouvre('badge');q=P[I].mean(1);v=(abs(q-C)<.06).all(1)
if 'volant_normale' in J:v[:]=False;AX=nz(np.array(J['volant_normale'],float));np.save(f'{B}/centre_volant.npy',C)   # volant sans ecusson : centre et axe mesures sur jante
else:C=(P[I[v]].reshape(-1,3).min(0)+P[I[v]].reshape(-1,3).max(0))/2;AX=nz(N[I[v]].reshape(-1,3).mean(0));AX=nz(AX*[0,1,1])
if 'volant_axe' in J:j_=np.array(J['volant_axe']);C=j_+((C-j_)@AX)*AX;np.save(f'{B}/axe_volant.npy',C)   # ecusson pas au milieu du volant
t_=np.load(f'{A}/trim_a.npz');p_=t_['pos'].astype(float);e_=(p_-C)@AX;r_=np.linalg.norm(p_-C-e_[:,None]*AX,axis=1);p_=p_[(r_>.155)&(r_<.195)&(abs(e_+.02)<.05)]   # jante du volant : son plan donne l'axe
w_=np.linalg.svd(p_-p_.mean(0),full_matrices=False)[2][2];w_*=np.sign(w_@AX);print('axe ecusson %.1f, axe jante %.1f degres'%tuple(np.degrees(np.arctan2(x[2],-x[1])) for x in(AX,w_)),len(p_),'centre jante',p_.mean(0).round(3));AX=nz(w_*[0,1,1])
os_=np.radians(J['volant_angle_os']);a=np.arctan2(AX[2],-AX[1])-os_;R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);
if abs((R@AX)@[0,-np.cos(os_),np.sin(os_)]-1)>1e-6:R=R.T
assert abs((R@AX)@[0,-np.cos(os_),np.sin(os_)]-1)<1e-6;print('volant centre',C.round(4),'tourne de %.1f degres'%np.degrees(a))
def tourne(P,N,s):P[s]=(P[s]-C)@R.T+C;N[s]=N[s]@R.T
hab=(abs(q[:,0])<.7)&(abs(q[:,1]-.6)<.4);M[:]='badge@b.bodyshell';M[hab]='badge@b.interior';M[(abs(q[:,0])<.1)&(q[:,1]>1.8)]='badge@b.'+(J.get('capot','boot_mesh') or 'bodyshell');M[v]='badge@b.steeringwheel'
s=np.unique(I[v]);P[s]+=AX*.002;tourne(P,N,s);b.update(pos=P.astype('f4'),nrm=N.astype('f4'));retag(b,M);np.savez(f'{B}/badge.npz',**b);print('ecussons',{t:int((M==t).sum()) for t in np.unique(M)})
# --- habitacle
d,I,P,N,M,m,ar=ouvre('trim_a');q=P[I].mean(1);k=ilots(d);src=np.array([x.split('@')[0] for x in M]);src=np.where(src=='noir',J.get('noir','noir'),src).astype('U12');bo=np.array([x.split('@')[1] for x in M]).astype(object);hab=np.isin(bo.astype(str),['b.interior','b.doorcard_dside_f','b.doorcard_pside_f','b.doorcard_dside_r','b.doorcard_pside_r'])&~np.isin(src,['black','accent'])
lo=np.full((k.max()+1,3),9.);hi=-lo;np.minimum.at(lo,k,P);np.maximum.at(hi,k,P);h=(P-C)@AX;r=np.linalg.norm(P-C-h[:,None]*AX,axis=1);rx=np.zeros(k.max()+1);np.maximum.at(rx,k,r);hx=np.full(k.max()+1,-9.);np.maximum.at(hx,k,h);hn=-hx*0+9;np.minimum.at(hn,k,h)
vol=(rx<J.get('volant_r',.2))&(hx>-.06)&(hn>-J.get('volant_fond',.135))&(hx<.2);kt=k[I[:,0]];vt=vol[kt]&hab;bo[vt]='b.steeringwheel'
Z=J['sieges'];ax=np.minimum(abs(lo[:,0]),abs(hi[:,0]));bx=np.maximum(abs(lo[:,0]),abs(hi[:,0]));se=((lo[:,0]*hi[:,0]>0)&(ax>Z['x'][0])&(bx<Z['x'][1])&(lo[:,1]>Z['y'][0])&(hi[:,1]<Z['y'][1])&(lo[:,2]>Z['z'][0])&(hi[:,2]<Z['z'][1]))[kt]&hab&~vt&~np.char.startswith(bo.astype(str),'b.doorcard')
F=np.full(len(I),'',object);F[hab]='planche';porte=np.char.startswith(bo.astype(str),'b.doorcard');F[porte]='garniture'
F[hab&~porte&((q[:,2]>J['plafond_z'])|((q[:,2]>J['montant'][0])&(abs(q[:,0])>J['montant'][1])))]='plafond';F[hab&~porte&(q[:,2]<J['sol_z'])&(abs(m[:,2])>.5)]='sol'
F[hab&np.isin(src,['noir','carbone'])]='ecran';F[hab&(src=='metal')]='metal';F[hab&np.isin(src,['tissu','ceinture'])&~porte]='siege2'
F[se]='siege';F[se&np.isin(src,['tissu','ceinture'])]='siege2';F[se&np.isin(src,['noir','carbone'])]='ecran'
rt=np.linalg.norm(q-C-((q-C)@AX)[:,None]*AX,axis=1);u=vt&np.isin(src,['cuir','tissu']);F[u]=np.where(rt[u]>.135,'volant','coussin')
z=J['retro_int'];s=hab&(q>z[0]).all(1)&(q<z[1]).all(1);a_,g=plat(P,I,s,m,ar)
if g is not None and a_>.004:F[g]='retro';print('retro interieur',int(g.sum()),'tri aire',round(a_,4))
else:print('!! retro interieur non trouve',a_)
F[~hab]=src[~hab];M=np.array([x+'@'+y for x,y in zip(F,bo)],object);tourne(P,N,np.unique(I[vt]));m=nz(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]))
eclate(d,I,P,N,m,M,ar,CAP,~hab);np.savez(f'{B}/trim_a.npz',**d);print({t:int((M==t).sum()) for t in np.unique(M.astype(str))})
# --- glaces exterieures
d,I,P,N,M,m,ar=ouvre('trimdoor')
for c in 'lr':
    a_,g=plat(P,I,M==f'black@b.mirror_{c}',m,ar);print('miroir',c,int(g.sum()) if g is not None else None,'aire',round(a_,4))
    if g is not None and a_>.006:M[g]=f'miroir@b.mirror_{c}'
    elif (M==f'chrome@b.mirror_{c}').sum()>8:print('miroir',c,'= pieces chrome');M[M==f'chrome@b.mirror_{c}']=f'miroir@b.mirror_{c}'   # glace deja une matiere a part
retag(d,M);np.savez(f'{B}/trimdoor.npz',**d)
# --- feux de jour : os drlight
d=dict(np.load(f'{B}/lamps.npz'));d['tags']=np.array([str(t).replace('b.headlight_l','b.drlight_lf').replace('b.headlight_r','b.drlight_rf') for t in d['tags']]);np.savez(f'{B}/lamps.npz',**d);print(d['tags'])
# --- boitiers feux : os caisse (indice d'os des feux > 255 refuse par cet emplacement)
d=dict(np.load(f'{B}/housing.npz'));b_=np.char.endswith(d['tags'].astype(str),'b.boot_mesh')[d['tag']];d['tag'][:]=b_;d['tags']=np.array(['housing@b.bodyshell']+['housing@b.boot_mesh']*bool(b_.any()));np.savez(f'{B}/housing.npz',**d)   # feux portes par hayon : suivent hayon
