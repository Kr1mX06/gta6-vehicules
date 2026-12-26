import numpy as np,glob,os;from PIL import Image,ImageDraw
def tout(g):
    T=[];N=[];K=[];Z=[]
    for f in sorted(glob.glob(f'game/custom/i8v11/{g}/*.npz')):
        n=os.path.basename(f)[:-4]
        if 'avant' in n or n in('badge_v11',):continue
        d=dict(np.load(f))
        if 'tags' not in d:continue
        I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));N.append(d['nrm'][I].astype(float));K+=[(n,str(d['tags'][k]).split('@')[0]) for k in d['tag'][I[:,0]]];Z.append(np.arange(len(I)))
    return np.concatenate(T),np.concatenate(N),K,np.concatenate(Z)
def morceaux(T):
    _,k=np.unique(T.reshape(-1,3).round(4),axis=0,return_inverse=True);k=k.reshape(-1,3);lab=np.arange(k.max()+1)
    while 1:
        m=lab[k].min(1);o=lab.copy();[np.minimum.at(lab,k[:,j],m) for j in range(3)]
        if (o==lab).all():return lab[k[:,0]]
def vue(T,dirv,W=1100,box=((-.95,.95),(-2.4,-.6))):
    d=np.array(dirv,float);d/=np.linalg.norm(d);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);X=T@r;Y=T@u;D=T@d;return X,Y,D
def raster(T,sel,dirv,W=1100):
    X,Y,D=vue(T,dirv);a=np.flatnonzero(sel);x0,x1,y0,y1=X[a].min(),X[a].max(),Y[a].min(),Y[a].max();z=(W-10)/(x1-x0);H=int((y1-y0)*z)+10;B=np.full((H,W),9e9);I=np.full((H,W),-1)
    for t in range(len(T)):
        x=(X[t]-x0)*z+5;y=(y1-Y[t])*z+5
        a0,a1=max(int(x.min()),0),min(int(x.max())+1,W-1);b0,b1=max(int(y.min()),0),min(int(y.max())+1,H-1)
        if a0>a1 or b0>b1:continue
        de=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(de)<1e-9:continue
        gx,gy=np.meshgrid(np.arange(a0,a1+1),np.arange(b0,b1+1));w1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/de;w2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/de;ok=(w1>=0)&(w2>=0)&(w1+w2<=1)
        dd=D[t][0]+w1*(D[t][1]-D[t][0])+w2*(D[t][2]-D[t][0]);S=B[b0:b1+1,a0:a1+1];ok&=dd<S;S[ok]=dd[ok];I[b0:b1+1,a0:a1+1][ok]=t
    return I
if __name__=='__main__':
    T,N,K,Z=tout('groups');q=T.mean(1);noir=np.array([k==('trim_b','black') for k in K]);verre=np.array([k[1]=='glass' for k in K]);zone=(q[:,1]<-.7)&(q[:,2]>.2)
    m=zone&~verre;ix=np.flatnonzero(m);L=np.full(len(T),-1);L[noir&zone]=morceaux(T[noir&zone]);I=raster(T[ix],np.ones(len(ix),bool),(0,.75,-.65));rng=np.random.default_rng(3);C={l:rng.integers(70,255,3) for l in np.unique(L)};O=np.zeros(I.shape+(3,),'u1')
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;s=.45+.55*abs(n@np.array([.3,-.6,.74]))
    vis=np.zeros(len(T),int);np.add.at(vis,ix[I[I>=0]],1)
    for y in range(I.shape[0]):
        for x in np.flatnonzero(I[y]>=0):
            t=ix[I[y,x]];O[y,x]=np.array(C[L[t]] if L[t]>=0 else (60,60,60))*s[t]
    im=Image.fromarray(O);d=ImageDraw.Draw(im)
    for l in np.unique(L[L>=0]):
        v=(L==l)
        if vis[v].sum()>1500:
            yy,xx=np.nonzero(np.isin(I,np.flatnonzero(np.isin(ix,np.flatnonzero(v)))));d.text((np.median(xx),np.median(yy)),str(l),fill='white');print(l,'tri',v.sum(),'pixels',vis[v].sum(),T[v].reshape(-1,3).min(0).round(2),T[v].reshape(-1,3).max(0).round(2))
    im.save(__import__('os').path.expanduser('~/vimod_essais/sup/ar.png'))
