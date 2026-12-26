"""logos_relief.py <voiture> : logos de la planche -> relief chrome (dans des emplacements a os par sommet), retires du groupe ecusson.
reglages.json "relief" : [{"centre":[x,y,z],"rayon":r,"uv":[u0,v0,u1,v1],"vers":"trim_b","os":"bodyshell","h":hauteur,"eps":simplification,"plaque":hauteur du fond noir (facultatif)}]. Groupes d'origine gardes en .npz.avant (relance possible)."""
import sys,json,subprocess,shutil,numpy as np
from collections import defaultdict
from pathlib import Path
from PIL import Image,ImageFilter
W=Path('C:/ps5-autoloader/krims-menu/vimod/game/custom/super')/sys.argv[1];J=json.loads((W/'reglages.json').read_text());BL=__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe')
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def boucles(E):
    n=defaultdict(list)
    for a,b in E:n[a].append(b);n[b].append(a)
    vu=set();L=[]
    for d in list(n):
        if d in vu or len(n[d])!=2:continue
        l=[d];vu.add(d);c=n[d][0]
        while c not in vu:
            vu.add(c);l.append(c);k=[x for x in n[c] if x not in vu]
            if not k:break
            c=k[0]
        L.append(l)
    return L
def simp(p,e):
    def dp(q):
        if len(q)<3:return [0]
        a,b=q[0],q[-1];v=b-a;l=np.linalg.norm(v);d=abs(v[0]*(q[:,1]-a[1])-v[1]*(q[:,0]-a[0]))/l if l>1e-12 else np.linalg.norm(q-a,axis=1);i=d.argmax()
        return [0] if d[i]<e or i in(0,len(q)-1) else dp(q[:i+1])+[i+j for j in dp(q[i:])]
    k=np.linalg.norm(p-p[0],axis=1).argmax();a,b=p[:k+1],np.r_[p[k:],p[:1]];return np.r_[a[dp(a)],b[dp(b)]]
N=2048;planche=lambda f:np.asarray(Image.open(W/f).convert('L').resize((N,N),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(float)
def contours(bx,e,f='ecussons.png',iso=165.):
    im=planche(f)   # reglage "image" : autre planche pour ce logo
    x0,x1,y0,y1=int(bx[0]*N),int(bx[2]*N),int((1-bx[3])*N),int((1-bx[1])*N);m=np.pad(im[y0:y1,x0:x1][::3,::3],1);E=[];pt={};H,L_=m.shape
    def P(a):
        i,j,k,l=a;f=(iso-m[i,j])/(m[k,l]-m[i,j]);pt[a]=((j+(l-j)*f-1)*3+x0,(i+(k-i)*f-1)*3+y0);return a
    for i in range(H-1):
        for j in range(L_-1):
            c=[m[i,j]>iso,m[i,j+1]>iso,m[i+1,j+1]>iso,m[i+1,j]>iso]
            if all(c) or not any(c):continue
            ar=[(i,j,i,j+1),(i,j+1,i+1,j+1),(i+1,j,i+1,j+1),(i,j,i+1,j)];ac=[k for k in range(4) if c[k]!=c[(k+1)%4]]
            if len(ac)==4:ac=[0,1,2,3] if c[0] else [3,0,1,2]
            for u,v in zip(ac[::2],ac[1::2]):E.append((P(ar[u]),P(ar[v])))
    o=[]
    for l in boucles(E):
        p=np.array([pt[x] for x in l]);p=np.c_[p[:,0]/N,1-p[:,1]/N];q=np.roll(p,-1,0)
        if abs((p[:,0]*q[:,1]-p[:,1]*q[:,0]).sum()/2)>2e-5:o.append(simp(p,e))
    return [p for p in o if len(p)>2]
R=J['relief'];C={}
for i,r in enumerate(R):
    if 'uv' not in r:continue   # piece entiere, sans dessin ("mat")
    for k,p in enumerate(contours(r['uv'],r.get('eps',.0016),r.get('image','ecussons.png'))):C[f'l{i}_{k}']=p
np.savez(W/'contours.npz',**C);x=subprocess.run([BL,'-b','--factory-startup','-P',str(W.parent/'remplit.py'),'--',str(W/'contours.npz'),str(W/'plein.npz')],capture_output=True,text=True,timeout=90);assert (W/'plein.npz').exists(),x.stdout[-500:]
Z=np.load(W/'plein.npz')
def surface(P,U,I,p2):
    out=np.zeros((len(p2),3));nn=out.copy();best=np.full(len(p2),-9.)
    for f in I:
        A=np.c_[U[f],np.ones(3)].T
        if abs(np.linalg.det(A))<1e-10:continue
        w=np.linalg.solve(A,np.c_[p2,np.ones(len(p2))].T).T;m=w.min(1);k=m>best+1e-6;n=nz(np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]));out[k]=(w@P[f])[k];nn[k]=n;best[k]=m[k]
    return out,nn,best
