# refait "911 Carrera S" arriere dans trim_b (hi+mid) : 911 redessine en 3 chiffres biseautes, Carrera S = source entiere, chrome. lettres.py <apercu.png>
import sys,numpy as np;sys.path.insert(0,'game/custom/porsche/outils')
from lettres_iso import *
E3=np.array([.9867,.9836,.9551]);O3=np.array([.0001,-.022,-.3879])
def jeu(q):return q*[-1,1,1]*E3+O3
def coins(pts,r):      # chanfrein double des coins, r par point
    o=[];n=len(pts)
    for i,(p,k) in enumerate(zip(pts,r)):
        p=np.array(p,float)
        if not k:o.append(p);continue
        a=np.array(pts[i-1],float)-p;b=np.array(pts[(i+1)%n],float)-p;a/=np.linalg.norm(a);b/=np.linalg.norm(b)
        for w in(0,.5,1):o.append((1-w)**2*(p+a*k)+2*w*(1-w)*p+w*w*(p+b*k))
    return np.array(o)
aire=lambda c:.5*np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1])
def rentre(c,d):       # decalage vers l'interieur de la matiere (contour direct)
    a=c-np.roll(c,1,0);b=np.roll(c,-1,0)-c;na=np.c_[-a[:,1],a[:,0]];nb=np.c_[-b[:,1],b[:,0]];na/=np.linalg.norm(na,axis=1,keepdims=True);nb/=np.linalg.norm(nb,axis=1,keepdims=True)
    m=na+nb;m/=np.linalg.norm(m,axis=1,keepdims=True);return c+m*(d/np.maximum((m*na).sum(1),.5))[:,None],-m
cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def oreilles(X,I):
    I=list(I);T=[]
    while len(I)>3:
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(X[a],X[b],X[c])<=1e-9:continue
            if any(min(cr(X[a],X[b],X[q]),cr(X[b],X[c],X[q]),cr(X[c],X[a],X[q]))>=-1e-9 for q in I if not any(np.allclose(X[q],X[z]) for z in(a,b,c))):continue
            T.append((a,b,c));I.pop(k);break
        else:raise SystemExit('oreilles bloquees')
    return T+[tuple(I)]
def glyphe(cs,h=2.3,bi=.7,bas=-1.2):
    P=[];N=[];T=[];top=[];n0=0
    for c in cs:
        k=len(c);t,m=rentre(c,bi);i=np.arange(k);j=(i+1)%k;b=n0
        for pts,z,nz in((c,bas,0),(c,h-bi,0),(c,h-bi,1),(t,h,1),(t,h,9)):
            P.append(np.c_[pts,np.full(k,z)]);q=np.c_[m,np.zeros(k)] if nz==0 else np.c_[m,np.ones(k)]/2**.5 if nz==1 else np.tile([0,0,1.],(k,1));N.append(q)
        for r in(0,2):A=b+r*k;B=A+k;T+=[*zip(A+i,A+j,B+j),*zip(A+i,B+j,B+i)]
        top.append(np.arange(b+4*k,b+5*k));n0+=5*k
    P=np.concatenate(P);N=np.concatenate(N);I=list(top[0])
    for tr in top[1:]:
        d=np.linalg.norm(P[I][:,None,:2]-P[tr][None,:,:2],axis=2);a,b=np.unravel_index(d.argmin(),d.shape);I=I[:a+1]+list(np.roll(tr,-b))+[tr[b]]+I[a:]
    return P,N,np.array(T+oreilles(P[:,:2],I))
H=14.6;W9=24;e=3.7;v0=5.4
neuf=[coins([(0,0),(W9,0),(W9,H),(0,H),(0,v0),(W9-6,v0),(W9-6,e-.3),(0,e-.3)],[0,2.2,2.8,2.8,1.6,0,0,0]),coins([(4.6,v0+3),(4.6,H-3.1),(W9-6,H-3.1),(W9-6,v0+3)],[.6]*4)]
un=[coins([(5,0),(12,0),(12,H),(6.2,H),(0,H-3.4),(0,H-6.6),(5,H-4.6)],[0,0,.8,0,0,0,0])]
for c in neuf[:1]+un:assert aire(c)>0
assert aire(neuf[1])<0
M=[];n0=0
for g,dx in((neuf,0),(un,W9+3.4),(un,W9+3.4+12+3.4)):
    p,n,t=glyphe(g);M.append((p+[dx,0,0],n,t+n0));n0+=len(p)
