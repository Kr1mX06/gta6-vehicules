"""lettres_senna.py [ecrit] : ecritures Senna refaites nettes, apres lot.sh. Bloc SENNA arriere (relief fondu par allegement) ote de trim_b ; McLaren avant/arriere/flancs + SENNA arriere
recoupes dans ecussons.png (image d'origine nette) et poses dans ecu, couleur unie (point argent) : rien ne bave, bord = geometrie. Originaux .avant_lettres."""
import sys,json,subprocess,shutil,numpy as np;from pathlib import Path;sys.path.insert(0,'.');import emblemes
W=Path('emerus').resolve();S=W.parent;BL=__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe')
src=(S/'logos_relief.py').read_text(encoding='utf8')
from collections import defaultdict;from PIL import Image,ImageFilter
exec(src[src.index('nz=lambda'):src.index("R=J['relief']")]+src[src.index('def surface'):src.index("for g in('groups'")])
A,_=emblemes.charge('emerus');ISO=175.
#      centre source            eps hi, eps mid, hauteur
PCS=[((.534,-2.249,.286),.0010,.0020,.0014),((.002,-2.383,.354),.0011,.0024,.0014),((-.766,.025,-.009),.0016,.0036,.0012),((.764,.025,-.012),.0016,.0036,.0012),((0,2.147,.175),.0014,.0034,.0014)]
def blob(d):   # ilots entiers du bloc SENNA
    P=d['pos'].astype(float);T=d['idx'].astype(int);_,w=np.unique(P.round(5),axis=0,return_inverse=True);w=w.ravel();e=w[T];r=np.arange(w.max()+1)
    while 1:
        m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,j],m) for j in range(3)];n=n[n]
        if (n==r).all():break
        r=n
    L=r[w];k=np.zeros(len(P),bool)
    for i in np.unique(L):
        s=L==i;a,b=P[s].min(0),P[s].max(0)
        if a[0]>.43 and b[0]<.63 and a[1]>-2.29 and b[1]<-2.19 and a[2]>.255 and b[2]<.32:k|=s
    return k
def sans(d,k):
    T=d['idx'].astype(int);T=T[~k[T].any(1)];n=np.cumsum(~k)-1
    return {x:(n[T].astype(d['idx'].dtype) if x=='idx' else d[x] if x=='tags' else d[x][~k]) for x in d}
W_=sys.argv[1:]==['ecrit']
for gi,g in enumerate(('groups','groups_mid')):
    G=W/g;o={}
    for n in('ecu','trim_b'):
        a=G/(n+'.npz.avant_lettres')
        if not a.exists() and W_:shutil.copy(G/(n+'.npz'),a)
        o[n]=dict(np.load(a if a.exists() else G/(n+'.npz')))
    k=blob(o['trim_b']);t=sans(o['trim_b'],k);e=o['ecu'];P=e['pos'].astype(float);z=np.zeros(len(P),bool)
    for c in((.002,-2.383,.354),(-.766,.025,-.009),(.764,.025,-.012),(0,2.147,.175)):z|=(np.abs(P-c)<[.17 if abs(c[0])<.1 else .03,.17 if abs(c[0])>.1 else .03,.04]).all(1)
    z&=np.array([str(x).startswith('ecu') for x in e['tags']])[e['tag']];tg=[str(x) for x in e['tags']];iu=0
    hb=np.char.startswith([str(x) for x in e['tags']],'housing')[e['tag']];hT=e['idx'][hb[e['idx']].all(1)].astype(int);u,ii=np.unique(hT,return_inverse=True);tt=[str(x) for x in t['tags']];q=len(t['pos'])   # boitiers -> trim_b noir
    ad=dict(pos=e['pos'][u],nrm=e['nrm'][u],tag=np.full(len(u),tt.index('black@b.bodyshell')),tan=np.tile([1.,0,0,1],(len(u),1)))
    for x in t:
        if x not in('idx','tags'):t[x]=np.concatenate([t[x],np.asarray(ad.get(x,np.zeros((len(u),2)))).astype(t[x].dtype)])
    t['idx']=np.concatenate([t['idx'],(ii.reshape(-1,3)+q).astype(t['idx'].dtype)]);z|=hb
    e=sans(e,z);print('boitiers',len(u),len(hT),end=' ');print(g,'bloc ote',k.sum(),'anciennes lettres',z.sum(),'reste ecu',len(e['pos']),len(e['idx']))
    C={};L=[]
    for i,(c,*ep,h) in enumerate(PCS):
        a=min(A,key=lambda a:np.linalg.norm(a['c']-np.array(c))+(a['im']!=4));U=a['U'].reshape(-1,2)*[1,-1]+[0,1];L.append(a)
        l=contours((max(U[:,0].min(),0),max(U[:,1].min(),0),min(U[:,0].max(),1),min(U[:,1].max(),1)),ep[gi],iso=ISO)
        for j,p in enumerate(l):C[f'l{i}_{j}']=p
    np.savez(W/'contours_l.npz',**C);subprocess.run([BL,'-b','--factory-startup','-P',str(S/'remplit.py'),'--',str(W/'contours_l.npz'),str(W/'plein_l.npz')],capture_output=True,timeout=90);Z=np.load(W/'plein_l.npz')
    at=np.asarray(Image.open(W/'atlas.png').convert('L')).astype(int);ys,xs=np.nonzero(at>250);uvb=np.array([12/1024,1-12/1024])
    for i,((c,*ep,h),a) in enumerate(zip(PCS,L)):
        ps,F0=a['P'].reshape(-1,3),np.arange(3*len(a['P'])).reshape(-1,3);Uh=a['U'].reshape(-1,2)*[1,-1]+[0,1];p2,f=Z[f'l{i}_v'],Z[f'l{i}_t'].astype(int);v,n,m=surface(ps,Uh,F0,p2);f=f[(m>-.05)[f].all(1)];uu,ii=np.unique(f,return_inverse=True);v,n,f=v[uu],n[uu],ii.reshape(-1,3)
        cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);s=(cr*n[f[:,0]]).sum(1)<0;f[s]=f[s][:,::-1];f=f[np.linalg.norm(cr,axis=1)>1e-10];v=v+n*h
        add=dict(pos=v,nrm=n,uv=np.tile(uvb,(len(v),1)),tag=np.full(len(v),tg.index('ecu@b.bodyshell')));q=len(e['pos']);e['idx']=np.concatenate([e['idx'],(f+q).astype(e['idx'].dtype)])
        for x in('pos','nrm','uv','tag'):e[x]=np.concatenate([e[x],add[x].astype(e[x].dtype)])
        print('  ',c,'image',a['im'],'sommets',len(v),'triangles',len(f))
    print(g,'ecu',len(e['pos']),len(e['idx']),'trim_b',len(t['pos']),len(t['idx']))
    if W_:np.savez(G/'ecu.npz',**e);np.savez(G/'trim_b.npz',**t)
    np.savez(W/f'apercu_lettres_{gi}.npz',pos=e['pos'],idx=e['idx'])
