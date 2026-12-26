"""confond.py <hi|mid> <voitures...> : surfaces superposees (memes normales, ecart < ECART) de matieres/maillages differents, cote exterieur. Sort zones par couple, ecart median, aire."""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvert9 as W
E=.003;PAS=.008
def faces(c):
    T=[];M=[];I=[]
    for im,Mo in enumerate(c.models):
        if Mo.level:continue
        for ig,g in enumerate(Mo.geometries):
            if g.count<4 or g.joints() is None:continue
            P=g.positions();t=np.array(g.triangles).reshape(-1,3);h=g.shader_hash>>16
            m=np.asarray(g.elements(24))[t[:,0],3].astype(int) if h==0x4aa3 and 24 in g.channels else np.full(len(t),-1)
            T.append(P[t]);M.append(m);I.append(np.c_[np.full(len(t),im),np.full(len(t),ig),np.full(len(t),h),np.arange(len(t))])
    return np.concatenate(T).astype(float),np.concatenate(M),np.concatenate(I)
def points(T,pas=PAS):
    a=T[:,1]-T[:,0];b=T[:,2]-T[:,0];n=np.cross(a,b);A=np.linalg.norm(n,axis=1)/2;k=np.maximum(1,np.ceil(A/pas**2)).astype(int);k=np.minimum(k,4000);k[A<1e-9]=0
    f=np.repeat(np.arange(len(T)),k);r=np.random.default_rng(0).random((len(f),2));s=r.sum(1)>1;r[s]=1-r[s];return f,T[f,0]+r[:,:1]*a[f]+r[:,1:]*b[f],(n/(2*A[:,None]+1e-15))[f],(A/np.maximum(k,1))[f]
def couples(T,cle,E=E):
    f,p,n,a=points(T);C=.012;q=np.floor(p/C).astype(np.int64)+4096;h=q[:,0]<<26|q[:,1]<<13|q[:,2];o=np.argsort(h);hs=h[o];out=[]
    for d in np.ndindex(3,3,3):
        g=(q[:,0]+d[0]-1)<<26|(q[:,1]+d[1]-1)<<13|(q[:,2]+d[2]-1);l=np.searchsorted(hs,g);r=np.searchsorted(hs,g,'right');k=r-l;i=np.repeat(np.arange(len(p)),k);j=o[np.repeat(l-np.r_[0,np.cumsum(k)[:-1]],k)+np.arange(k.sum())]
        z=(cle[f[i]]!=cle[f[j]]);i,j=i[z],j[z];z=(n[i]*n[j]).sum(1)>.96;i,j=i[z],j[z];w=p[j]-p[i];e=(w*n[i]).sum(1);t=np.linalg.norm(w-e[:,None]*n[i],axis=1);z=(abs(e)<E)&(t<.009);out.append(np.c_[i[z],j[z],e[z]])
    X=np.concatenate(out);i=X[:,0].astype(int);return f,p,n,a,i,X[:,1].astype(int),X[:,2]
if __name__=='__main__':
    for v in sys.argv[2:]:
        T,m,I=faces(V.load(f'final/{v}/{sys.argv[1]}'));cle=(I[:,2]*1000+m+1);f,p,n,a,i,j,e=couples(T,cle);print('==',v,sys.argv[1],len(T))
        ci,cj=cle[f[i]],cle[f[j]];z=ci<cj;R=[]
        for u in np.unique(np.c_[ci[z],cj[z]],axis=0):
            k=z&(ci==u[0])&(cj==u[1]);s=np.unique(i[k]);A=a[s].sum()
            if A>.002:Q=p[s];R.append((A,u,np.percentile(abs(e[k]),[10,50,90])*1e3,Q))
        for A,u,g,Q in sorted(R,key=lambda x:-x[0])[:22]:print(f'  {A*1e4:7.0f} cm2',*['%x:%d'%(w//1000,w%1000-1) for w in u],'ecart mm',g.round(2),'zone',Q.min(0).round(2),Q.max(0).round(2),'centre',np.median(Q,0).round(2))
