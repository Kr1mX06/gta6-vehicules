"""vernis_coffre.py <groups|groups_mid> : vernis (couche verre +1,5 mm, comme toit) sur faces noires exterieures arriere BMW : contour lunette, bandeau autour rond."""
import sys,os,shutil,numpy as np;sys.path.insert(0,'game/custom/i8v13');import zones_ar as Z
g=sys.argv[1];W=f'game/custom/i8v11/{g}/';A=W+'glass_avant_coffre.npz'
if not os.path.exists(A):shutil.copy2(W+'glass.npz',A)
G=dict(np.load(A));b=np.load(W+'trim_b_avant_coffre.npz');I=b['idx'].astype(int);P=b['pos'][I].astype(float);M=b['nrm'][I].astype(float);q=P.mean(1);m=M.mean(1);m/=np.linalg.norm(m,axis=1)[:,None]+1e-9
c=np.flatnonzero((b['tag'][I[:,0]]==b['tags'].tolist().index('black@b.bodyshell'))&(q[:,1]<-.5)&(q[:,1]>-2.3)&(q[:,2]>.15))
T,N,K,_=Z.tout(g);verre=np.array([k[1]=='glass' for k in K]);z=~verre&(T[...,1].min(1)<-.35)&(T[...,2].max(1)>.1);T=np.r_[T[z&~np.array([k==('trim_b','black') for k in K])],P[(b['tag'][I[:,0]]==b['tags'].tolist().index('black@b.bodyshell'))&(q[:,1]<-.3)]]
vu=np.zeros(len(c),bool)
for d in((0,.55,-.83),(0,.95,-.3),(.6,.6,-.5),(-.6,.6,-.5),(.25,.85,-.45),(-.25,.85,-.45)):
    d=np.array(d);d=d/np.linalg.norm(d);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);X=T@r;Y=T@u;D=T@d;z=330;x0,y0=X.min(),Y.min();B=np.full((int((Y.max()-y0)*z)+3,int((X.max()-x0)*z)+3),9e9);x=(X-x0)*z;y=(Y-y0)*z
    de=(x[:,1]-x[:,0])*(y[:,2]-y[:,0])-(x[:,2]-x[:,0])*(y[:,1]-y[:,0])
    for t in np.flatnonzero(abs(de)>1e-6):
        xa,ya=x[t],y[t];a0,a1,b0,b1=int(np.ceil(xa.min())),int(xa.max()),int(np.ceil(ya.min())),int(ya.max())
        if a1<a0 or b1<b0:continue
        gx=np.arange(a0,a1+1)[None];gy=np.arange(b0,b1+1)[:,None];w1=((gx-xa[0])*(ya[2]-ya[0])-(xa[2]-xa[0])*(gy-ya[0]))/de[t];w2=((xa[1]-xa[0])*(gy-ya[0])-(gx-xa[0])*(ya[1]-ya[0]))/de[t]
        ok=(w1>=0)&(w2>=0)&(w1+w2<=1);dd=D[t][0]+w1*(D[t][1]-D[t][0])+w2*(D[t][2]-D[t][0]);S=B[b0:b1+1,a0:a1+1];np.minimum(S,np.where(ok,dd,9e9),out=S)
    f=m[c]@d<-.08;h=q[c];i=((h@u-y0)*z).round().astype(int);j=((h@r-x0)*z).round().astype(int);pente=1/np.clip(-(m[c]@d),.15,1);vu|=f&(h@d<=B[i,j]+.002+.003*pente)
s=c[vu];print(g,'noires arriere',len(c),'vues',len(s))
# deja verni par toit : meme centre a 1,5 mm
ga=G['pos'][G['idx'].astype(int)].astype(float).mean(1);cell=lambda p:set(map(tuple,np.round(p/.0005).astype(int)));deja=cell(np.concatenate([ga+np.array(o)*.0005 for o in np.ndindex(3,3,3)]-np.array(0)) if 0 else ga)
n=q[s]+m[s]*.0015;D2=np.array([np.min(((ga-p)**2).sum(1)) for p in n]);s=s[D2>.0004**2];print('nouvelles',len(s))
np.save(f'game/custom/i8v13/verni_{g}.npy',s)
