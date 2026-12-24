# lettres arriere vues de dos : source contre groups/groups_mid. lettres_vue.py <sortie.png>
import struct,json,sys,numpy as np
from PIL import Image,ImageDraw
b=open('game/custom/porsche/src/porsche_911_cab.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[20+n+8:]
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride');z=np.dtype(dt).itemsize*k
    if st and st!=z:return np.stack([np.frombuffer(B,dt,k,o+j*st) for j in range(a['count'])])
    return np.frombuffer(B,dt,a['count']*k,o).reshape(-1,k)
par={c:i for i,x in enumerate(g['nodes']) for c in x.get('children',[])}
def mat(i):
    M=np.eye(4)
    while i is not None:
        x=g['nodes'][i]
        if 'matrix' in x:L=np.array(x['matrix']).reshape(4,4).T
        else:
            L=np.eye(4);q=x.get('rotation',[0,0,0,1]);a,b2,c,d=q
            L[:3,:3]=np.array([[1-2*(b2*b2+c*c),2*(a*b2-c*d),2*(a*c+b2*d)],[2*(a*b2+c*d),1-2*(a*a+c*c),2*(b2*c-a*d)],[2*(a*c-b2*d),2*(b2*c+a*d),1-2*(a*a+b2*b2)]])*np.array(x.get('scale',[1,1,1]));L[:3,3]=x.get('translation',[0,0,0])
        M=L@M;i=par.get(i)
    return M
SRC=[]
for i,nd in enumerate(g['nodes']):
    if 'mesh' not in nd:continue
    M=mat(i)
    for p in g['meshes'][nd['mesh']]['primitives']:
        P=acc(p['attributes']['POSITION'])@M[:3,:3].T*100+M[:3,3]*100;T=acc(p['indices']).reshape(-1,3).astype(int);SRC.append((nd['name'],g['materials'][p['material']]['name'],P,T))
if __name__=='__main__':
    A=np.concatenate([s[2] for s in SRC]);print('source',A.min(0),A.max(0))
    for nm,mt,P,T in SRC:
        c=P[T].mean(1);k=(abs(c[:,0])<.3)&(abs(c[:,2])>1.9)&(c[:,1]>.6)&(c[:,1]<1.1)
        for s in(-1,1):
            q=k&(np.sign(c[:,2])==s)
            if q.sum()>40:print(s,nm[:45],mt,q.sum(),'/',len(T),c[q].min(0).round(3),c[q].max(0).round(3))
