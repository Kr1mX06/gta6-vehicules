"""profil.py <dossier groupes> <png> [y0 y1 z0 z1] : vue orthographique cote gauche, couleur par groupe, noir = trou traversant ; dessous : epaisseur x"""
import sys,glob,os,numpy as np;from PIL import Image
W,o=sys.argv[1:3];y0,y1,z0,z1=map(float,sys.argv[3:7]) if len(sys.argv)>3 else(-1.2,.8,.4,1.05);K=900
C=dict(paint=(215,175,30),trim_b=(60,170,80),trim_a=(170,80,200),glass=(70,150,220),trimdoor=(230,90,50));h,w=int((z1-z0)*K),int((y1-y0)*K);Z=np.full((h,w),-9.);im=np.full((h,w,3),15,np.uint8);tot={}
for n in C:
    f=f'{W}/{n}.npz'
    if not os.path.exists(f):continue
    d=np.load(f);T=d['pos'][d['idx'].astype(int)].astype(float);tg=np.array([str(t) for t in d['tags']])[d['tag'][d['idx'][:,0].astype(int)]]
    s=(T[...,0].max(1)>.35)&(T[...,1].max(1)>y0)&(T[...,1].min(1)<y1)&(T[...,2].max(1)>z0)&(T[...,2].min(1)<z1);T=T[s];tg=tg[s]
    for t,g in zip(T,tg):
        X=np.c_[(t[:,1]-y0)*K,(z1-t[:,2])*K];a,b=np.floor(X.min(0)).astype(int),np.ceil(X.max(0)).astype(int)+1;a=np.maximum(a,0);b=np.minimum(b,[w,h])
        if (b<=a).any():continue
        gx,gy=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1]));D=(X[1,1]-X[2,1])*(X[0,0]-X[2,0])+(X[2,0]-X[1,0])*(X[0,1]-X[2,1])
        if abs(D)<1e-9:continue
        l=((X[1,1]-X[2,1])*(gx-X[2,0])+(X[2,0]-X[1,0])*(gy-X[2,1]))/D;m=((X[2,1]-X[0,1])*(gx-X[2,0])+(X[0,0]-X[2,0])*(gy-X[2,1]))/D;x=l*t[0,0]+m*t[1,0]+(1-l-m)*t[2,0];q=(l>=0)&(m>=0)&(l+m<=1)&(x>Z[a[1]:b[1],a[0]:b[0]])
        Z[a[1]:b[1],a[0]:b[0]][q]=x[q];c=np.array(C[n]);c=c*(1 if 'door' in g else .6);im[a[1]:b[1],a[0]:b[0]][q]=c
Image.fromarray(im).save(o);print(w,h)
