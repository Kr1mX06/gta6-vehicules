"""blender -P cadre.py -- <groups|groups_mid> <som max> <tri max> [ecrit]
Cadre exterieur des vitres de porte BMW : etait allege a l'exces et range en garniture (cuir). Repris du modele complet (plein/), faces vues de dehors, dans paintdoor, tag cadre."""
import sys,os,shutil,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
import bpy
a=sys.argv[sys.argv.index('--')+1:];g=a[0];sm,tm=int(a[1]),int(a[2]);W='game/custom/i8v11/'+g+'/';PL='game/custom/i8v14/plein/';Z0=.50
def L(f):
    d=dict(np.load(f));I=d['idx'].astype(int);return d,I,d['pos'][I].astype(float),np.array([str(x) for x in d['tags']])[d['tag'][I[:,0]]]
for n in('trimdoor','paintdoor'):
    if not os.path.exists(W+n+'_avant_cadre.npz'):shutil.copy2(W+n+'.npz',W+n+'_avant_cadre.npz')
d,I,P,T=L(PL+'trimdoor.npz');N=d['nrm'][I].astype(float)
S=[P]+[L(PL+n+'.npz')[2] for n in('paint','paintdoor','trim_b')];A=np.concatenate(S);tree=BVHTree.FromPolygons([tuple(x) for x in A.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(A))])
def vus(P,N,moi=None,eps=.0015):
    """part vue de dehors : rayons vers des yeux autour de la voiture"""
    n=N.mean(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;r=np.zeros(len(P),bool)
    for k in range(len(P)):
        c0=P[k].mean(0);sx=np.sign(c0[0])
        for b in((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
            c=np.array(b)@P[k]
            for e in((3,0,.9),(3,1.5,1.2),(3,-1.5,1.2),(2,0,2.6),(3,2.8,.9),(3,-2.8,.9),(2.5,1,.3)):
                v=np.array(e)*(sx,1,1)-c;v/=np.linalg.norm(v)
                if n[k]@v<.05:continue
                if tree.ray_cast(Vector(c+n[k]*eps+v*.0005),Vector(v),6.)[0] is None:r[k]=True;break
            if r[k]:break
    return r
porte=np.char.startswith(T,'black@b.door');z=porte&(P[...,2].max(1)>Z0);k=np.flatnonzero(z);v=k[vus(P[k],N[k])];print('plein porte haut',len(k),'vus dehors',len(v))
# tri du plus grand au plus petit : garder tout si ca rentre
q=np.c_[P[v].reshape(-1,3),N[v].reshape(-1,3)*.02];_,i,r=np.unique(q.round(4),axis=0,return_index=True,return_inverse=True);r=r.ravel();print('cadre tri',len(v),'sommets',len(i))
p,J,PP,TP=L(W+'paintdoor_avant_cadre.npz');t,K,Q,TT=L(W+'trimdoor_avant_cadre.npz');M=t['nrm'][K].astype(float)
print('paintdoor',len(p['pos']),len(J),'->',len(p['pos'])+len(i),len(J)+len(v),'limite',sm,tm)
neuf=BVHTree.FromPolygons([tuple(x) for x in P[v].reshape(-1,3)],[(3*j,3*j+1,3*j+2) for j in range(len(v))])
nv=N[v].mean(1);nv/=np.linalg.norm(nv,axis=1)[:,None]
o=np.char.endswith(TT,'door_dside_f')|np.char.endswith(TT,'door_pside_f');mm=M.mean(1);mm/=np.linalg.norm(mm,axis=1)[:,None]+1e-9;ote=np.zeros(len(K),bool)
for j in np.flatnonzero(o&(Q[...,2].mean(1)>Z0)):
    ok=0
    for b in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
        h=neuf.find_nearest_range(Vector(np.array(b)@Q[j]),.012);ok+=any(nv[x[2]]@mm[j]>.3 for x in h)
    ote[j]=ok>=3
print('anciens otes',{x:int((ote&(TT==x)).sum()) for x in np.unique(TT[ote])},'reste',int((~ote).sum()))
if len(p['pos'])+len(i)>sm or len(J)+len(v)>tm:raise SystemExit('TROP GROS')
if a[3:]==['ecrit']:
    tg=p['tags'].tolist();b=len(p['pos']);n=N[v].reshape(-1,3)[i];n/=np.linalg.norm(n,axis=1)[:,None]
    tt=np.repeat([x.replace('black','cadre') for x in T[v]],3)[i]
    for x in np.unique(tt):tg.append(str(x))
    for k_,x in(('pos',P[v].reshape(-1,3)[i]),('nrm',n),('uv',np.zeros((len(i),2)))):p[k_]=np.concatenate([p[k_],x.astype('f4')])
    p['tag']=np.r_[p['tag'],np.array([tg.index(x) for x in tt],p['tag'].dtype)];p['tags']=np.array(tg);p['idx']=np.concatenate([p['idx'],(r.reshape(-1,3)+b).astype(p['idx'].dtype)])
    X=t['idx'][~ote];u,inv=np.unique(X,return_inverse=True);nb=len(t['pos'])
    for k_ in list(t):
        if k_ not in('idx','tags') and len(t[k_])==nb:t[k_]=t[k_][u]
    t['idx']=inv.reshape(-1,3).astype(X.dtype);np.savez(W+'paintdoor.npz',**p);np.savez(W+'trimdoor.npz',**t);print('ECRIT',{k_:len(x) for k_,x in t.items()})
