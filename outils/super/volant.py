import sys,glob;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O
from PIL import Image
H=dict(vitello='cc782a6096986729',tempesta='0814dd16a74f787f',furia='eb5015bffbc30a47',emerus='7164f988d9c2a34d',thrax='db9f66b029a10184',zorrusso='028aedf71471c6fd',italirsx='58ab37f8234ffabd',bmw='62367f8c81abab61',porsche='92058099bf07c8f0')
def loc(c,nom='steeringwheel'):
    T,b,s=O.tris(c,{});k=c.bone_by_name[nom].index;W=O.mats(c)[k];return (T[b==k]-W[:3,3])@W[:3,:3]
def cercle(L):
    q=L.reshape(-1,3)[:,[0,2]];c=np.array([0,(q[:,1].max()+q[:,1].min())/2])
    for _ in range(15):
        a=np.arctan2(*(q-c).T[::-1]);r=np.linalg.norm(q-c,axis=1);p=[]
        for t in np.radians(np.arange(-20,201,4)):      # haut et cotes, sans meplat du bas
            m=abs((a-t+np.pi)%(2*np.pi)-np.pi)<.04
            if m.any():j=np.flatnonzero(m)[r[m].argmax()];p.append(q[j])
        p=np.array(p);A=np.c_[2*p,np.ones(len(p))];z=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0];n=z[:2];R=np.sqrt(z[2]+n@n);e=abs(np.linalg.norm(p-n,axis=1)-R)
        if np.linalg.norm(n-c)<1e-5:break
        c=n
    return c,R,np.median(e)
if __name__=='__main__':
    im=[]
    for v,h in H.items():
        c=V.load(f'final/{v}/hi');L=loc(c)
        if not len(L):print(v,'aucune piece sur os volant',[b.name for b in c.bones if 'steer' in b.name]);continue
        n,R,e=cercle(L);a,Ra,_=cercle(loc(V.load(glob.glob('../../donor/*/raw_hash_'+h)[0])));print(v,'centre',(n*1000).round(1),'mm rayon',round(R,3),'ecart cercle mm',round(e*1000,1),'| origine',(a*1000).round(1),round(Ra,3))
        k=np.zeros((260,260,3),'u1')
        for t in L[:,:,[0,2]]:
            for u in np.linspace(0,1,6):
                for i in range(3):
                    x=(t[i]*(1-u)+t[(i+1)%3]*u)*600;X,Y=int(130+x[0]),int(130-x[1])
                    if 0<=X<260 and 0<=Y<260:k[Y,X]=(170,170,170)
        for t in np.linspace(0,6.283,700):k[int(130-600*(n[1]+R*np.sin(t)))%260,int(130+600*(n[0]+R*np.cos(t)))%260]=(255,60,60)
        k[127:134,127:134]=(60,255,60);im.append(k)
    Image.fromarray(np.vstack([np.hstack(im[:4]),np.hstack(im[4:8])])).save(sys.argv[1])
