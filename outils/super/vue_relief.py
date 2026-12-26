"""vue_relief.py <voiture> <sortie.png> : dessine chaque logo en relief de face avec ce qui est autour (paint, trim_*, hab_*)"""
import sys,json,numpy as np
from pathlib import Path
from PIL import Image
W=Path('game/custom/super')/sys.argv[1];R=json.loads((W/'reglages.json').read_text())['relief'];R=[r for r in R if 'uv' in r];T=[];M=[]
for p in sorted((W/'groups').glob('*.npz')):
    if p.stem in('glass','badge','lens_f','lens_r'):continue
    d=np.load(p);I=d['idx'].astype(int);T.append(d['pos'].astype(float)[I]);tg=np.array([0 if 'chrome' in str(t) else 1 if 'paint' in str(t) else 2 for t in d['tags']]);M.append(tg[d['tag'][I[:,0]]])
T=np.concatenate(T);M=np.concatenate(M);COL=[235,(70,90,150),30];Wd,H=640,400;out=Image.new('RGB',(Wd*3,H*((len(R)+2)//3)))
for i,r in enumerate(R):
    c=np.array(r['centre']);s=np.linalg.norm(T.mean(1)-c,axis=1)<r['rayon']*4;t,m=T[s],M[s];k=(m==0)&(np.linalg.norm(t.mean(1)-c,axis=1)<r['rayon']);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);a=n[k].sum(0);a/=np.linalg.norm(a);u=np.cross([0,0,1.],a);u/=np.linalg.norm(u);v=np.cross(a,u)
    z=Wd/2/(r['rayon']*1.1);im=np.zeros((H,Wd,3),'u1')+90;Z=np.full((H,Wd),-9.)
    for p,mm,nn in zip(t-c,m,n):
        l=np.linalg.norm(nn)
        if l<1e-14 or nn@a<=0:continue
        q=np.c_[Wd/2+p@u*z,H/2-p@v*z];x0,y0=np.maximum(np.floor(q.min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+1,[Wd,H])
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));D=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(D)<1e-9:continue
        w1=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/D;w2=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/D;w0=1-w1-w2;d=(p@a);e=w0*d[0]+w1*d[1]+w2*d[2];o=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(e>Z[Y,X])&(e<.12);Z[Y[o],X[o]]=e[o];im[Y[o],X[o]]=np.array(COL[mm])*(.5+.5*(nn@a)/l)
    out.paste(Image.fromarray(im),(Wd*(i%3),H*(i//3)))
out.save(sys.argv[2])
