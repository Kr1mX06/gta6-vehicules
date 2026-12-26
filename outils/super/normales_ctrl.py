import numpy as np,os,sys
def ec(f):
    d=np.load(f);I=d['idx'].astype(int);P=d['pos'][I].astype(float);N=d['nrm'][I].astype(float);N/=np.linalg.norm(N,axis=2)[...,None]+1e-9;c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(c,axis=1)/2;c/=2*a[:,None]+1e-15
    e=np.degrees(np.arccos(np.clip((N*c[:,None]).sum(2),-1,1)));return a,e.max(1),e.mean(1),np.array([str(t) for t in d['tags']])[d['tag'][I[:,0]]]
if __name__=='__main__':
    for v in['bmw','vitello','tempesta','furia','italirsx','emerus','thrax','zorrusso']:
        for g in('groups','groups_mid'):
            W=('../i8v11' if v=='bmw' else v)+'/'+g+'/'
            for n in('paint','paintdoor','glass','trim_b'):
                if os.path.exists(W+n+'.npz'):
                    a,m,mo,T=ec(W+n+'.npz');k=np.array([t.split('@')[0] in('paint','glass','black') for t in T]);a,m,mo=a[k],m[k],mo[k]
                    print(f'{v:9}{g[6:] or " hi":5}{n:9} m2 {a.sum():5.1f}  max>15° {a[m>15].sum()/a.sum():4.0%}  >30° {a[m>30].sum()/a.sum():4.0%}  moy>15° {a[mo>15].sum()/a.sum():4.0%} som {len(np.load(W+n+".npz")["pos"])}')
