# vue arriere : numero de piece la plus dehors + pieces a moins de 12 mm dessous. arriere.py <raw> <sortie.png>
import sys;sys.path.insert(0,'tools/research');import vehfmt as V,numpy as np
from PIL import Image
c=V.load(sys.argv[1]);R=500;x0,x1,z0,z1=-1,1,-.35,.75;W,H=int((x1-x0)*R),int((z1-z0)*R);L=[]
for m in c.models:
    if m.level:continue
    for g in m.geometries:
        if g.count<3:continue
        p=g.positions().astype(float);t=np.array(g.triangles).reshape(-1,3)
        if p[:,1].min()>-1.6:continue
        Z=np.full((H,W),9.)
        for f in p[t]:
            if f[:,1].min()>-1.6:continue
            q=np.c_[(f[:,0]-x0)*R,(z1-f[:,2])*R];a,b,e=q;D=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
            if abs(D)<1e-9:continue
            X0,Y0=np.maximum(np.ceil(q.min(0)),0).astype(int);X1,Y1=np.minimum(np.floor(q.max(0)),[W-1,H-1]).astype(int)
            if X1<X0 or Y1<Y0:continue
            X,Y=np.meshgrid(np.arange(X0,X1+1),np.arange(Y0,Y1+1));w1=((X-a[0])*(e[1]-a[1])-(e[0]-a[0])*(Y-a[1]))/D;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;k=(w1>=0)&(w2>=0)&(w1+w2<=1)
            y=f[0,1]*(1-w1-w2)+f[1,1]*w1+f[2,1]*w2;Z[Y[k],X[k]]=np.minimum(Z[Y[k],X[k]],y[k])
        if (Z<9).any():L.append((f'{m.index}.{g.index}',hex(g.shader_hash),Z))
S=np.stack([l[2] for l in L]);T=S.min(0);I=S.argmin(0);rng=np.random.RandomState(4);C=rng.randint(60,255,(len(L),3)).astype('uint8');im=C[I];im[T>8]=0
print('zone panneau x -.75..-.35 et .35...75, z .15...45')
sl=np.s_[int((z1-.5)*R):int((z1-.12)*R)]
for i,l in enumerate(L):
    n=((I==i)&(T<8));d=(S[i]-T);u=(d>0)&(d<.012)&(S[i]<8)
    if n[sl].sum()+u[sl].sum()>3:
        ys,xs=np.where((n|u)[sl]);print(l[0],l[1],'devant',int(n[sl].sum()),'dessous<12mm',int(u[sl].sum()),'x',round(xs.min()/R+x0,2),round(xs.max()/R+x0,2),'z',round(.5-ys.max()/R,2),round(.5-ys.min()/R,2),C[i].tolist())
Image.fromarray(im).save(sys.argv[2])
