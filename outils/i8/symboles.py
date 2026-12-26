"""Faces of the source car that carry a drawing in the interior atlas (buttons, symbols), exact, with their UV."""
import json,struct,sys
import numpy as np
from PIL import Image
# the model's V runs up: read as is, every word is mirrored
GLB='game/custom/i8glb/src/source/2015-bmw-i8_xs_car.glb';W='game/custom/i8v11/'
def lis():
    raw=open(GLB,'rb').read();n=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+n]);B=raw[28+n:]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0);z=np.dtype(t).itemsize*k
        if s and s!=z:return np.stack([np.frombuffer(B,t,k,o+s*i) for i in range(a['count'])])
        return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
    def mat(d):
        if 'matrix' in d:return np.array(d['matrix']).reshape(4,4).T
        M=np.eye(4);x,y,z,w=d.get('rotation',(0,0,0,1));s=d.get('scale',(1,1,1))
        M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(s);M[:3,3]=d.get('translation',(0,0,0));return M
    out=[]
    def va(i,M):
        d=g['nodes'][i];M=M@mat(d)
        if 'mesh' in d:
            for p in g['meshes'][d['mesh']]['primitives']:
                m=g['materials'][p['material']]
                if 'InteriorB' in m['name']:
                    P=acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3];N=acc(p['attributes']['NORMAL'])@np.linalg.inv(M[:3,:3]);U=acc(p['attributes']['TEXCOORD_0'])*[1,-1];I=acc(p['indices']).reshape(-1,3).astype(int)
                    out.append((d.get('name',''),m['name'],P,N/np.linalg.norm(N,axis=1,keepdims=True),U,I))
        for c in d.get('children',[]):va(c,M)
    for r in g['scenes'][g.get('scene',0)]['nodes']:va(r,np.eye(4))
    return out
S=.9832
def fit(P):     # glTF (y up, 1/100 m) -> donor frame, as in model_car_groups (scale 100, half turn, axles)
    return np.stack([-P[:,0]*100*S,P[:,2]*100*S+.0067,(P[:,1]*100-.348)*S+.0521],1)
def dirs(N):return np.stack([-N[:,0],N[:,2],N[:,1]],1)
def dessins(seuil=70):
    """(pos, nrm, uv) per corner of every atlas face that shows a drawing."""
    im=np.asarray(Image.open('game/custom/i8glb/src/textures/gltf_embedded_4.png').convert('RGB')).astype(int);R=[]
    w=np.array([(i,j,14-i-j) for i in range(15) for j in range(15-i)])/14
    for n,m,P,N,U,I in lis():
        uv=np.einsum('sk,tkc->tsc',w,U[I].astype(float))%1
        c=im[(uv[...,1]*512).astype(int)%512,(uv[...,0]*512).astype(int)%512]
        k=(c.max(1)-c.min(1)).max(1)>seuil
        R.append((fit(P)[I[k]],dirs(N)[I[k]],U[I[k]]))
    return [np.concatenate(x) for x in zip(*R)]
if __name__=='__main__':
    from numpy.linalg import norm
    d=np.load(W+'groups/int_a.npz');b=np.load(W+'groups/int_b.npz');G=np.concatenate([d['pos'],b['pos']])
    p,n,u=dessins();c=p.mean(1);e=np.array([norm(G-x,axis=1).min() for x in c]);A=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
    print('faces',len(p),'ecart au groupe median/90%',np.median(e).round(4),np.percentile(e,90).round(4),'aire cm2',np.percentile(A*1e4,[5,50,95]).round(2),'coins uniques',len(np.unique(np.round(np.c_[p.reshape(-1,3),u.reshape(-1,2)],4),axis=0)))
    H,yy=np.histogram(c[:,1],8);print('y',H.tolist(),yy.round(2).tolist())
