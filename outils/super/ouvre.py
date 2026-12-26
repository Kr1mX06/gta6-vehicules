"""ouvre.py <voiture> <sortie.png> : dessine modele FINI (fen/hi) ouvrants fermes puis ouverts, couleur par os/emplacement"""
import sys,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V;from PIL import Image
def mats(c,rot={}):
    W=[]
    for b in c.bones:
        x,y,z,w=b.rotation;M=np.eye(4);M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];M[:3,3]=b.translation
        M=M if b.parent<0 else W[b.parent]@M
        if b.name in rot:
            a,d=rot[b.name];d=np.radians(d);C,S=np.cos(d),np.sin(d);R=np.eye(4);i,j=[(1,2),(2,0),(0,1)][a];R[i,i]=R[j,j]=C;R[i,j]=-S;R[j,i]=S;T=np.eye(4);T[:3,3]=M[:3,3];U=np.eye(4);U[:3,3]=-M[:3,3];M=T@R@U@M
        W.append(M)
    return np.array(W)
def tris(c,rot):
    A=mats(c);B=mats(c,rot);D=B@np.linalg.inv(A);O=[]
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4:continue
            P=np.c_[g.positions(),np.ones(g.count)];J=g.joints()
            if J is None:continue
            b=np.array([f(int(k)) for k in J[:,0]]);Q=np.einsum('nij,nj->ni',D[b],P)[:,:3];T=np.array(g.triangles).reshape(-1,3)
            O+=[(Q[T],b[T[:,0]],np.full(len(T),M.index*100+g.index))]
    return [np.concatenate(x) for x in zip(*O)]
def raster(T,C,eye,at,fov,W,H):
    f=np.array(at,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W/2/np.tan(np.radians(fov/2))
    X=T-eye;z=X@f;m=(z>.05).all(1);X,z,C=X[m],z[m],C[m];x=W/2+k*(X@r)/z;y=H/2-k*(X@u)/z;n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;s=.35+.65*abs(n@np.array([.35,-.5,.79]))
    Z=np.full((H,W),1e9);I=np.zeros((H,W,3),'u1')+20
    for a,b,q,c in zip(x,y,z,C*s[:,None]):
        x0,x1=max(0,int(a.min())),min(W-1,int(a.max())+1);y0,y1=max(0,int(b.min())),min(H-1,int(b.max())+1)
        if x0>x1 or y0>y1:continue
        d=(b[1]-b[2])*(a[0]-a[2])+(a[2]-a[1])*(b[0]-b[2])
        if abs(d)<1e-9:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));l=((b[1]-b[2])*(gx-a[2])+(a[2]-a[1])*(gy-b[2]))/d;t=((b[2]-b[0])*(gx-a[2])+(a[0]-a[2])*(gy-b[2]))/d;o=1-l-t
        k=(l>=-1e-6)&(t>=-1e-6)&(o>=-1e-6);w=1/(l/q[0]+t/q[1]+o/q[2]+1e-12);v=Z[y0:y1+1,x0:x1+1];k&=(w<v);v[k]=w[k];I[y0:y1+1,x0:x1+1][k]=c
    return I
COL={'bodyshell':(120,125,135),'chassis':(80,80,90),'interior':(90,75,60),'bonnet_mesh':(255,170,0),'boot_mesh':(0,200,120),'door_dside_f':(60,130,255),'door_pside_f':(60,130,255),'doorcard_dside_f':(200,60,255),'doorcard_pside_f':(200,60,255),'steeringwheel':(255,40,40)}
if __name__=='__main__':
    v,out=sys.argv[1:3];c=V.load(f'game/custom/super/{v}/fen/hi');L=[]
    for rot in({},{'bonnet':(0,-50),'boot':(0,50)}):
        T,b,s=tris(c,rot);C=np.array([COL.get(c.bone_name(int(k)),(150,150,150)) for k in b],float);C[(s==1)|(s==0)]*=.75
        C[(s==100)]=C[(s==100)]*.6+[90,90,0]
        for e in((1.6,-4.0,2.0),(-3.2,2.2,1.9)):L.append(raster(T,C,np.array(e),(0,-1.2 if e[1]<0 else 1,.4),40,900,560))
    Image.fromarray(np.vstack([np.hstack(L[:2]),np.hstack(L[2:])])).save(out)
