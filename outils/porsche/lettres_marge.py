# lettres PORSCHE : avance (mm) devant tout le reste, et profondeur de l'arriere des lettres
import sys,numpy as np;sys.argv=['x','/dev/null.png'];sys.path.insert(0,'game/custom/porsche/outils')
import lettres as Z
L=Z.mot()[0];n=0
for v in('groups','groups_mid'):
    F=[];O=[]
    for g in('paint','trim_a','trim_b','trimdoor','glass','lamps','lens_r','housing'):
        d=np.load(f'game/custom/porsche/{v}/{g}.npz',allow_pickle=True);p=d['pos'].astype(float);t=d['idx'].reshape(-1,3)
        if g=='trim_b':
            k=np.isin(t,np.arange(len(p)-len(Z.TM.ravel())*0-len(L),len(p))).any(1);t=t[~k]
        f=p[t];c=f.mean(1);k=(c[:,1]<-1.95)&(abs(c[:,0])<.35)&(f[:,:,2].min(1)<.35)&(f[:,:,2].max(1)>.3);F.append(f[k]);O+=[g]*int(k.sum())
    f=np.concatenate(F);O=np.array(O);a,b,c=f[:,0],f[:,1],f[:,2];D=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]);D=np.where(abs(D)<1e-12,1e-12,D);N=len(L)//1;off=0
    for nom,g in zip('PORSCHE',Z.MOT):
        m=5*sum(len(q) for q in g);q=L[off:off+m];off+=m;r=[];w=[]
        for x,y,z in q:
            w1=((x-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(z-a[:,2]))/D;w2=((b[:,0]-a[:,0])*(z-a[:,2])-(x-a[:,0])*(b[:,2]-a[:,2]))/D;k=np.where((w1>=0)&(w2>=0)&(w1+w2<=1))[0]
            if len(k):yy=a[k,1]+(b[k,1]-a[k,1])*w1[k]+(c[k,1]-a[k,1])*w2[k];r.append(1000*(yy.min()-y));w.append(O[k[yy.argmin()]])
        r=np.array(r);print(v,nom,'devant mm min/med/max',np.percentile(r,[0,50,100]).round(1),dict(zip(*np.unique(w,return_counts=True))))
