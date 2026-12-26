"""voir_ecu.py <ecu.npz> <atlas> <png> x,y,z,nx,ny,nz ... : dessin a plat des logos"""
import sys,numpy as np;from PIL import Image
im=np.asarray(Image.open(sys.argv[2]).convert('RGB'));H=len(im);d=np.load(sys.argv[1]);P,I,U=d['pos'],d['idx'],d['uv'];o=[]
for a_ in sys.argv[4:]:
    a_=np.array(list(map(float,a_.split(','))));c,ax=a_[:3],a_[3:]/np.linalg.norm(a_[3:]);x=np.cross([0,0,1.],ax);x/=np.linalg.norm(x);y=np.cross(ax,x);S=460;Z=np.full((S,S),-9.);O=np.zeros((S,S,3),np.uint8)+60;q=P-c;s=S/float(__import__('os').environ.get('LARGE','.115'));X=np.stack([q@x*s+S/2,S/2-q@y*s],1);D=q@ax
    for t in I:
        a,b,e=X[t];dd=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
        if abs(dd)<1e-9:continue
        x0,y0=np.floor(X[t].min(0)).astype(int).clip(0,S-1);x1,y1=np.ceil(X[t].max(0)).astype(int).clip(0,S-1);gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((gx-a[0])*(e[1]-a[1])-(e[0]-a[0])*(gy-a[1]))/dd;v=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/dd;w=1-u-v;k=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6);z=w*D[t[0]]+u*D[t[1]]+v*D[t[2]];R=(slice(y0,y1+1),slice(x0,x1+1));k&=z>Z[R]
        uv=w[...,None]*U[t[0]]+u[...,None]*U[t[1]]+v[...,None]*U[t[2]];px=im[((1-uv[...,1])*H).astype(int).clip(0,H-1),(uv[...,0]*H).astype(int).clip(0,H-1)];Z[R][k]=z[k];O[R][k]=px[k]
    o.append(O)
Image.fromarray(np.hstack(o)).save(sys.argv[3])
