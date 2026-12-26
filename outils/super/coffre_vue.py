"""coffre_vue.py <groupes> <png> : vues coffre (hayon ote / hayon seul par dessous) et baie moteur, couleurs par os"""
import sys,glob,os,numpy as np;sys.path[:0]=['../../../tools/research','.'];import ouvre as O;from PIL import Image
D,o=sys.argv[1:3];T=[];C=[];H=[]
for f in glob.glob(D+'/*.npz'):
    g=os.path.basename(f)[:-4]
    if g in('badge','ecu'):continue
    d=np.load(f);I=d['idx'].astype(int)
    if 'tags' not in d:continue
    for i,t in enumerate(d['tags']):
        t=str(t);fi,b=t.split('@b.');q=I[d['tag'][I[:,0]]==i]
        if not len(q):continue
        h=b.startswith(('boot','taillight_m','brakelight'));c=(60,120,200) if g=='glass' else (200,40,40) if g in('lamps','lens_r','lens_f') else (150,155,165) if fi=='paint' else (90,74,60) if fi in('planche','siege','siege2','sol','plafond') else (74,74,80)
        if b.startswith(('bonnet','door')):continue
        T.append(d['pos'][q].astype(float));C.append(np.tile(c,(len(q),1)));H.append(np.full(len(q),h))
T,C,H=np.concatenate(T),np.concatenate(C).astype(float),np.concatenate(H)
def v(k,p,a,fov):
    n=np.cross(T[k][:,1]-T[k][:,0],T[k][:,2]-T[k][:,0]);s=((T[k].mean(1)-np.array(p))*n).sum(1)<0;return O.raster(T[k][s],C[k][s],np.array(p,float),a,fov,760,480)
Image.fromarray(np.hstack([v(~H,(.3,-3.9,1.25),(0,-1.7,.2),46),v(H,(0,-1.0,-.9),(0,-2.1,.6),70),v(~H,(-1.6,3.4,1.9),(0,1.4,.2),44)])).save(o)
