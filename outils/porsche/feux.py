import numpy as np,sys
def tri(n,g,keep=lambda t:True):
    d=np.load(f'game/custom/porsche/{g}/{n}.npz');k=[i for i,t in enumerate(d['tags']) if keep(str(t))];s=np.isin(d['tag'][d['idx'][:,0]],k);return d['pos'][d['idx'][s]],d
for g in('groups','groups_mid'):
    L,d=tri('lens_r',g,lambda t:'taillight' in t);O=np.concatenate([tri(n,g)[0] for n in('housing','lamps','paint','trim_b')]);O=O[(O[:,:,1].max(1)<-1.2)]
    nr=np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]);a=np.linalg.norm(nr,axis=1);L,nr,a=L[a>1e-9],nr[a>1e-9]/a[a>1e-9][:,None],a[a>1e-9]/2
    # profondeur premiere surface opaque le long normale : + devant verre, - derriere
    C=L.mean(1);A=O[:,0];e1=O[:,1]-A;e2=O[:,2]-A;dv,de=np.full(len(C),np.inf),np.full(len(C),np.inf)
    for i,(c,n) in enumerate(zip(C,nr)):
        p=np.cross(n,e2);D=(e1*p).sum(1);ok=np.abs(D)>1e-12;D=np.where(ok,D,1);T=c-A;u=(T*p).sum(1)/D;q=np.cross(T,e1);v=(q@n)/D;t=(e2*q).sum(1)/D
        t=t[ok&(u>=0)&(v>=0)&(u+v<=1)];
        if (t>=0).any():dv[i]=t[t>=0].min()
        if (t<0).any():de[i]=-t[t<0].max()
    ext=(nr[:,1]<-.1)|(np.abs(nr[:,0])>.6)
    print(g,'aire',a.sum().round(4),'exterieur',a[ext].sum().round(4))
    for s in(.002,.005,.01,.03):print('  opaque devant <',s,(a[ext&(dv<s)].sum()/a[ext].sum()).round(3),' derriere <',s,(a[ext&(de<s)].sum()/a[ext].sum()).round(3))
