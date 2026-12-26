"""rond_bmw.py <voiture> : logos ronds BMW (capot, hayon, volant) = disque bombe lisse, image du rond de la i8 (i8v13/759.png) dans atlas. Apres logos, avant limites. Depart garde dans <groupes>/ecu.npz.avant_rond."""
import sys,os,shutil,numpy as np,vraies_matieres as Z;from PIL import Image,ImageDraw
v=sys.argv[1];CI=np.array((267.,243.))/512;CU=np.array((CI[0],1-CI[1]))   # groupes : v vers le haut
RU=236/512
A=v+'/atlas.png'
if not os.path.exists(v+'/atlas_avant_rond.png'):shutil.copyfile(A,v+'/atlas_avant_rond.png')
im=Image.open(v+'/atlas_avant_rond.png').convert('RGB').resize((1024,1024),Image.LANCZOS);r=int(RU*1024);b=Image.open('../i8v13/759.png').convert('RGB').resize((4*r,4*r),Image.LANCZOS).resize((2*r,2*r),Image.LANCZOS)
m=Image.new('L',(8*r,8*r));ImageDraw.Draw(m).ellipse((6,6,8*r-6,8*r-6),fill=255);im.paste(b,(int(CI[0]*1024)-r,int(CI[1]*1024)-r),m.resize((2*r,2*r),Image.LANCZOS));im.save(A)
for g,NS in(('groups',64),('groups_mid',36)):
    f=f'{v}/{g}/ecu.npz'
    if not os.path.exists(f+'.avant_rond'):shutil.copyfile(f,f+'.avant_rond')
    d=dict(np.load(open(f+'.avant_rond','rb')));I=d['idx'].astype(int);P=d['pos'].astype(float);U=d['uv'];_,j=np.unique(P.round(4),axis=0,return_inverse=True);j=j.ravel();l=Z.ilots(j.max()+1,j[I])[j]
    tags=[str(t) for t in d['tags']];X=[];mort=np.zeros(len(P),bool)
    for tg in('bonnet_mesh','boot_mesh','steeringwheel'):
        ti=tags.index('ecu@b.'+tg);t=d['tag']==ti;S=[l==q for q in np.unique(l[t])];face=max((s for s in S if np.ptp(U[s],axis=0).min()>.6 and abs((P[s].min(0)+P[s].max(0))[0]/2-(0 if tg!='steeringwheel' else P[s][:,0].mean()))<.02),key=lambda s:np.ptp(U[s],axis=0).min())
        c=(P[face].min(0)+P[face].max(0))/2;tout=t&(np.linalg.norm(P-c,axis=1)<.08);Q=P[tout];n=np.linalg.svd(Q-Q.mean(0))[2][2];n*=np.sign(n@d['nrm'][face].mean(0));e1=np.cross([0,0,1.],n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1)
        a,b_=(Q-c)@e1,(Q-c)@e2;c=c+e1*(a.min()+a.max())/2+e2*(b_.min()+b_.max())/2;R=(np.ptp(a)+np.ptp(b_))/4;H=(Q-c)@n;q=P[face]-c
        L=np.linalg.lstsq(np.c_[q@e1,q@e2,np.ones(len(q))],U[face],rcond=None)[0][:2];s_=np.linalg.svd(L)[1];w_,_,z_=np.linalg.svd(L);L=w_@z_*(RU*.985/R)   # rotation seule, taille exacte
        h0=np.percentile(H,85);an=np.arange(NS)*2*np.pi/NS;ci=np.stack([np.cos(an),np.sin(an)],1);pos=[c+n*(h0+.0022)];nor=[n];uv=[CU]
        for k,(rr,hh) in enumerate(((.33,.00196),(.66,.00124),(.9,.0003),(1.,-.0006),(1.,-.0006),(1.02,-.007))):
            for (x,y) in ci:
                o=e1*x+e2*y;pos.append(c+o*R*rr+n*(h0+hh));nn=(n+o*(2*.0022*rr/R)+(o*.5 if k==3 else 0)) if k<4 else o+n*.15;nor.append(nn/np.linalg.norm(nn));uv.append(CU+(np.array((x,y))*R*min(rr,1.))@L)
        F=[(0,1+i,1+(i+1)%NS) for i in range(NS)]
        for k in(0,1,2,4):
            for i in range(NS):a0,a1=1+k*NS+i,1+k*NS+(i+1)%NS;F+=[(a0,a0+NS,a1+NS),(a0,a1+NS,a1)]
        mort|=tout;X.append((np.array(pos),np.array(nor),np.array(uv),np.array(F),ti));print(v,g,tg,'rayon %.1f mm'%(R*1e3),'normale',n.round(2),'ortho',s_.round(1))
    k=~mort;N=np.cumsum(k)-1;d['idx']=N[I[k[I].all(1)]];
    for a in('pos','nrm','uv','tag'):d[a]=d[a][k]
    for p,nn,u,F,ti in X:
        o=len(d['pos']);d['idx']=np.r_[d['idx'],F+o];d['pos']=np.r_[d['pos'],p];d['nrm']=np.r_[d['nrm'],nn];d['uv']=np.r_[d['uv'],u];d['tag']=np.r_[d['tag'],np.full(len(p),ti,d['tag'].dtype)]
    z=np.load(open(f+'.avant_rond','rb'))
    for a in('pos','nrm','uv','idx'):d[a]=d[a].astype(z[a].dtype)
    T=d['pos'][d['idx']];w=np.einsum('ij,ij->i',np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),d['nrm'][d['idx'][:,0]]);print(g,'sommets',len(d['pos']),'triangles',len(d['idx']),'a lenvers',int((w<0).sum()));np.savez(f,**d)
