import sys,numpy as np;sys.path.insert(0,'game/custom/i8v13');import zones_ar as Z;from PIL import Image
T,N,K,_=Z.tout('groups');q=T.mean(1);m=(T[...,1].min(1)<-.45)&(T[...,2].max(1)>.05);T=T[m];K=[k for k,z in zip(K,m) if z]
v=np.array([k[1]=='glass' for k in K]);r=np.array([k==('trim_b','black') for k in K]);r2=np.array([k[0]!='trim_b' and k[1]=='black' for k in K])
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;R=[]
for dv,W in(((0,.75,-.65),820),((-.55,.7,-.45),820)):
    I=Z.raster(T,np.ones(len(T),bool),dv,W);s=.4+.6*abs(n@np.array([.3,-.6,.74]));C=np.full((len(T),3),150.);C[r]=(230,40,40);C[r2]=(230,150,30);C[v]=(60,110,240);O=np.zeros(I.shape+(3,),'u1');k=I>=0;O[k]=(C*s[:,None])[I[k]];R.append(Image.fromarray(O))
    print('px rouge',int(r[I[k]].sum()),'bleu',int(v[I[k]].sum()))
w=Image.new('RGB',(sum(i.width for i in R)+10,max(i.height for i in R)));x=0
for i in R:w.paste(i,(x,0));x+=i.width+10
w.save(__import__('os').path.expanduser('~/vimod_essais/sup/ar3.png'))