P9,N9,T9=[np.concatenate(a) for a in zip(*M)]
L,B,q1,q2,q3,q4=46,23.5,5,9.2,14.2,18.5;ro=2.6
def C(p,ronds):return coins(p,[ro if a in ronds else 0 for a in p])
MOT=[[C([(0,0),(6,0),(6,7),(L,7),(L,B),(0,B)],[(L,7),(L,B)]),coins([(6,12),(6,q4),(40,q4),(40,12)],[0,0,1,1])],
 [C([(0,0),(L,0),(L,B),(0,B)],[(0,0),(L,0),(L,B),(0,B)]),coins([(6,q1),(6,q4),(40,q4),(40,q1)],[1]*4)],
 [C([(0,0),(6,0),(6,7),(31,7),(38,0),(L,0),(39.5,7),(L,7),(L,B),(0,B)],[(L,7),(L,B)]),coins([(6,12),(6,q4),(40,q4),(40,12)],[0,0,1,1])],
 [C([(0,0),(L,0),(L,q3),(6,q3),(6,q4),(L,q4),(L,B),(0,B),(0,q2),(40,q2),(40,q1),(0,q1)],[(L,0),(L,q3),(0,B),(0,q2)])],
 [C([(0,0),(L,0),(L,q1),(6,q1),(6,q4),(L,q4),(L,B),(0,B)],[(0,0),(0,B)])],
 [C([(0,0),(6,0),(6,q2),(40,q2),(40,0),(L,0),(L,B),(40,B),(40,q3),(6,q3),(6,B),(0,B)],[])],
 [C([(0,0),(L,0),(L,q1),(6,q1),(6,q2),(L,q2),(L,q3),(6,q3),(6,q4),(L,q4),(L,B),(0,B)],[(0,0),(0,B)])]]
def pose(P,N,Y,x0,z0):
    Pn=[];Nn=[]
    for q,n in zip(P,N):
        x,z=x0+q[0]/1000,z0+q[1]/1000;s=.002;y=Y(x,z);dx=(Y(x+s,z)-Y(x-s,z))/(2*s);dz=(Y(x,z+s)-Y(x,z-s))/(2*s);m=np.array([dx,-1,dz]);m/=np.linalg.norm(m)
        eu=np.array([1,dx,0]);eu/=np.linalg.norm(eu);ev=np.cross(eu,m);ev*=np.sign(ev[2]);ev/=np.linalg.norm(ev);Pn.append(np.array([x,y,z])+m*q[2]/1000);Nn.append(eu*n[0]+ev*n[1]+m*n[2])
    return np.array(Pn),np.array(Nn)
def mot():             # PORSCHE : face avant sur le plan de la lettre d'origine
    A=[];n0=0
    for i,g in zip([4478,4256,3711,2953,2195,1819,1734],MOT):
        tr=jeu(Q)[T[R==i]];fn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);a=np.linalg.norm(fn,axis=1);y=tr[:,:,1];k=(abs(fn[:,1])>.75*a);k&=y.mean(1)<np.median(y[k])
        q=tr[k].reshape(-1,3);co=np.linalg.lstsq(np.c_[np.ones(len(q)),q[:,0],q[:,2]],q[:,1],rcond=None)[0];av=q[:,1]-np.c_[np.ones(len(q)),q[:,0],q[:,2]]@co
        lo,hi=tr.reshape(-1,3).min(0),tr.reshape(-1,3).max(0);lo[2]+=.08*(hi[2]-lo[2]);p,n,t=glyphe(g,0,.9,-30);p=p*[(hi[0]-lo[0])*1000/L,(hi[2]-lo[2])*1000/B,1]
        p,n=pose(p,n,lambda x,z:co[0]+co[1]*x+co[2]*z,lo[0],lo[2]);print('  lettre',i,'pente',co[1:].round(2),'ecart plan mm',(abs(av).max()*1000).round(2),'tri',len(t),'profondeur origine mm',((tr[:,:,1]-co[0]-tr[:,:,0]*co[1]-tr[:,:,2]*co[2]).max()*1000).round(1));A.append((p,n,t+n0));n0+=len(p)
    return [np.concatenate(a) for a in zip(*A)]
PM,NM,TM=mot()
def peau(d):           # hauteur y de la carrosserie (point le plus arriere) en x,z
    p=d['pos'].astype(float);f=p[d['idx'].reshape(-1,3)];c=f.mean(1);f=f[(c[:,1]<-2.05)&(abs(c[:,0])<.3)&(c[:,2]>.1)&(c[:,2]<.4)]
    def y(x,z):
        a,b,c=f[:,0],f[:,1],f[:,2];D=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]);D=np.where(abs(D)<1e-12,1e-12,D)
        w1=((x-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(z-a[:,2]))/D;w2=((b[:,0]-a[:,0])*(z-a[:,2])-(x-a[:,0])*(b[:,2]-a[:,2]))/D;k=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6)
        return (a[k,1]+(b[k,1]-a[k,1])*w1[k]+(c[k,1]-a[k,1])*w2[k]).min() if k.any() else np.nan
    return y
