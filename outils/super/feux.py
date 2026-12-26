"""feux.py <voitures...> : vitre de feu (0x3892) avant/arriere, et ce qu'on voit derriere (rayon le long de -normale, 1re surface sous 25 cm), par matiere."""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,confond as K
for v in sys.argv[1:]:
    T,m,I=K.faces(V.load(f'avant1436/{v}' if v[-1]=='-' else f'final/{v}/hi'));C=T.mean(1);h=I[:,2]
    f,p,n,a=K.points(T,.012)
    for z,s in(('AVANT',C[:,1]>.9),('ARRIERE',C[:,1]<-.9)):
        g=s&(h==0x3892);A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;q=np.nonzero(np.isin(f,np.nonzero(g)[0]))[0]
        q=np.random.default_rng(0).permutation(q)[:260];res={};t=T[s&(h!=0x3892)&(h!=0xfa9c)];cl=[(int(x),int(y)) for x,y in zip(h[s&(h!=0x3892)&(h!=0xfa9c)],m[s&(h!=0x3892)&(h!=0xfa9c)])]
        e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0]
        for i in q:
            O=p[i];D=np.array([0,-1.,0]) if z=='AVANT' else np.array([0,1.,0]);D=D*.8-n[i]*.2;w=O-D*.004;pv=np.cross(D,e2);d=(e1*pv).sum(1);d[abs(d)<1e-12]=1e-12;tv=w-t[:,0];u=(tv*pv).sum(1)/d;qv=np.cross(tv,e1);vv=(qv@D)/d;k=(e2*qv).sum(1)/d;ok=(u>=0)&(vv>=0)&(u+vv<=1)&(k>0)&(k<.4)
            c='rien' if not ok.any() else '%x:%d'%cl[np.argmin(np.where(ok,k,9))];res[c]=res.get(c,0)+1
        S=max(1,sum(res.values()));print(v,z,'vitre %.0f cm2'%(A[g].sum()*1e4),'os',len(np.unique(I[g][:,1])),'| derriere',' '.join(f'{x} {100*y//S}%' for x,y in sorted(res.items(),key=lambda w:-w[1])[:7]),flush=True)
