import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,ouvre as O;from PIL import Image
G='../i8v11/groups/';COL=dict(housing=(150,150,160),lamps=(255,150,40),trim_a=(30,30,30),trim_b=(45,45,45),paint=(70,110,200),glass=(60,90,90),badge=(230,230,230))
Ts=[];C=[]
for f,c in COL.items():
    x=np.load(G+f+'.npz');p=x['pos'].astype(float)[x['idx'].astype(int).reshape(-1,3)];k=p.mean(1)[:,1]<-1.2;Ts.append(p[k]);C.append(np.tile(c,(k.sum(),1)))
d=np.load(G+'lens_r.npz');p=d['pos'].astype(float)[d['idx'].astype(int).reshape(-1,3)];c=p.mean(1);z=p[:,:,2];k=(c[:,1]<-1)&(c[:,2]>.45);bas=(c[:,1]<-1)&~k
I=[]
for e,a,fv in(((-1.0,-3.2,.8),(-.57,-2.0,.56),24),((0,-3.6,.8),(0,-2.1,.5),50)):
    for L in(None,k,k|bas):
        T=np.concatenate(Ts+([] if L is None else [p[L]]));CC=np.concatenate(C+([] if L is None else [np.tile((230,30,30),(L.sum(),1))])).astype(float)
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);s=((T.mean(1)-np.array(e))*n).sum(1)<0;sh=.55+.45*abs(n[:,2])/(np.linalg.norm(n,axis=1)+1e-12);I.append(O.raster(T[s],(CC*sh[:,None])[s],np.array(e),np.array(a),fv,640,420))
Image.fromarray(np.vstack([np.hstack(I[:3]),np.hstack(I[3:])])).save(sys.argv[1])
