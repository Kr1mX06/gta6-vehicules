import sys,glob,os,numpy as np
# zone.py <dossier> x0 x1 y0 y1 z0 : matieres vues du ciel dans une zone
W=sys.argv[1];x0,x1,y0,y1,z0=map(float,sys.argv[2:7]);T=[];N=[];K=[]
for f in sorted(glob.glob(W+'/*.npz')):
    d=dict(np.load(f)) 
    if 'tags' not in d:continue
    I=d['idx'].astype(int);T.append(d['pos'][I]);N.append(d['nrm'][I]);K+=[os.path.basename(f)[:-4]+' '+str(d['tags'][t]) for t in d['tag'][I[:,0]]]
T=np.concatenate(T).astype(float);N=np.concatenate(N).astype(float);K=np.array(K);import os as _o
V=_o.environ.get('COTE')
if V:q=float(V);T=np.stack([T[...,1],T[...,2],T[...,0]*q],-1);N=np.stack([N[...,1],N[...,2],N[...,0]*q],-1)
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-15;n*=np.sign((n*N.mean(1)).sum(1))[:,None]
H={};g=.01
c=T.mean(1);s=np.flatnonzero((c[:,0]>x0-.3)&(c[:,0]<x1+.3)&(c[:,1]>y0-.3)&(c[:,1]<y1+.3)&(T[...,2].max(1)>z0)&(n[:,2]>.15))
for i in s:
    a,b,e=T[i][:,:2];D=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-12:continue
    lo=np.floor(T[i][:,:2].min(0)/g).astype(int);hi=np.ceil(T[i][:,:2].max(0)/g).astype(int);X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)*g,np.arange(lo[1],hi[1]+1)*g);w1=((X-a[0])*(e[1]-a[1])-(e[0]-a[0])*(Y-a[1]))/D;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;k=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6)&(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
    for x,y,u,v in zip(X[k],Y[k],w1[k],w2[k]):
        z=T[i][0,2]*(1-u-v)+T[i][1,2]*u+T[i][2,2]*v;q=(round(x/g),round(y/g))
        if q not in H or H[q][0]<z:
            m=N[i][0]*(1-u-v)+N[i][1]*u+N[i][2]*v;m/=np.linalg.norm(m)+1e-9;H[q]=(z,i,float(np.degrees(np.arccos(min(1,m@n[i])))))
I=np.array([h[1] for h in H.values()]);E=np.array([h[2] for h in H.values()]);
for t in sorted(set(K[I]),key=lambda t:-(K[I]==t).sum()):
    s=K[I]==t;print(f'{s.sum()*g*g:.3f} m2 {t} | ecart normale moyen {E[s].mean():.1f} deg, >15deg {100*(E[s]>15).mean():.0f}% | {len(set(I[s]))} tri')
if len(sys.argv)>7:
    from PIL import Image
    C={'glass':(90,150,255),'paint paint':(200,60,40),'paint black':(60,60,60),'trim_b':(240,200,0),'ecran':(0,220,120),'ecu':(255,0,255),'miroir':(0,255,255),'accent':(255,150,0),'trimdoor':(240,200,0),'trim_c':(200,240,0),'lens':(255,120,200),'lamps':(255,255,255)}
    im=np.full((int((y1-y0)/g)+3,int((x1-x0)/g)+3,3),255,np.uint8)
    for (a,b),h in H.items():
        c=next((v for k_,v in C.items() if k_ in K[h[1]]),(160,160,160));f=.35+.65*max(0,1-h[2]/30);im[im.shape[0]-1-(b-round(y0/g)),a-round(x0/g)]=[int(x*f) for x in c]
    Image.fromarray(im).resize((im.shape[1]*4,im.shape[0]*4),0).save(sys.argv[7])
