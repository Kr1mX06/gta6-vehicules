"""retrouve.py : cherche jante du jeu vue de biais sur une photo (Divo) ; projette chaque candidate avec ellipse du bord mesuree, toutes rotations, 2 sens."""
import os,glob,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
J=__import__('os').path.expanduser('~/vimod_essais/jan/')
src=open('game/custom/jantes/catalogue.py',encoding='utf8').read();ns={};a=src.index('def lire(n):');b=src.index('S=230')
exec("import json,glob,os,struct,base64,numpy as np\nD='game/donor/vehicles_wheels/cat/'\n"+src[a:b],ns)
W,H=263,143;ph=Image.open(J+'20261225_145747_00867705.png').convert('RGB').convert('L').crop((2050,1740,2400,1930)).resize((W,H),Image.LANCZOS).point(lambda v:min(255,int((v/255)**.55*400)))
p=np.array([(75,160),(100,110),(200,70),(300,62),(450,85),(600,130),(750,190),(880,270),(950,350),(955,400),(900,455),(800,490),(650,485),(480,445),(330,385),(200,310),(110,230)],float)/4
m=p.mean(0);q=(p-m)/300;x,y=q.T;A,B,C,D,E=np.linalg.lstsq(np.c_[x*x,x*y,y*y,x,y],np.ones(len(x)),rcond=None)[0];w,V=np.linalg.eigh(np.array([[A,B/2],[B/2,C]]));u,v=V[:,0],V[:,1];v=v if v[0]>0 else -v;u=u if u[1]>0 else -u
c=-np.linalg.solve([[2*A,B],[B,2*C]],[D,E]);F_=1+A*c[0]**2+B*c[0]*c[1]+C*c[1]**2;ga,gb=300*np.sqrt(F_/w);c=c*300+m;print('centre',c,'axes',ga,gb);SG=int(sys.argv[1]);v=v*SG
co=gb/ga;si=np.sqrt(1-co*co);rng=np.random.default_rng(0);yy,xx=np.mgrid[:H,:W];dd=np.stack([xx-c[0],yy-c[1]],-1);mk=(((dd@u)/ga)**2+((dd@v)/gb)**2)<.86;
g=np.asarray(ph.filter(ImageFilter.GaussianBlur(1.2)),float)
def pts(T,n=25000):
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N,axis=1);i=rng.choice(len(T),n,p=A/A.sum());r=np.sqrt(rng.random(n));s=rng.random(n);P=T[i,0]*(1-r)[:,None]+T[i,1]*(r*(1-s))[:,None]+T[i,2]*(r*s)[:,None];return P,abs(N[i,0])/A[i]
def vue(P,L,rot,mi,W=W,H=H,k=1):
    y0=P[:,1]*mi;th=np.radians(rot);y=y0*np.cos(th)-P[:,2]*np.sin(th);z=y0*np.sin(th)+P[:,2]*np.cos(th);e=-P[:,0]-.22
    X=((z/.5*ga)[:,None]*(-u)+((y*co-e*si)/.5*ga)[:,None]*v+c)*k;de=e*co+y*si;xi=X.round().astype(int);o=(xi[:,0]>=0)&(xi[:,0]<W)&(xi[:,1]>=0)&(xi[:,1]<H);xi,de,l=xi[o],de[o],L[o];s=np.argsort(de);I=np.zeros((H,W));Z=np.full((H,W),-9.);I[xi[s,1],xi[s,0]]=np.where(l[s]>.0,l[s],0);Z[xi[s,1],xi[s,0]]=de[s];return I*np.clip((Z+.45)/.4,0,1)
def fl(I,r=1.2):return np.asarray(Image.fromarray((I*255).clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),float)
if __name__=='__main__':
    R=[]
    for n in sorted(os.listdir('game/donor/vehicles_wheels/cat')):
        T=ns['lire'](n)
        if T is None:continue
        if np.ptp(T[...,2])<.8:continue
        P,L=pts(T);b=(-1,)
        for mi in(1,-1):
            for r in range(0,360,6):
                s=np.corrcoef(fl(vue(P,L,r,mi))[mk],g[mk])[0,1]
                if s>b[0]:b=(s,r,mi)
        R.append((b[0],n,b[1],b[2]))
    R.sort(reverse=True);print('\n'.join('%.3f %s %d %d'%t for t in R[:25]))
    o=Image.new('L',(530*4,300*4));d=ImageDraw.Draw(o);o.paste(ph.resize((526,286)),(0,14))
    for i,t in enumerate(R[:15],1):
        P,L=pts(ns['lire'](t[1]),500000);o.paste(Image.fromarray((vue(P,L,t[2],t[3],526,286,2)*255).clip(0,255).astype('u1')),(i%4*530,i//4*300+14));d.text((i%4*530+3,i//4*300+2),f'{t[1][4:]} {t[0]:.2f}',fill=255)
    o.save(J+f'pb{SG}.jpg',quality=90)
