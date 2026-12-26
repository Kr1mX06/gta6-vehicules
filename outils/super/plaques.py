import glob,os,numpy as np
PR=dict(vitello=(0,-2.107,.238),furia=(0,-2.103,.193),tempesta=(-.005,-2.025,.059),emerus=(0,-2.35,.133),thrax=(0,-2.15,.043),zorrusso=(0,-2.278,-.174),italirsx=(0,-2.201,-.009))
import sys
for v,(x0,y0,z0) in PR.items():
    if len(sys.argv)>1 and v not in sys.argv:continue
    T=[];K=[]
    for f in glob.glob(f'{v}/groups/*.npz'):
        d=dict(np.load(f));n=os.path.basename(f)[:-4]
        if 'tags' not in d:continue
        I=d['idx'].astype(int);T.append(d['pos'][I].astype(float));K+=[n+':'+str(d['tags'][x]).split('@')[0] for x in d['tag'][I[:,0]]]
    T=np.concatenate(T);K=np.array(K);m=(T[...,1].min(1)<-1.5)&(abs(T[...,0]).min(1)<.3)&(T[...,2].min(1)<.6);T=T[m];K=K[m];R=[]
    for dz in(.06,0,-.06):
        r=[]
        for dx in(-.13,-.06,0,.06,.13):
            p=np.array([x0+dx,z0+dz]);a,b,c=(T[:,i][:,[0,2]] for i in range(3));D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);D[abs(D)<1e-12]=np.nan
            w1=((p[0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(p[1]-a[:,1]))/D;w2=((b[:,0]-a[:,0])*(p[1]-a[:,1])-(p[0]-a[:,0])*(b[:,1]-a[:,1]))/D;ok=(w1>=0)&(w2>=0)&(w1+w2<=1)
            y=T[ok,0,1]+w1[ok]*(T[ok,1,1]-T[ok,0,1])+w2[ok]*(T[ok,2,1]-T[ok,0,1])
            if len(y):j=np.argmin(y);r.append(f'{1000*(y0-y[j]):+.0f}:{K[ok][j].split(":")[1][:6]}')
            else:r.append('vide')
        R.append(r)
    print(v,'plaque y',y0,'| mm ou plaque est EN RETRAIT (+) ou DEVANT (-) de carrosserie');[print('    ',*r) for r in R]
    e=np.load(f'{v}/groups/ecu.npz');q=e['pos'][e['idx'].astype(int)];t=[str(e['tags'][x]) for x in e['tag'][e['idx'].astype(int)[:,0]]];m=(q.mean(1)[:,1]<-1.6)&(abs(q.mean(1)[:,0])<.3)
    if m.any():
        A=np.linalg.norm(np.cross(q[m][:,1]-q[m][:,0],q[m][:,2]-q[m][:,0]),axis=1);b=q[m][A>.004].reshape(-1,3)
        if len(b):print('     notre plaque :',b.min(0).round(2).tolist(),b.max(0).round(2).tolist())
