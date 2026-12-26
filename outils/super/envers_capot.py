"""envers_capot.py <voiture> <tri max> <sommets max> : envers noir (1,2 cm dessous) des capots peints, ajoute a trim_b (modele proche). Rejouable : part de trim_b_sans_envers.npz."""
import sys,os,shutil,numpy as np
v,TM,SM=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);G=v+'/groups/';A=G+'trim_b.npz';S=v+'/trim_b_sans_envers.npz'
if not os.path.exists(S):shutil.copy2(A,S)
b=dict(np.load(S));p=np.load(G+'paint.npz');T=[str(t) for t in p['tags']];B=[str(t) for t in b['tags']];tri=p['idx'].astype(int);print(T,B)
def grappe(P,N,f,pas):
    c=np.c_[np.round(P/pas),(N[:,2]>0)].astype(int);_,r=np.unique(c,axis=0,return_inverse=True);r=r.ravel();q=np.bincount(r)[:,None]
    m=lambda x:np.stack([np.bincount(r,x[:,i]) for i in range(3)],1)/q
    t=r[f];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];_,u=np.unique(np.sort(t,1),axis=0,return_index=True);t=t[np.sort(u)];n=m(N);return m(P),n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9),t
L=[]
for os_ in('bonnet_mesh','boot_mesh'):
    k=[i for i,t in enumerate(T) if t.endswith('@b.'+os_)];f=tri[np.isin(p['tag'][tri[:,0]],k)]
    if len(f) and not(v=='furia' and os_=='bonnet_mesh'):L.append((os_,f))
pas=.002
while 1:
    R=[]
    for o,f in L:
        u,r=np.unique(f,return_inverse=True);P,N,t=grappe(p['pos'][u].astype(float),p['nrm'][u].astype(float),r.reshape(-1,3),pas);w,t=np.unique(t,return_inverse=True);R.append((o,P[w],N[w],t.reshape(-1,3)))
    nt,ns=sum(len(x[3]) for x in R),sum(len(x[1]) for x in R)
    if nt<=TM and ns<=SM:break
    pas*=1.08
print(v,'pas %.4f'%pas,'tri',nt,'sommets',ns)
for o,P,N,t in R:
    a=p['pos'][dict(L)[o]].astype(float);q=(P-N*.012)[t].mean(1);c=a.mean(1);an=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);an/=np.linalg.norm(an,axis=1,keepdims=True)+1e-12
    j=np.array([((c-x)**2).sum(1).argmin() for x in q]);h=((q-c[j])*an[j]).sum(1)*1000;g=h<-4;print('  ',o,len(t),'tri, retires (depassent)',int((~g).sum()),'ecart mm',np.percentile(h[g],[0,5,50,95,100]).round(1));t=t[g]
    n0=len(b['pos']);k=B.index('black@b.'+o) if 'black@b.'+o in B else None
    if k is None:B.append('black@b.'+o);k=len(B)-1
    b['pos']=np.r_[b['pos'],(P-N*.012).astype('f4')];b['nrm']=np.r_[b['nrm'],(-N).astype('f4')];b['uv']=np.r_[b['uv'],np.zeros((len(P),2),'f4')];b['tag']=np.r_[b['tag'],np.full(len(P),k,b['tag'].dtype)];b['idx']=np.r_[b['idx'],(t[:,::-1]+n0).astype(b['idx'].dtype)]
b['tags']=np.array(B);np.savez(A,**b);print('trim_b',len(b['idx']),'tri',len(b['pos']),'sommets')
