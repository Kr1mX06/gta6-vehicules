# place de plaque arriere : os plate_r, surface de carrosserie derriere, rectangle libre dans image de logos
import sys,glob,os,numpy as np
sys.path.insert(0,'../../../tools/research');import vehfmt as V
from PIL import Image
def osp(c):
    W=[]
    for b in c.bones:
        x,y,z,w=b.rotation;M=np.eye(4);M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];M[:3,3]=b.translation;W.append(M if b.parent<0 else W[b.parent]@M)
    return {b.name:(W[i][:3,3].round(3).tolist(),c.bones[b.parent].name if b.parent>=0 else None) for i,b in enumerate(c.bones)}
def tri(d,g):
    T=[];K=[]
    for f in glob.glob(f'{d}/{g}/*.npz'):
        e=dict(np.load(f));
        if 'tags' not in e:continue
        I=e['idx'].astype(int);T.append(e['pos'][I].astype(float));K+=[os.path.basename(f)[:-4]+':'+str(e['tags'][x]) for x in e['tag'][I[:,0]]]
    return np.concatenate(T),np.array(K)
def ray(T,K,x,z):
    a,b,c=(T[:,i][:,[0,2]] for i in range(3));p=np.array([x,z]);D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);D=np.where(abs(D)<1e-12,np.nan,D)
    u=((p[0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(p[1]-a[:,1]))/D;w=((b[:,0]-a[:,0])*(p[1]-a[:,1])-(p[0]-a[:,0])*(b[:,1]-a[:,1]))/D;ok=(u>=0)&(w>=0)&(u+w<=1)
    if not ok.any():return None
    y=T[ok,0,1]+u[ok]*(T[ok,1,1]-T[ok,0,1])+w[ok]*(T[ok,2,1]-T[ok,0,1]);j=np.argmin(y);return y[j],K[ok][j]
if __name__=='__main__':
    for v in('rs6','m5','tempesta'):
        c=V.load(f'{v}/fen/hi');o=osp(c);print('##',v,{k:o[k] for k in o if 'plate' in k})
        T,K=tri(v,'groups');T0=T;m=(T[...,1].min(1)<-1.2)&(abs(T[...,0]).min(1)<.45);T=T[m];K=K[m];x0,_,z0=o['plate_r'][0]
        for dz in np.arange(.5,-.55,-.05):
            r=[ray(T,K,x0+dx,z0+dz) for dx in(-.3,-.2,0,.2,.3)];print('  z%.2f'%(z0+dz),*['%.3f:%s'%(q[0],q[1].split('@')[0].split(':')[0][:6]+'/'+q[1].split('.')[-1][:5]) if q else '-' for q in r])
        a=np.asarray(Image.open(v+'/atlas.png').convert('RGB')).astype(int);n=a.shape[0]
        for g in('groups','groups_mid'):
            e=dict(np.load(f'{v}/{g}/ecu.npz'));uv=e['uv'];print('  ',g,'uv',uv.min(0).round(2),uv.max(0).round(2))
