"""Interior slots on the i8's own atlas: flat spots for the plain parts, the drawn faces laid over them; dark glass over the roof."""
import os,shutil,sys
sys.path.insert(0,'game/custom/i8v11/outils')
import numpy as np
import symboles as Y
from volant import C,N
N0=N
W=Y.W;PLAT={'cuir':(.55,.05),'int':(.55,.05),'tapis':(.01,.37),'siege':(.155,.31)}
CAP={'groups':{'int_a':(15414,17306),'int_b':(7732,7680)},'groups_mid':{'int_a':(8958,8526),'int_b':(5603,5045)}}
CAPS={'groups':{'int_a':15400,'int_b':7720,'int_c':1835},'groups_mid':{'int_a':8945,'int_b':5600,'int_c':1035}}
BLANC=(0.486328125,0.943359375)
def ilots(d):
    _,w=np.unique(d['pos'].round(4),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def r(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in w[d['idx']]:x=r(a);p[r(b)]=x;p[r(c)]=r(x)
    return np.array([r(a) for a in w])
def sieges(d):
    '''mask of seat vertices, one island at a time'''
    k=ilots(d);P=d['pos'];o=np.zeros(len(P),bool)
    for i in np.unique(k):
        s=k==i;a,b=P[s].min(0),P[s].max(0);x=(abs(a[0]),abs(b[0]))
        o[s]=a[0]*b[0]>0 and min(x)>.125 and max(x)<.665 and a[1]>-.58 and b[1]<.36 and a[2]>-.07 and b[2]<.85 and not(a[1]>-.05 and a[2]>.2)
    return o
def grain(P,n):
    ax=np.abs(n).argmax(-1);U=np.array([1,0,0])[ax];V=np.array([2,2,1])[ax];i=np.arange(len(P));uv=.165*np.stack([P[i,U],P[i,V]],1)
    e=np.eye(3);t=e[U]-n*(e[U]*n).sum(1,keepdims=True);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;s=np.sign((np.cross(n,t)*e[V]).sum(1));s[s==0]=1
    return uv,np.c_[t,s]
def matieres(d,cap):
    '''real materials of the stock cabin per triangle, grain by box projection; driver seat moved back'''
    T=d['tags'].tolist();I=d['idx'].astype(int);P=d['pos'];N=d['nrm']/(np.linalg.norm(d['nrm'],axis=1,keepdims=True)+1e-9);tt=d['tag'][I[:,0]]
    dess=np.array([len(set(map(tuple,d['uv'][f].round(4))))>1 for f in I])
    os_=np.array([T[t].split('@')[1] for t in tt]);src=np.array([names0[t] if t<len(names0) else 'x' for t in tt]);q=P[I].mean(1);m=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12
    se=sieges(d);sf=se[I[:,0]];M=np.full(len(I),'planche',object)
    M[(src=='int')&(m[:,1]<-.5)&(q[:,2]>.35)&(q[:,1]>.35)]='ecran';M[((q[:,2]>.74)&(q[:,1]<.45))|((q[:,2]>.6)&(abs(q[:,0])>.5)&(q[:,1]>.1))]='plafond';M[(q[:,2]<.12)&(abs(m[:,2])>.5)]='sol'
    M[sf]='siege';M[sf&(src=='tapis')&(cap!=5600)]='siege2'
    st=os_=='b.steeringwheel';v=q-C;r=np.linalg.norm(v-(v@N0)[:,None]*N0,axis=1);M[st]=np.where(r[st]>.135,'volant','coussin');M[dess]='atlas'
    M=np.array([a+'@'+b for a,b in zip(M,os_)]);g=np.unique(M);mi=np.searchsorted(g,M)
    eclate(d,I,P,N,m,M,dess,se,cap)
def eclate(d,I,P,N,m,M,dess,se,cap,portes=False):
    g=np.unique(M);mi=np.searchsorted(g,M)
    # projection axis per triangle, evened out over neighbours so fewer vertices split
    _,w=np.unique(P.round(4),axis=0,return_inverse=True);w=w.ravel()[I];W3=abs(m)*(np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)[:,None]+1e-7);a=abs(m).copy()
    cs=abs(m)/(abs(m).sum(1,keepdims=True)+1e-9)
    a=cs.copy()
    for _ in range(12):
        b=sum(np.stack([np.bincount(w[:,j],a[:,c],w.max()+1) for c in range(3)],1)[w[:,k]] for j in range(3) for k in range(3));b/=b.sum(1,keepdims=True)+1e-9;a=.3*cs+.7*b
    a[abs(m)<.35]=0;ax=a.argmax(1);ax[dess]=0
    # a vertex on a seam is split where the faces are large; past the slot's room it keeps its main axis (a seam a face wide)
    aire=np.repeat(W3.sum(1),3);vm,vi=np.unique(np.c_[I.reshape(-1),np.repeat(mi,3)],axis=0,return_inverse=True);vi=vi.ravel();A3=np.stack([np.bincount(vi,aire*(np.repeat(ax,3)==c),len(vm)) for c in range(3)],1)
    na=(A3>0).sum(1);perdu=A3.sum(1)-A3.max(1);ordre=np.argsort(perdu);exces=int(na.sum())-cap;colle=np.zeros(len(vm),bool)
    if exces>0:
        l=ordre[na[ordre]>1];c=np.cumsum(na[l]-1);assert c[-1]>=exces,(len(vm),cap);colle[l[:np.searchsorted(c,exces)+1]]=True
    axv=np.where(colle[vi],A3.argmax(1)[vi],np.repeat(ax,3));key=np.c_[I.reshape(-1),np.repeat(mi,3),axv];u_,f_,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    X=axv.reshape(-1,3);mel=(X!=X[:,:1]).any(1);T2=W3.sum(1);print('    grain: sommets',len(u_),'place',cap,'surface couture %.1f%%'%(100*T2[mel].sum()/T2.sum()),'etiree %.1f%%'%(100*T2[np.take_along_axis(abs(m),X[:,:1],1)[:,0]<.3].sum()/T2.sum()));assert len(u_)<=cap
    o=u_[:,0]
    e=np.eye(3)[u_[:,2]];uv1,tan=grain(P[o],e);n=N[o];t=tan[:,:3]-n*(tan[:,:3]*n).sum(1,keepdims=True);tan[:,:3]=t/(np.linalg.norm(t,axis=1,keepdims=True)+1e-9)
    at=np.array([not x.startswith('garniture') if portes else x.startswith('atlas') for x in g])[u_[:,1]];uv1[at]=np.nan;tan[at]=np.nan
    uv=d['uv'][o].copy();uv[~at]=uv[~at] if portes else (BLANC[0],1-BLANC[1]);pos=P[o].copy();b=se[o]&(pos[:,0]<0)&~at;pos[b]+=RECUL
    d.update(pos=pos.astype('f4'),nrm=n.astype('f4'),uv=uv.astype('f4'),uv1=uv1.astype('f4'),tan=tan.astype('f4'),tag=u_[:,1].astype('u1'),tags=g.astype(str),idx=inv.reshape(-1,3).astype('u4'))
    print('   ',{str(x):int((M==x).sum()) for x in g},'recules',int(b.sum()))
def glace(P,I,s,c=.985,e=.004):
    '''triangles of the largest rear-facing flat area among s'''
    t=P[I];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-12;q=t.mean(1);best=(0,None)
    for j in np.nonzero(s&(n[:,1]<-.75))[0]:
        z=s&(n@n[j]>c)&(abs((q-q[j])@n[j])<e)
        if A[z].sum()>best[0]:best=(A[z].sum(),z,n[j])
    return best[1],best[2],best[0]/2
def portes(g):
    d=dict(np.load(W+f'{g}_avant_sym/trimdoor.npz'));I=d['idx'].astype(int);P=d['pos'].astype(float);N=d['nrm']/(np.linalg.norm(d['nrm'],axis=1,keepdims=True)+1e-9);M=d['tags'].astype(object)[d['tag'][I[:,0]]].astype(str).astype(object)
    m=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12;q=P[I].mean(1);k=ilots(d)[I[:,0]];A=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)
    nn=N[I].sum(1);inn=-np.sign(q[:,0])*m[:,0]
    for i in np.unique(k):   # door card islands: those whose surface looks into the cabin
        s=k==i
        if '@b.door' in M[s][0] and M[s][0].startswith('black') and (inn[s]*A[s]).sum()/A[s].sum()>.1:
            M[s]='garniture@'+M[s][0].split('@')[1]
    for c in 'lr':
        z,n,a=glace(P,I,M==f'black@b.mirror_{c}');M[z]=f'miroir@b.mirror_{c}';print(g,'miroir',c,int(z.sum()),'aire',round(a,4),'normale',n.round(2),P[I[z]].reshape(-1,3).min(0).round(2),P[I[z]].reshape(-1,3).max(0).round(2))
    fixe=np.array([not x.startswith('garniture') for x in M]);cap=8690 if g=='groups' else 3905
    eclate(d,I,P,N,m,M,fixe,np.zeros(len(P),bool),cap,True);np.savez(W+f'{g}/trimdoor.npz',**d)