for g in('groups','groups_mid'):
    src={}
    def grp(n):
        if n not in src:
            p=W/g/(n+'.npz');a=W/g/(n+'.npz.avant')
            if not a.exists():shutil.copy(p,a)
            src[n]=dict(np.load(a))
        return src[n]
    b=grp('badge');P=b['pos'].astype(float);I=b['idx'].astype(int);U=b['uv'].astype(float);q=P[I].mean(1);pris=np.zeros(len(I),bool)
    for i,r in enumerate(R):
        k=(np.linalg.norm(q-r['centre'],axis=1)<r['rayon'])&~pris;assert k.any(),r
        if r['os']=='steeringwheel':x=P[I[k]].reshape(-1,3);np.save(W/g/'centre_volant.npy',np.load(W/g/'axe_volant.npy') if 'volant_axe' in J else (x.min(0)+x.max(0))/2)
        pris|=k
        def ajoute(mt,v,n,f):
            t=grp(r['vers']);tg=[str(x) for x in t['tags']];o=len(t['pos'])
            if mt not in tg:tg.append(mt)
            add={'pos':v,'nrm':n,'tan':np.tile([1.,0,0,1],(len(v),1)),'tag':np.full(len(v),tg.index(mt))}
            for a in t:
                if a not in('idx','tags'):t[a]=np.concatenate([t[a],np.asarray(add.get(a,np.zeros((len(v),2)))).astype(t[a].dtype)])
            t['idx']=np.concatenate([t['idx'],(f+o).astype(t['idx'].dtype)]);t['tags']=np.array(tg)
        if 'uv' not in r:uu,ii=np.unique(I[k],return_inverse=True);ajoute(r['mat']+'@b.'+r['os'],P[uu],nz(b['nrm'].astype(float)[uu]),ii.reshape(-1,3));print(g,i,'piece',r['mat'],int(k.sum()));continue
        p2,f=Z[f'l{i}_v'],Z[f'l{i}_t'].copy();v,n,m=surface(P,U,I[k],p2);ok=m>-.03;f=f[ok[f].all(1)];uu,ii=np.unique(f,return_inverse=True);v,n,m,f=v[uu],n[uu],m[uu],ii.reshape(-1,3);v=v+n*r['h'];c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s=(c*n[f[:,0]]).sum(1)<0;f[s]=f[s][:,::-1];f=f[np.linalg.norm(c,axis=1)>1e-11]
        if 'plaque' in r:   # fond noir : la piece d'origine, sous le relief (plaque = sa hauteur)
            uu,ii=np.unique(I[k],return_inverse=True);n0=nz(b['nrm'].astype(float)[uu]);ajoute('black@b.'+r['os'],P[uu]+n0*r['plaque'],n0,ii.reshape(-1,3))
        ajoute('chrome@b.'+r['os'],v,n,f);print(g,i,r['vers'],'+%d sommets %d triangles'%(len(v),len(f)),'debord',round(float(-m.min()),3))
    u,i=np.unique(I[~pris],return_inverse=True)
    for a in('pos','nrm','uv','tag'):b[a]=b[a][u]
    b['idx']=i.reshape(-1,3).astype('u4')
    for n,d in src.items():np.savez(W/g/(n+'.npz'),**d);print(g,n,len(d['pos']),len(d['idx']))
