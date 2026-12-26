# edrive.py : ajoute "eDrive" (arriere gauche) + bandeaux "i8" bleu/blanc (seuils) au groupe badge BMW et dans coins libres de l'image #759 (rond BMW intact)
import sys,numpy as np;from PIL import Image
sys.path.insert(0,'game/custom/super');import emblemes
O='game/custom/i8v13/';A,img=emblemes.charge('i8',mots=('BadgeB',));k=A[0]['im'];S=img(k).convert('RGBA');sw,sh=S.size;a=np.asarray(S).astype(float)
T=Image.open('game/custom/i8v3/logo/apres/759.png').convert('RGB');t=np.asarray(T).copy()
def bande(b):x0,y0,x1,y1=b;z=a[int(y0*sh):int(y1*sh),int(x0*sw):int(x1*sw)].copy();return z
def ed(b):   # lettres grises sur noir -> argent, bleu ravive
    z=bande(b);c=z[...,:3];al=z[...,3:]/255;sat=c.max(2)-c.min(2);l=c.mean(2);g=np.clip((l-14)*9,0,225);o=np.where((sat>35)[...,None],np.clip(c*2.1,0,255),np.repeat(g[...,None],3,2));return np.uint8(o*al+10*(1-al))
def st(b):z=bande(b);al=z[...,3:]/255;return np.uint8(np.clip(z[...,:3]*np.where((z[...,2:3]-z[...,:1])>40,1.6,1),0,255)*al+10*(1-al))
RED=(.0,.2,.86,.385);RST=(.0,.008,.875,.2)
def colle(im,x,y,w,h):t[y:y+h,x:x+w]=np.asarray(Image.fromarray(im).resize((w,h),Image.LANCZOS));return(x/512,y/256,(x+w)/512,(y+h)/256)
Z1=colle(ed(RED),0,0,84,25);Z2=colle(st(RST),0,231,84,25);Image.fromarray(t).save(O+'759.png')
s0=np.asarray(T).astype(int);yy,xx=np.mgrid[:256,:512];dans=((xx-256)/256)**2+((yy-128)/128)**2<1;print('pixels du rond changes',int((abs(t.astype(int)-s0).max(2)>8)[dans].sum()))
def quad(sel,R,Z,pousse):
    P=np.concatenate([e['P'].reshape(-1,3) for e in sel]);U=np.concatenate([e['U'].reshape(-1,2) for e in sel]);X=np.linalg.lstsq(np.c_[U,np.ones(len(U))],P,rcond=None)[0];er=np.linalg.norm(np.c_[U,np.ones(len(U))]@X-P,axis=1)
    n=np.mean([np.cross(q[1]-q[0],q[2]-q[0]) for e in sel for q in e['P']],0);n/=np.linalg.norm(n);print('ecart plan mm %.2f'%(er.max()*1000),'normale',n.round(2))
    c=np.array([(R[0],R[1]),(R[2],R[1]),(R[2],R[3]),(R[0],R[3])]);p=np.c_[c,np.ones(4)]@X+n*pousse;s=np.array([(Z[0],Z[1]),(Z[2],Z[1]),(Z[2],Z[3]),(Z[0],Z[3])]);e=(.5/512,.5/256);s=s+np.array([(e[0],e[1]),(-e[0],e[1]),(-e[0],-e[1]),(e[0],-e[1])])
    f=np.array([(0,1,2),(0,2,3)]);f=f if np.cross(p[1]-p[0],p[2]-p[0])@n>0 else f[:,::-1];return p,np.tile(n,(4,1)),np.c_[s[:,0]/2,(1-s[:,1])/2],f
C=lambda e:np.array(e['c']);U0=lambda e:(e['U'].reshape(-1,2).min(0),e['U'].reshape(-1,2).max(0))
sE=[e for e in A if np.linalg.norm(C(e)-(-.32,-2.2,.47))<.06];sL=[[e for e in A if abs(C(e)[0]-x)<.03 and abs(C(e)[2]-.22)<.03 and U0(e)[1][1]<.21 and U0(e)[0][1]<.05] for x in(-.79,.79)]
print('pieces',len(sE),[len(x) for x in sL]);Q=[quad(sE,RED,Z1,.0015)]
for x in sL:
    for e in x:
        if len(e['P'])<6:continue
        if len(e['P'])==23:   # bandeau etire par endroits : 3 rectangles suivent les vraies positions
            P,U=e['P'].reshape(-1,3),e['U'].reshape(-1,2);v0,v1=.008,.188;M=np.linalg.lstsq(np.c_[P[:,1],U[:,1],np.ones(len(P))],P[:,[0,2]],rcond=None)[0];B=(0,.059,.487,.56);y=[P[abs(U[:,0]-b)<.012,1].mean() for b in B];f=lambda u,i:Z2[i]+(u-RST[i])/(RST[i+2]-RST[i])*(Z2[i+2]-Z2[i])
            n=np.mean([np.cross(q[1]-q[0],q[2]-q[0]) for q in e['P']],0);n/=np.linalg.norm(n);p=[];uv=[]
            for b,yy_ in zip(B,y):
                for v in(v0,v1):x_,z_=np.array([yy_,v,1])@M;p.append((x_,yy_,z_));uv.append((max(f(b,0),.5/512)/2,(1-min(f(v,1),1-.5/256))/2))
            p=np.array(p)+n*.0015;t_=[]
            for i in range(3):
                for q in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2)):t_.append(q if np.cross(p[q[1]]-p[q[0]],p[q[2]]-p[q[0]])@n>0 else q[::-1])
            Q.append((p,np.tile(n,(8,1)),np.array(uv),np.array(t_)));continue
        lo,hi=U0(e);lo=np.maximum(lo,(RST[0],RST[1]));hi=np.minimum(hi,(RST[2],RST[3]));f=lambda u,i:Z2[i]+(u-RST[i])/(RST[i+2]-RST[i])*(Z2[i+2]-Z2[i]);R=(*lo,*hi);Q.append(quad([e],R,(f(lo[0],0),f(lo[1],1),f(hi[0],0),f(hi[1],1)),.0015))
for p,*_ in Q:print(p.round(3).tolist())
for g in('groups','groups_mid'):
    d=dict(np.load(f'game/custom/i8v11/{g}/badge_v11.npz'));tg=[str(x) for x in d['tags']];b=tg.index('badge@b.bodyshell');I=d['idx'].astype(int);tt=d['tag'][I[:,0]];print(g,'ordre os',[int(x) for x in tt[np.r_[True,tt[1:]!=tt[:-1]]]]);n=len(d['pos']);N=[]
    for p,nr,uv,f in Q:
        for q,v in(('pos',p),('nrm',nr),('uv',uv),('tag',np.full(len(p),b))):d[q]=np.concatenate([d[q],np.asarray(v).astype(d[q].dtype)])
        N.append(f+n);n+=len(p)
    j=np.nonzero(tt==b)[0][-1]+1;d['idx']=np.concatenate([I[:j],*N,I[j:]]).astype(d['idx'].dtype);assert len(d['idx'])<=(300 if g=='groups' else 252) and n<=(300 if g=='groups' else 252);np.savez(f'{O}badge_{g}.npz',**d);print(g,'sommets',n,'tri',len(d['idx']))
