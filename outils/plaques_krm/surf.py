# surface arriere dans archive finie, autour de l'os plate_r
import sys,numpy as np;import paq
def tout(c,q=None):
    T=[];K=[]
    for m in c.models:
        if m.level:continue
        for g in m.geometries:
            P=g.positions();t=np.array(g.triangles).reshape(-1,3)
            if len(t):T.append(P[t]);K+=['%d.%d'%(m.index,g.index)]*len(t)
    return np.concatenate(T),np.array(K)
def osm(c):
    W=[]
    for b in c.bones:
        x,y,z,w=b.rotation;M=np.eye(4);M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];M[:3,3]=b.translation;W.append(M if b.parent<0 else W[b.parent]@M)
    return {b.name:W[i][:3,3] for i,b in enumerate(c.bones)}
def ray(T,K,x,z):
    a,b,c=(T[:,i][:,[0,2]] for i in range(3));D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);D=np.where(abs(D)<1e-12,np.nan,D)
    u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(z-a[:,1]))/D;w=((b[:,0]-a[:,0])*(z-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/D;ok=(u>=0)&(w>=0)&(u+w<=1)
    if not ok.any():return np.nan,'-'
    y=T[ok,0,1]+u[ok]*(T[ok,1,1]-T[ok,0,1])+w[ok]*(T[ok,2,1]-T[ok,0,1]);j=np.argmin(y);return y[j],K[ok][j]
if __name__=='__main__':
    for v in sys.argv[1:]:
        c,g,_=paq.charge(v,'hi');o=osm(c);T,K=tout(c);m=(T[...,1].min(1)<-1.2)&(abs(T[...,0]).min(1)<.45);T=T[m];K=K[m];p=o['plate_r'];print('##',v,'plate_r',p.round(3),{k:o[k].round(2).tolist() for k in o if 'platelight' in k})
        for z in np.arange(round(p[2]+.35,2),p[2]-.5,-.03):print('  z%.2f'%z,*['%.3f:%s'%ray(T,K,x,z) for x in(-.27,-.15,0,.15,.27)])
        u=g.channels[28];print('uv code',hex(u.code),u.size,g.elements(28)[:2].tolist());P=g.positions();uv=(g.elements(28).copy().view('<i2').reshape(g.count,-1)[:,:2]/8192)
        for k in g.meshlets:
            I=np.array(k.vertices);t=P[I]
            if t[:,1].max()<-1.5:print('  haut/v',np.corrcoef(t[:,2],uv[I,1])[0,1].round(2),'droite x/u',np.corrcoef(t[:,0],uv[I,0])[0,1].round(2))
