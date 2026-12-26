# seuil_911.py : plaques de seuil "911 Carrera S" (porte ouverte) : groupe ecu Porsche (emplacement 1.3, os par sommet) + zone libre de l'image #601
import numpy as np,sys;from PIL import Image,ImageFilter
W='game/custom/porsche/';d=np.load(W+'logo_cote.npz');S=.9861;P=d['coteP']*[-100,-100,100]*S+[0,-.01671,-.41112];U=d['coteU'].copy()
L=Image.open(W+'src/modele/T_Logo_D.png').convert('RGB');w,h=L.size;u0,u1,v0,v1=U[...,0].min(),U[...,0].max(),1-U[...,1].max(),1-U[...,1].min();c=L.crop((round(u0*w),round(v0*h),round(u1*w),round(v1*h)))
X,Y,BW,BH=440,432,520,65;c=c.transpose(Image.TRANSPOSE).resize((BW,BH),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2));g=np.asarray(c.convert('L')).astype(float);f=np.median(g);m=1/(1+np.exp(-(g-(f+13))/3));o=np.uint8(np.clip(36*(1-m)+224*m,0,255))
T=Image.open(sys.argv[1]).convert('RGB');assert T.size==(1024,512);T.paste(Image.merge('RGB',[Image.fromarray(o)]*3),(X,Y));T.save('game/custom/i8v13/601.png')
s=(X+((1-U[...,1])-v0)/(v1-v0)*BW)/1024;t=(Y+(U[...,0]-u0)/(u1-u0)*BH)/512
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n=np.repeat(n[:,None],3,1).reshape(-1,3);p=P.reshape(-1,3);_,k,r=np.unique(np.c_[p.round(5),s.ravel().round(4),t.ravel().round(4)],axis=0,return_index=True,return_inverse=True);r=r.ravel();N=np.zeros((len(k),3));np.add.at(N,r,n);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;q=p[k]+N*.0012
uv=np.c_[s.ravel()[k],1-t.ravel()[k]];I=r.reshape(-1,3);print('sommets',len(k),'tri',len(I),'z normales',N[:,2].min().round(2),q.min(0).round(3),q.max(0).round(3))
for G in('groups','groups_mid'):np.savez(W+G+'/ecu.npz',pos=q.astype('f4'),nrm=N.astype('f4'),uv=uv.astype('f4'),tag=np.zeros(len(k),'u1'),tags=np.array(['ecu@b.bodyshell']),idx=I.astype('u4'))
