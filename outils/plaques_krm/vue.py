# vue arriere (orthographique) des archives finies : gris = carrosserie, image = emplacement logos
import sys,numpy as np;import paq,surf;from PIL import Image
IM=dict(rs6=405,m5=101,tempesta=392,bmw=759,porsche=601);v,q=sys.argv[1:3]
c,g,_=paq.charge(v,q);im=np.asarray(Image.open(f'img/{IM[v]}_v17.png').convert('RGB')).astype(float);px=.0025
X0,X1,Z0,Z1=-.75,.75,-.32,.62;W,Hh=int((X1-X0)/px),int((Z1-Z0)/px);zb=np.full((Hh,W),9.);o=np.full((Hh,W,3),255.)
for m in c.models:
    if m.level:continue
    for G in m.geometries:
        P=G.positions();T=np.array(G.triangles).reshape(-1,3);ecu=G.data_at==g.data_at;t=P[T]
        k=(t[...,1].min(1)<-1.3)&(t[...,0].max(1)>X0)&(t[...,0].min(1)<X1);T=T[k];t=t[k]
        if ecu:
            f8=G.channels[28].size==8;U=(G.elements(28).copy().view('<f4') if f8 else G.elements(28).copy().view('<i2')/8192.).reshape(G.count,-1)[:,:2]
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ln=np.linalg.norm(n,axis=1)+1e-15;s=-n[:,1]/ln;z_=n[:,2]/ln
        for i in np.where((ln>1e-9)&(s>.02 if ecu else abs(s)>.02))[0]:
            a=t[i];x=(a[:,0]-X0)/px;y=(Z1-a[:,2])/px;x0,x1=max(int(x.min()),0),min(int(x.max())+1,W-1);y0,y1=max(int(y.min()),0),min(int(y.max())+1,Hh-1)
            if x1<x0 or y1<y0:continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);D=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
            if abs(D)<1e-9:continue
            w1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/D;w2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/D;ok=(w1>=0)&(w2>=0)&(w1+w2<=1)
            yy=a[0,1]+w1*(a[1,1]-a[0,1])+w2*(a[2,1]-a[0,1]);S=zb[y0:y1+1,x0:x1+1];ok&=yy<S
            if not ok.any():continue
            S[ok]=yy[ok]
            if ecu:
                u=U[T[i]];uu=u[0]+w1[...,None]*(u[1]-u[0])+w2[...,None]*(u[2]-u[0]);co=im[np.clip((uu[...,1]*im.shape[0]).astype(int),0,im.shape[0]-1),np.clip((uu[...,0]*im.shape[1]).astype(int),0,im.shape[1]-1)];o[y0:y1+1,x0:x1+1][ok]=co[ok]
            else:o[y0:y1+1,x0:x1+1][ok]=60+110*abs(s[i])*(.75+.25*z_[i])-(25 if G.shader_hash==0xFA9CC069 else 0)
Image.fromarray(np.uint8(np.clip(o,0,255))).save(f'img/vue_{v}_{q}.png')
