import bpy,sys,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
g=sys.argv[sys.argv.index('--')+1];W=f'game/custom/i8v11/{g}/';b=np.load(W+'trim_b.npz');s=np.load(f'game/custom/i8v13/verni_{g}.npy');I=b['idx'].astype(int)[s];P=b['pos'][I].astype(float);N=b['nrm'][I].astype(float)
fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(fn,axis=1)/2;fn*=np.sign((fn*N.mean(1)).sum(1))[:,None];fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
G=np.load(W+'glass.npz');Ga=np.load(W+'glass_avant_coffre.npz');q=G['pos'][G['idx'].astype(int)][len(Ga['idx']):].astype(float);plein=P+N*.0015
w=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.5,.5,0],[0,.5,.5],[.5,0,.5]])
for nom,Q in(('plein',plein),('allege',q)):
    S=BVHTree.FromPolygons([tuple(x) for x in Q.reshape(-1,3)],[(3*k,3*k+1,3*k+2) for k in range(len(Q))]);H=[]
    for t in range(len(P)):
        for x in w@P[t]:l=S.ray_cast(Vector(x-fn[t]*.003),Vector(fn[t]),.009);H.append(l[3]-.003 if l[0] else np.nan)
    H=np.array(H).reshape(-1,7);a=np.repeat(A[:,None],7,1);T=a.sum();print(g,nom,'aire m2 %.3f'%A.sum(),'| aire sous piece %.2f%%'%(100*a[H<0].sum()/T),'sans vernis %.2f%%'%(100*a[np.isnan(H)].sum()/T),'0-.5mm %.2f%%'%(100*a[(H>=0)&(H<.0005)].sum()/T),'>3mm %.2f%%'%(100*a[H>.003].sum()/T))
    if nom=='allege':
        z=(H<0)|np.isnan(H);c=P.mean(1);i=np.argsort(-(z.mean(1)*A))[:8];print('  pires',[(c[k].round(2).tolist(),round(1e4*A[k],1),'cm2') for k in i])
