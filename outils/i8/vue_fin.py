# logo avant/arriere depuis donnees finales : vue_fin.py <sortie>
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
from PIL import Image
X=np.array(Image.open('game/custom/i8v3/logo/logo_759.png').convert('RGB'));H,W=X.shape[:2];out=np.zeros((1000,1000,3),np.uint8)
for col,q in enumerate(('hi','mid')):
    c=V.load('game/custom/i8v11/fen/'+q)
    for row,(o,n) in enumerate((((0,2.2436,.3307),(0,.428,.904)),((0,-2.2112,.5084),(0,-.965,.262)))):
        o=np.array(o);n=np.array(n);n/=np.linalg.norm(n);up=np.array([0,0,1.])-n*n[2];up/=np.linalg.norm(up);rt=np.cross(up,n);Z=np.full((500,500),-9.);im=np.zeros((500,500,3),np.uint8)
        for m in c.models:
            if m.level:continue
            for g in m.geometries:
                if g.count<3:continue
                p=g.positions().astype(float)-[o[0],o[1]*.9832+.0067,(o[2]-.348)*.9832+.0521] if 0 else g.positions().astype(float)-o;T=np.array(g.triangles).reshape(-1,3);T=T[np.linalg.norm(p[T],axis=2).min(1)<.09]
                if not len(T):continue
                b=(m.index,g.index)==(1,3);uv=np.frombuffer(np.array(g.elements(28)).reshape(g.count,-1).astype(np.uint8)[:,:4].tobytes(),np.int16).reshape(-1,2)/8192 if b else None
                if b:print(q,row,len(T),'uv',uv[T].min((0,1)),uv[T].max((0,1)))
                s=np.c_[p@rt,-(p@up)]/.14*500+250;d=p@n;k0=(m.index*37+g.index*53)%90+70
                for f in T:
                    A,B,C=s[f];x0,y0=np.maximum(np.floor(s[f].min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(s[f].max(0)),499).astype(int)
                    if x1<x0 or y1<y0:continue
                    xx,yy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));D=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
                    if abs(D)<1e-6:continue
                    w1=((xx-A[0])*(C[1]-A[1])-(C[0]-A[0])*(yy-A[1]))/D;w2=((B[0]-A[0])*(yy-A[1])-(xx-A[0])*(B[1]-A[1]))/D;w=np.stack([1-w1-w2,w1,w2],-1);z=w@d[f];k=(w>=-1e-6).all(-1)&(z>Z[yy,xx])&(z<.05);Z[yy[k],xx[k]]=z[k]
                    if b:u=w[k]@uv[f];im[yy[k],xx[k]]=X[np.clip((u[:,1]*H).astype(int),0,H-1),np.clip((u[:,0]*W).astype(int),0,W-1)]
                    else:im[yy[k],xx[k]]=k0
        out[row*500:row*500+500,col*500:col*500+500]=im
Image.fromarray(out).save(sys.argv[1])