def retro(g):
    '''inside mirror: the model has no glass, only its frame (y < .34 = the edge that faces the driver)'''
    e=np.load(W+'groups_avant_sym/int_a.npz');P=e['pos'].astype(float);P=P[((P>[-.135,.32,.762])&(P<[.135,.341,.838])).all(1)]
    A=np.c_[P[:,0],P[:,2],np.ones(len(P))];co=np.linalg.lstsq(A,P[:,1],rcond=None)[0];print(g,'cadre retro',len(P),'plan',co.round(3),'ecart mm',(abs(A@co-P[:,1]).max()*1000).round(1))
    a=np.arctan2((P[:,2]-P[:,2].mean())*3,P[:,0]);o=[]
    for t in np.linspace(-np.pi,np.pi,29)[:-1]:   # furthest frame point in each direction, 1.5 mm inside
        u=np.array([np.cos(t),np.sin(t)/3]);q=np.c_[P[:,0],P[:,2]];o.append(q[(q@(u/[1,1/9])).argmax()])
    o=np.unique(np.array(o).round(5),axis=0);m=o.mean(0);o=o[np.argsort(np.arctan2((o[:,1]-m[1])*3,o[:,0]-m[0]))];o=m+(o-m)*.975
    q=np.r_[o,m[None]];v=np.c_[q[:,0],np.c_[q,np.ones(len(q))]@co,q[:,1]];n=np.array([co[0],-1,co[1]]);n/=np.linalg.norm(n);v+=n*max(0,((P-np.c_[P[:,0],A@co,P[:,2]])@n).max())+n*.0005
    k=len(o);f=np.array([(i,(i+1)%k,k) for i in range(k)])
    if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@n).sum()<0:f=f[:,::-1]
    print(g,'glace retro',len(f),'tri normale',n.round(2),v.min(0).round(3),v.max(0).round(3))
    d=dict(np.load(W+f'{g}/trim_a.npz'));b=len(d['pos']);T=d['tags'].tolist()+['retro@b.interior']
    d.update(pos=np.r_[d['pos'],v.astype('f4')],nrm=np.r_[d['nrm'],np.tile(n,(len(v),1)).astype('f4')],uv=np.r_[d['uv'],np.zeros((len(v),2),'f4')],tag=np.r_[d['tag'],np.full(len(v),len(T)-1,d['tag'].dtype)],tags=np.array(T),idx=np.r_[d['idx'],(f+b).astype(d['idx'].dtype)]);np.savez(W+f'{g}/trim_a.npz',**d)
