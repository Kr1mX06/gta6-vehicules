# blason vu de face depuis donnees finales + texture finale + relief : vue_blason.py <raw> <texture> <relief> <sortie>
import sys;sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research');import vehfmt as V,numpy as np
from PIL import Image
c=V.load(sys.argv[1]);g=[g for m in c.models if m.index==1 and not m.level for g in m.geometries if g.index==4][0]
p=g.positions().astype(float);t=np.array(g.triangles).reshape(-1,3);uv=np.frombuffer(np.array(g.elements(28)).reshape(g.count,-1).astype(np.uint8)[:,:4].tobytes(),np.int16).reshape(-1,2)/8192
print('uv',uv.min(0),uv.max(0));n=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]).sum(0);n/=np.linalg.norm(n);n*=np.sign(n[2]) or 1;r=np.array([-1.,0,0]);h=np.cross(n,r);h*=np.sign(h[2]) or 1
q=np.c_[p@r,p@h];lo,hi=q.min(0),q.max(0);s=560/(hi-lo).max();q=(q-lo)*s+20;q[:,1]=600-q[:,1];d=p@n
out=np.full((620,1240,3),60,np.uint8);T=[np.array(Image.open(f).convert('RGB')) for f in sys.argv[2:4]];Z=np.full((620,620),-9.)
for f in t:
    a,b,e=q[f];x0,y0=np.floor(q[f].min(0)).astype(int);x1,y1=np.ceil(q[f].max(0)).astype(int);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));D=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-6:continue
    w1=((X-a[0])*(e[1]-a[1])-(e[0]-a[0])*(Y-a[1]))/D;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;w0=1-w1-w2;z=w0*d[f[0]]+w1*d[f[1]]+w2*d[f[2]];k=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(z>Z[Y,X]);Z[Y[k],X[k]]=z[k]
    U=w0[...,None]*uv[f[0]]+w1[...,None]*uv[f[1]]+w2[...,None]*uv[f[2]]
    for i,A in enumerate(T):
        H,W=A.shape[:2];out[Y[k],X[k]+620*i]=A[(np.mod(U[k][:,1],1)*H).astype(int)%H,(np.mod(U[k][:,0],1)*W).astype(int)%W]
Image.fromarray(out).save(sys.argv[4])
