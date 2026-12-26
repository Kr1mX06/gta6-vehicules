"""vue_couleur.py <voiture> : gros plans peints par logiciel de chaque ecusson pose (groupe ecu + pieces voisines grises), sans blender -> <voiture>/vue_couleur.png"""
import sys,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
W=Path(__file__).resolve().parent/sys.argv[1];at=np.asarray(Image.open(W/'atlas.png')).astype(float);TH,TW=at.shape[:2];nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
d=np.load(W/'groups/ecu.npz');tg=np.array([str(t) for t in d['tags']]);P,N,U,F=d['pos'].astype(float),d['nrm'].astype(float),d['uv'].astype(float),d['idx'].astype(int);F=F[np.char.startswith(tg[d['tag'][F[:,0]]],'ecu')]
COL={'paint':(150,150,158),'paintdoor':(150,150,158)};G=[]
for f in sorted((W/'groups').glob('*.npz')):
    if f.stem in('ecu','glass','lens_f','lens_r','badge'):continue
    z=np.load(f)
    if 'pos' in z:G.append((z['pos'].astype(float)[z['idx'].astype(int)],COL.get(f.stem,(58,58,62))))
_,w=np.unique(np.round(P/2e-4),axis=0,return_inverse=True);w=w.ravel();r=np.arange(w.max()+1);e=w[F]
while 1:
    m=r[e].min(1);z=r.copy();[np.minimum.at(z,e[:,k],m) for k in range(3)];z=z[z]
    if (z==r).all():break
    r=z
l=r[e[:,0]];# lettres voisines d'une meme piece : regroupees par proximite
cs=[(k,P[F[l==k]].reshape(-1,3)) for k in np.unique(l)];bl=[]
for k,p in cs:
    for b in bl:
        if np.linalg.norm(b[1].mean(0)-p.mean(0))<.09:b[0].append(k);b[1]=np.r_[b[1],p];break
    else:bl.append([[k],p])
S=230;im=[]
for ks,p in sorted(bl,key=lambda b:-np.ptp(b[1],0).max())[:36]:
    f=F[np.isin(l,ks)];n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]).sum(0);n=nz(n);c=(p.min(0)+p.max(0))/2;up=np.array([0,0,1.]) if abs(n[2])<.8 else np.array([0,1. if c[1]<0 else -1.,0]);x=nz(np.cross(up,n));y=np.cross(n,x);h=max(np.ptp(p@x),np.ptp(p@y))*.62
    px=np.full((S,S,3),20.);zb=np.full((S,S),-.06)
    def tri(Q,col=None,uv=None):
        q=np.c_[(Q-c)@x/h,(Q-c)@y/h];s=np.c_[(q[:,0]+1)*S/2,(1-q[:,1])*S/2];z=(Q-c)@n;a,b=np.floor(s.min(0)).astype(int).clip(0,S-1),np.ceil(s.max(0)).astype(int).clip(0,S-1)
        D=(s[1,0]-s[0,0])*(s[2,1]-s[0,1])-(s[2,0]-s[0,0])*(s[1,1]-s[0,1])
        if D>-1e-9:return   # face arriere
        X,Y=np.meshgrid(np.arange(a[0],b[0]+1)+.5,np.arange(a[1],b[1]+1)+.5);w1=((X-s[0,0])*(s[2,1]-s[0,1])-(s[2,0]-s[0,0])*(Y-s[0,1]))/D;w2=((s[1,0]-s[0,0])*(Y-s[0,1])-(X-s[0,0])*(s[1,1]-s[0,1]))/D;w0=1-w1-w2;Z=w0*z[0]+w1*z[1]+w2*z[2];V=zb[a[1]:b[1]+1,a[0]:b[0]+1];k=(w0>=0)&(w1>=0)&(w2>=0)&(Z>V)&(Z<.05)
        if not k.any():return
        V[k]=Z[k];O=px[a[1]:b[1]+1,a[0]:b[0]+1]
        if col is not None:O[k]=np.array(col)*(.45+.55*abs(nz(np.cross(Q[1]-Q[0],Q[2]-Q[0]))@n))
        else:t=(w0[k][:,None]*uv[0]+w1[k][:,None]*uv[1]+w2[k][:,None]*uv[2]);O[k]=at[((1-t[:,1])*TH).astype(int).clip(0,TH-1),(t[:,0]*TW).astype(int).clip(0,TW-1)]
    for t3,col in G:
        r_=(np.abs(t3.mean(1)-c)<.35).all(1)&(((t3-c)@x).min(1)<h)&(((t3-c)@x).max(1)>-h)&(((t3-c)@y).min(1)<h)&(((t3-c)@y).max(1)>-h)
        for Q in t3[r_]:tri(Q,col)
    for g in F[(np.abs(P[F].mean(1)-c)<.3).all(1)]:tri(P[g],None,U[g])
    o=Image.fromarray(np.uint8(px.clip(0,255)));ImageDraw.Draw(o).text((3,3),' '.join('%.2f'%a for a in c),fill='yellow');im.append(o)
C=6;o=Image.new('RGB',(C*(S+3),-(-len(im)//C)*(S+3)))
for i,a in enumerate(im):o.paste(a,(i%C*(S+3),i//C*(S+3)))
o.save(W/'vue_couleur.png');print(len(bl),o.size)
