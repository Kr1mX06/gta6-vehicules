# vue logo : gauche v10, droite v11 ; haut avant, bas arriere
import numpy as np,sys
from PIL import Image
X=np.array(Image.open('game/custom/i8v3/logo/logo_759.png').convert('RGB')).astype(float);H,W=X.shape[:2];out=np.zeros((1000,1000,3),np.uint8);C=dict(paint=(150,140,130),trim_a=(90,120,200),trim_b=(75,70,66),housing=(180,180,180))
for col,v in enumerate(('i8v10','i8v11')):
    G=f'game/custom/{v}/groups/'
    for row,(c,n) in enumerate((((0,2.2436,.3307),(0,.428,.904)),((0,-2.2112,.5084),(0,-.965,.262)))):
        c,n=np.array(c),np.array(n);n=n/np.linalg.norm(n);up=np.array([0,0,1.])-n*n[2];up/=np.linalg.norm(up);rt=np.cross(up,n);Z=np.full((500,500),-9.);im=np.zeros((500,500,3))
        for g in('paint','trim_a','trim_b','housing','badge'):
            h=np.load(G+g+'.npz',allow_pickle=True);p=h['pos'].astype(float)-c;T=h['idx'].reshape(-1,3);T=T[np.linalg.norm(p[T],axis=2).min(1)<.09];q=np.c_[p@rt,-(p@up)]/.14*500+250;d=p@n
            for f in T:
                a,b,e=q[f];x0,y0=np.maximum(np.floor(q[f].min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(q[f].max(0)),499).astype(int)
                if x1<x0 or y1<y0:continue
                xx,yy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));D=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
                if abs(D)<1e-6:continue
                w1=((xx-a[0])*(e[1]-a[1])-(e[0]-a[0])*(yy-a[1]))/D;w2=((b[0]-a[0])*(yy-a[1])-(xx-a[0])*(b[1]-a[1]))/D;w=np.stack([1-w1-w2,w1,w2],-1);z=w@d[f];k=(w>=-1e-6).all(-1)&(z>Z[yy,xx])&(z<.05)
                Z[yy[k],xx[k]]=z[k];nn=w[k]@h['nrm'][f].astype(float);l=.45+.55*np.clip(nn@n,0,1)
                if g=='badge':u=w[k]@h['uv'][f].astype(float);t=X[np.clip(((1-u[:,1]*2)*H).astype(int),0,H-1),np.clip((u[:,0]*2*W).astype(int),0,W-1)]
                else:t=np.array(C[g])[None]*np.ones((k.sum(),1))
                im[yy[k],xx[k]]=t*l[:,None]
        out[row*500:row*500+500,col*500:col*500+500]=im
Image.fromarray(out).save(sys.argv[1])
