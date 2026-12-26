"""vue_pieces.py <dossier groupes> <png> [hayon] : pieces mobiles coloriees, 4 vues ; hayon = caisse seule sans hayon ni capot ni portes"""
import sys,glob,os,numpy as np;from PIL import Image
D,o=sys.argv[1:3];nu=len(sys.argv)>3;T=[];C=[]
col=lambda n,g:(255,210,0) if 'door' in n and n.endswith('_f') else (255,110,0) if 'door' in n else (40,200,90) if 'boot' in n or '_m1' in n or '_m2' in n else (220,60,200) if 'bonnet' in n else (60,130,255) if g=='glass' else (230,40,40) if g in('lamps','lens_r','lens_f','housing') else (170,170,175) if g=='paint' else (70,70,76)
for f in glob.glob(D+'/*.npz'):
    g=os.path.basename(f)[:-4]
    if g=='trim_a' and not nu:continue
    d=np.load(f);I=d['idx'].astype(int);t=[str(x).split('@b.')[1] for x in d['tags']]
    for i,n in enumerate(t):
        if nu and any(k in n for k in('door','boot','bonnet','_m1','_m2')):continue
        q=I[d['tag'][I[:,0]]==i];T.append(d['pos'][q].astype(float));C.append(np.tile(col(n,g),(len(q),1)))
T=np.concatenate(T);C=np.concatenate(C).astype(float)
sys.path[:0]=['../../../tools/research','.'];import ouvre as O
def vue(p,c,f,w=760,h=470):return O.raster(T,C,np.array(p,float),c,f,w,h)
V=[vue(*a) for a in(((-4.2,4,1.6),(0,0,.3),48),((-4,-4.4,1.8),(0,-.2,.3),48),((0,-6,1.7),(0,0,.4),40),((-5.5,-.2,1),(0,-.2,.35),52))]
Image.fromarray(np.vstack([np.hstack(V[:2]),np.hstack(V[2:])])).save(o)
