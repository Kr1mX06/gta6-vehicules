"""zebre.py <voiture> <png> [groups] [y0 y1] : reflets zebres (normales lissees) cote gauche + dessus, avant (.avant_nrm) en haut, apres en bas"""
import sys,os,numpy as np;from PIL import Image
v,o=sys.argv[1:3];g=sys.argv[3] if len(sys.argv)>3 else 'groups';W=('../i8v11' if v=='bmw' else v)+'/'+g+'/';y0,y1=map(float,sys.argv[4:6]) if len(sys.argv)>5 else(-2.4,2.4);K=1300/(y1-y0)
def ch(suf):
    P=[];N=[];C=[]
    for n,c in(('paint',(1,.8,.35)),('paintdoor',(1,.8,.35)),('trim_b',(.55,.6,.65)),('trimdoor',(.55,.6,.65)),('glass',(.5,.75,1))):
        f=W+n+'.npz'
        if not os.path.exists(f):continue
        with open(f+suf if os.path.exists(f+suf) else f,'rb') as h:d=np.load(h);I=d['idx'].astype(int);P.append(d['pos'][I].astype(float));N.append(d['nrm'][I].astype(float))
        C.append(np.tile(c,(len(I),1)))
    return np.concatenate(P),np.concatenate(N),np.concatenate(C)
def rend(T,N,C,ax):
    # ax 0 : vue de cote gauche (regard +x) ; 2 : vue de dessus
    if ax==0:X=np.stack([(T[...,1]-y0)*K,(1.1-T[...,2])*K],2);D=-T[...,0];h=int(1.45*K);V=np.array([1.,0,0])
    else:X=np.stack([(T[...,1]-y0)*K,(T[...,0]+1.05)*K],2);D=T[...,2];h=int(1.05*K);V=np.array([0,0,-1.])
    w=int((y1-y0)*K);Z=np.full((h,w),-9.);B=np.zeros((h,w,3));Cc=np.zeros((h,w,3));f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=(f@V<0);X,D,N,C=X[k],D[k],N[k],C[k]
    for x,d,n,c in zip(X,D,N,C):
        a=np.maximum(np.floor(x.min(0)).astype(int),0);b=np.minimum(np.ceil(x.max(0)).astype(int)+1,[w,h])
        if (b<=a).any():continue
        q=(x[1,1]-x[2,1])*(x[0,0]-x[2,0])+(x[2,0]-x[1,0])*(x[0,1]-x[2,1])
        if abs(q)<1e-9:continue
        gx,gy=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1]));l=((x[1,1]-x[2,1])*(gx-x[2,0])+(x[2,0]-x[1,0])*(gy-x[2,1]))/q;m=((x[2,1]-x[0,1])*(gx-x[2,0])+(x[0,0]-x[2,0])*(gy-x[2,1]))/q;r=1-l-m;z=l*d[0]+m*d[1]+r*d[2];s=(l>=0)&(m>=0)&(r>=0);u=slice(a[1],b[1]),slice(a[0],b[0]);s&=z>Z[u];Z[u][s]=z[s];B[u][s]=(l[...,None]*n[0]+m[...,None]*n[1]+r[...,None]*n[2])[s];Cc[u][s]=c
    n=B/(np.linalg.norm(B,axis=2)[...,None]+1e-9);R=V-2*(n@V)[...,None]*n;t=R[...,2]*7 if ax==0 else R[...,1]*7+R[...,0]*3;L=.25+.75/(1+np.exp(-12*np.sin(t*2.2)));im=(Cc*L[...,None]*255).astype('u1');im[Z<-8]=15;return im
A=[rend(*ch(s),ax) for s in('.avant_nrm','') for ax in(0,2)];Image.fromarray(np.vstack([A[0],A[2],A[1],A[3]])).save(o)
