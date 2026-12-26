"""separe.py : src/<v>.npz -> jante seule (sans pneu, disque, etrier), normalisee comme le jeu : x -0.25..0.25, rayon 0.5 -> net/<v>.npz + vraies.png"""
import numpy as np,os,sys
from PIL import Image,ImageDraw
D='C:/ps5-autoloader/krims-menu/vimod/game/custom/jantes/';os.makedirs(D+'net',exist_ok=True);S=330
def morceaux(P,U=None):
    _,j=np.unique((P.reshape(-1,3) if U is None else np.c_[P.reshape(-1,3),U.reshape(-1,2)]).round(4),axis=0,return_inverse=True);j=j.reshape(-1,3);n=j.max()+1;L=np.arange(n)
    while True:
        m=L[j].min(1);K=L.copy();np.minimum.at(K,j.reshape(-1),np.repeat(m,3));K=K[K]
        if (K==L).all():return L[j[:,0]]
        L=K
def dessin(T,sg=1):
    Z=np.full((S,S),-9.);O=np.zeros((S,S),np.uint8);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;L=abs(n[:,0])*.6+abs(n[:,2]+n[:,1]*.4)*.4;q=(np.stack([T[...,1]*sg,T[...,2]],-1)*.96+.5)*S
    for i in range(len(T)):
        a,b,c=q[i];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-6:continue
        x0,y0=np.floor(q[i].min(0)).astype(int).clip(0,S-1);x1,y1=np.ceil(q[i].max(0)).astype(int).clip(0,S-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;z=(T[i][0,0]*(1-u-w)+T[i][1,0]*u+T[i][2,0]*w)*sg;R=(slice(y0,y1+1),slice(x0,x1+1));k=(u>=0)&(w>=0)&(u+w<=1)&(z>Z[R]);Z[R]=np.where(k,z,Z[R]);O[R]=np.where(k,int(40+215*L[i]),O[R])
    v=Z>-8;return np.where(v,O*(.4+.6*((Z+.25)/.5).clip(0,1)),12).astype(np.uint8)[::-1]
if __name__=='__main__':
    V=sys.argv[1:] or 'porsche sf90 bmw huracan senna aventador f8 divo pagani'.split();o=Image.new('L',(S*5,(S+14)*4));dr=ImageDraw.Draw(o);k=0
    for v in V:
        d=np.load(D+f'src/{v}.npz')
        for b in('av','ar'):
            P,N,U,M,no=(d[f'{b}_{x}'] for x in('pos','nrm','uv','mat','noms'));bad=np.array([any(s in n for s in('Calliper','Brake','Tyre1|MI_Tyre')) for n in no])[M];P,N,U,M=P[~bad],N[~bad],U[~bad],M[~bad]
            r=np.hypot(P[...,1],P[...,2]);C=morceaux(P,U if v in('senna','sf90','divo','aventador','rs6','m5') or (v,b) in(('f8','ar'),('pagani','ar'),('bmw','av')) else None);ids,inv=np.unique(C,return_inverse=True);mx=np.zeros(len(ids));np.maximum.at(mx,inv,r.max(1));xa=np.full(len(ids),-9.);np.maximum.at(xa,inv,P[...,0].max(1));nt=np.bincount(inv)
            if v=='porsche':pneu=np.zeros(len(ids),bool)
            else:pneu=mx>(.306 if v in('rs6','m5') else .30)
            disque=(xa<.075)&(mx>.1)&(mx<.262)&(nt<700);g=~pneu[inv]&~disque[inv];big=sorted(zip(nt,mx.round(3),xa.round(3),pneu),reverse=True)[:7];print(v,b,'tri',len(P),'jante',g.sum(),'|',*[f'{a}t r{m:.3f} x{x:.3f}{"P" if p else ""}' for a,m,x,p in big])
            if g.sum()<50:continue
            P,N,U,M=P[g],N[g],U[g],M[g];R=np.hypot(P[...,1],P[...,2]).max();lo,hi=P[...,0].min(),P[...,0].max();Q=P.copy();Q[...,1:]*=.5/R;Q[...,0]=(P[...,0]-(lo+hi)/2)*.5/(hi-lo);print('    rayon %.3f largeur %.3f'%(R,hi-lo))
            np.savez_compressed(D+f'net/{v}_{b}.npz',pos=Q,nrm=N,uv=U,mat=M,noms=no,rayon=R,largeur=hi-lo)
            if v!='bmw' and b=='ar' and 0:continue
            x,y=k%5*S,k//5*(S+14);o.paste(Image.fromarray(dessin(Q)),(x,y+14));dr.text((x+3,y+2),f'{v} {b} {g.sum()} tri',fill=255);k+=1
    o.save(D+('vraies_'+'_'.join(V)+'.png' if sys.argv[1:] else 'vraies.png'))