def lisse(p,t):
    _,w=np.unique(p.round(6),axis=0,return_inverse=True);w=w.ravel();n=np.zeros((w.max()+1,3));fn=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    for k in range(3):np.add.at(n,w[t[:,k]],fn)
    return (n/np.linalg.norm(n,axis=1,keepdims=True).clip(1e-15))[w]
vues=[]
for v in('groups','groups_mid'):
    W=f'game/custom/porsche/{v}/';d=dict(np.load(W+'trim_b_avant911.npz',allow_pickle=True));Y=peau(np.load(W+'paint.npz',allow_pickle=True));p=d['pos'].astype(float);t=d['idx'].reshape(-1,3);r=ilots(p,t);c=p[t]
    vieux=[i for i in np.unique(r) if (lambda q:abs(q[:,0]).max()<.15 and q[:,1].max()<-2.2 and q[:,2].min()>.25 and q[:,2].max()<.285)(p[t[r==i]].reshape(-1,3))];assert len(vieux)==3,vieux
    haut=[i for i in np.unique(r) if (lambda q:abs(q[:,0]).max()<.28 and np.ptp(q[:,0])<.05 and q[:,1].max()<-2.1 and q[:,2].min()>.3 and q[:,2].max()<.34)(p[t[r==i]].reshape(-1,3))];assert len(haut)==7,haut;vieux+=haut
    # Carrera S
    k=np.isin(R,[1993,3088]);u=np.unique(T[k]);mp=np.zeros(len(Q),int);mp[u]=np.arange(len(u));pc=jeu(Q[u]);tc=mp[T[k]];nc=lisse(pc,tc)
    ec=np.array([Y(a[0],a[2])-a[1] for a in pc])*1000;print(v,'Carrera S : saillie mm',np.nanpercentile(ec,[0,10,50,100]).round(2),'hors peau',np.isnan(ec).sum())
    # 911 : meme place que l'ancien, plaque sur la peau
    Pn,Nn=pose(P9,N9,Y,-.1439,.2648)
    assert np.isfinite(Pn).all();tn=np.r_[T9,TM+len(Pn)];Pn=np.r_[Pn,PM];Nn=np.r_[Nn,NM]
    fn=np.cross(Pn[tn[:,1]]-Pn[tn[:,0]],Pn[tn[:,2]]-Pn[tn[:,0]]);b=(fn*Nn[tn].sum(1)).sum(1)<0;tn[b]=tn[b][:,[0,2,1]]
    fc=np.cross(pc[tc[:,1]]-pc[tc[:,0]],pc[tc[:,2]]-pc[tc[:,0]]);vol=(pc[tc[:,0]]-pc.mean(0));print('  retournes 911',int(b.sum()),'/',len(b),'Carrera vers arriere',round(float(-fc[:,1][fc[:,1]<0].sum()/abs(fc[:,1]).sum()),2))
    garde=t[~np.isin(r,vieux)];us=np.unique(garde);mp=np.zeros(len(p),int);mp[us]=np.arange(len(us));tg=[str(x) for x in d['tags']]
    if 'chrome@b.bodyshell' not in tg:tg.append('chrome@b.bodyshell')
    ch=tg.index('chrome@b.bodyshell');a=len(us);n2=len(pc)
    o=dict(pos=np.r_[p[us],pc,Pn].astype('f4'),nrm=np.r_[d['nrm'][us],nc,Nn].astype('f4'),uv=np.r_[d['uv'][us],np.zeros((n2+len(Pn),2))].astype('f4'),tag=np.r_[d['tag'][us],np.full(n2+len(Pn),ch)].astype(d['tag'].dtype),idx=np.r_[mp[garde],tc+a,tn+a+n2].astype(d['idx'].dtype).reshape((-1,)+d['idx'].shape[1:]),tags=np.array(tg))
    for x in d:
        if x not in o:o[x]=d[x]
    np.savez(W+'trim_b.npz',**o);print('  som',len(p),'->',len(o['pos']),'tri',len(t),'->',len(o['idx']),'911 tri',len(tn))
    vues.append(dessine([(np.r_[pc,Pn],np.r_[tc,tn+n2])],0,.295,1,2150,1200,300))
o=Image.new('RGB',(1200,610));o.paste(vues[0],(0,0));o.paste(vues[1],(0,310));o.save(sys.argv[1]) if not sys.argv[1].startswith("/dev") else None