RECUL=np.array([0,-.075,-.01])
def ajoute(d,p,n,u,tag):
    q=np.round(np.c_[p.reshape(-1,3),n.reshape(-1,3)*.1,u.reshape(-1,2)],4);_,i,r=np.unique(q,axis=0,return_index=True,return_inverse=True);r=r.ravel()
    t=d['tags'].tolist()
    if tag not in t:t.append(tag)
    b=len(d['pos']);d['tags']=np.array(t)
    for k,a in(('pos',p.reshape(-1,3)),('nrm',n.reshape(-1,3)),('uv',u.reshape(-1,2))):d[k]=np.concatenate([d[k],a[i].astype('f4')])
    d['tag']=np.concatenate([d['tag'],np.full(len(i),t.index(tag),d['tag'].dtype)]);d['idx']=np.concatenate([d['idx'],(r.reshape(-1,3)+b).astype(d['idx'].dtype)])
p,n,u=Y.dessins();u=u-np.floor(u.mean(1,keepdims=True)+1e-6);u=u.clip(.001,.999)
c=p.mean(1);ok=(abs(c[:,0])<.62)&(c[:,1]>-.75);p,n,u,c=p[ok],n[ok],u[ok],c[ok]
A=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);o=np.argsort(-A);p,n,u,c=p[o]+n[o]*.0012,n[o],u[o],c[o]
v=c-C;h=v@N;vol=(np.linalg.norm(v-h[:,None]*N,axis=1)<.2)&(h>-.06)&(h<.05);print('faces',len(p),'dont volant',vol.sum())
for g in CAP:
    if not os.path.exists(W+g+'_avant_sym'):shutil.copytree(W+g,W+g+'_avant_sym')
    k0=0
    for m in('int_b','int_a','int_c'):
        d=dict(np.load(W+f'{g}_avant_sym/{m}.npz'));names=names0=[t.split('@')[0] for t in d['tags'].tolist()]
        d['uv']=np.array([PLAT[names[i]] for i in d['tag']],'f4');d['tags']=np.array(['atlas@'+t.split('@')[1] if (d['tag']==i).any() else 'x%d@b.interior'%i for i,t in enumerate(d['tags'].tolist())])
        if m in CAP[g]:
            sv,st=CAP[g][m][0]-len(d['pos'])-(20 if g=='groups' else 180),CAP[g][m][1]-len(d['idx'])-20
            k=0      # as many faces as fit, largest first
            while k0+k<len(p) and k<st:
                e=min(k+20,len(p)-k0,st);q=np.round(np.c_[p[k0:k0+e].reshape(-1,3),n[k0:k0+e].reshape(-1,3)*.1,u[k0:k0+e].reshape(-1,2)],4)
                if len(np.unique(q,axis=0))>sv:break
                k=e
            for w,b in((vol,'steeringwheel'),(~vol,'interior')):
                s=np.arange(k0,k0+k)[w[k0:k0+k]]
                if len(s):ajoute(d,p[s],n[s],u[s],'atlas@b.'+b)
            k0+=k
        d['uv'][:,1]=1-d['uv'][:,1]      # npz groups are v up (Blender)
        matieres(d,CAPS[g][m])
        np.savez(W+f'{g}/{m}.npz',**d);print(g,m,'som',len(d['pos']),'tri',len(d['idx']))
    print(g,'faces posees',k0,'/',len(p))
    b=np.load(W+f'{g}_avant_sym/trim_b.npz');G=dict(np.load(W+f'{g}_avant_sym/glass.npz'));t=b['tags'].tolist().index('black@b.bodyshell')
    I=b['idx'];P=b['pos'][I];M=b['nrm'][I];q=P.mean(1);s=(b['tag'][I[:,0]]==t)&(M[...,2].mean(1)>.45)&(q[:,2]>.70)&(abs(q[:,0])<.62)&(q[:,1]<.25)&(q[:,1]>-1.02)
    x=np.flatnonzero(s);keep=[]      # outer skin only: no other roof face straight above
    X=P[x];a0,e1,e2=X[:,0],X[:,1]-X[:,0],X[:,2]-X[:,0];D=e1[:,0]*e2[:,1]-e2[:,0]*e1[:,1];D[abs(D)<1e-12]=1e-12
    for i in x:
        r=q[i]-a0;w1=(r[:,0]*e2[:,1]-e2[:,0]*r[:,1])/D;w2=(e1[:,0]*r[:,1]-r[:,0]*e1[:,1])/D
        keep.append(not((w1>0)&(w2>0)&(w1+w2<1)&(a0[:,2]+w1*e1[:,2]+w2*e2[:,2]>q[i][2]+.003)).any())
    x=x[np.array(keep)];a=P[x];print(g,'toit',len(x),'tri',a.reshape(-1,3).min(0).round(2),a.reshape(-1,3).max(0).round(2),G['tags'])
    ajoute(G,a+M[x]*.0015,M[x],np.zeros((len(x),3,2)),'glass@b.bodyshell');np.savez(W+f'{g}/glass.npz',**G)
    if not os.path.exists(W+f'{g}_avant_sym/trim_a.npz'):raise SystemExit('trim_a')
    d=dict(np.load(W+f'{g}_avant_sym/trim_a.npz'));mt=np.array([str(t).startswith('metal@b.interior') for t in d['tags']])[d['tag']];b=sieges(d)&mt&(d['pos'][:,0]<0);d['pos'][b]+=RECUL.astype('f4');np.savez(W+f'{g}/trim_a.npz',**d);print(g,'metal siege recule',int(b.sum()))
    print(g,'glass',len(G['pos']),len(G['idx']))
    portes(g);retro(g)
