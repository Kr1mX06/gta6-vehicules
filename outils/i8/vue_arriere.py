# vue arriere avec profondeur : vue_arriere.py <groups> <sortie> [hauteur camera en pente]
import sys,numpy as np
from PIL import Image
g0,out=sys.argv[1:3];pe=float(sys.argv[3]) if len(sys.argv)>3 else 0;E=9000;x0,x1,z0,z1=.27,.37,.45,.51;W,H=int((x1-x0)*E),int((z1-z0)*E);Zb=np.full((H,W),9.);im=np.zeros((H,W,3))
COL=dict(badge=(30,90,220),paint=(95,85,120),trim_b=(45,45,45),lens_r=(170,20,20),housing=(70,40,40),glass=(60,80,90),lamps=(200,190,150))
for g in('badge','paint','trim_a','trim_b','trimdoor','glass','lamps','lens_r','housing'):
    d=np.load(f'game/custom/i8v11/{g0}/{g}.npz',allow_pickle=True);p=d['pos'].astype(float);t=d['idx'].reshape(-1,3);tg=[str(q) for q in d['tags']];q=np.c_[(p[:,0]-x0)*E,(z1-(p[:,2]+pe*(p[:,1]+2.17)))*E,p[:,1]];nr=d['nrm']/np.linalg.norm(d['nrm'],axis=1,keepdims=True).clip(1e-9)
    f=q[t];k=(p[t][:,:,1].max(1)<-1.5)&(f[:,:,0].max(1)>0)&(f[:,:,0].min(1)<W)&(f[:,:,1].max(1)>0)&(f[:,:,1].min(1)<H)
    for tr in t[k]:
        a,b,c=q[tr];D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9:continue
        lo=np.maximum(np.ceil(np.minimum(np.minimum(a,b),c)[:2]),0).astype(int);hi=np.minimum(np.floor(np.maximum(np.maximum(a,b),c)[:2]),[W-1,H-1]).astype(int)
        if (hi<lo).any():continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;y=a[2]+(b[2]-a[2])*w1+(c[2]-a[2])*w2;m=(w1>=0)&(w2>=0)&(w1+w2<=1)&(y<Zb[Y,X])
        n=nr[tr[0]]+w1[m][:,None]*(nr[tr[1]]-nr[tr[0]])+w2[m][:,None]*(nr[tr[2]]-nr[tr[0]]);L=np.clip(n@np.array([.2,-.75,.6]),.12,1)
        co=np.array((225,225,230) if 'chrome' in tg[d['tag'][tr[0]]] else COL.get(g,(60,60,60)));Zb[Y[m],X[m]]=y[m];im[Y[m],X[m]]=co*L[:,None]
Image.fromarray(im.clip(0,255).astype('uint8')).save(out)
