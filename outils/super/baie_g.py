"""baie_g.py <dossier groupes> <png> : comme baie.py mais sur groupes (avant montage)"""
import sys,glob,os;sys.path[:0]=['../../../tools/research','.'];import numpy as np,ouvre as O;from PIL import Image
A,C=[],[]
for f in glob.glob(sys.argv[1]+'/*.npz'):
    d=np.load(f);g=os.path.basename(f)[:-4]
    if 'tags' not in d or g in('glass','badge','ecu'):continue
    I=d['idx'].astype(int);T=d['pos'][I].astype(float);t=d['tag'][I[:,0]]
    for i,n in enumerate(d['tags']):
        a,b=str(n).split('@b.');k=t==i
        if not k.any():continue
        if b.lower().startswith(('bonnet','boot')):k&=T.mean(1)[:,1]>-.3
        A.append(T[k]);C.append(np.tile((230,190,40) if a=='paint' else (170,60,60) if a=='lens' else (120,95,70) if b.startswith(('interior','doorcard')) else (105,140,115) if g=='cache' else (75,75,85),(k.sum(),1)))
T,K=np.concatenate(A),np.concatenate(C).astype(float);R=[]
for e,a in (((-1.0,-2.3,1.9),(.1,-1.1,.2)),((1.0,-2.3,1.9),(-.1,-1.1,.2)),((0,-1.1,2.6),(0,-1.12,0)),((0,-3.2,1.1),(0,-.9,.3))):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=((T.mean(1)-np.array(e))*n).sum(1)<0;im=O.raster(T[k],K[k],np.array(e),a,46,640,460);im[(im==20).all(2)]=(255,0,255);R.append(im)
Image.fromarray(np.vstack([np.hstack(R[:2]),np.hstack(R[2:])])).save(sys.argv[2])
