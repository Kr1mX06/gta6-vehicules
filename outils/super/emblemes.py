"""emblemes.py : lit dans le .glb les faces a embleme (matieres Badge, Plate, TexturedB...) dans le repere du jeu, sans blender. charge(voiture) -> liste amas {c,n,P(t,3,3),U(t,3,2),mat,im}"""
import json,struct,sys,io,math,numpy as np
from pathlib import Path
from PIL import Image
S=Path('C:/ps5-autoloader/krims-menu/vimod/game/custom/super')
RELIEF={}   # (voiture, image couleur) -> image de relief
def env(v):return dict(l.split('=',1) for l in (S/v/'env').read_text().split('\n') if '=' in l)
def charge(v,mots=('Badge','Plate','TexturedB','2024TexturedA'),lien=.012,tout=False):
    e=env(v);CM=json.load(open(S/'../../../tools/import/models'/(json.load(open(S/v/'outil.json',encoding='utf8'))['carte']+'.json'),encoding='utf8'));AX=[float(x) for x in e['ESSIEUX'].split(',')]
    raw=open(S/v/'src'/e['GLB'],'rb').read();n=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+n]);B=raw[28+n:]
    def acc(i):
        a=g['accessors'][i];b=g['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=b.get('byteOffset',0)+a.get('byteOffset',0);s=b.get('byteStride',0);z=np.dtype(t).itemsize*k
        if s and s!=z:return np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',s*(a['count']-1)+z,o),(a['count'],z),(s,1)).copy().view(t).reshape(-1,k)
        return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
    def mat(d):
        if 'matrix' in d:return np.array(d['matrix'],float).reshape(4,4).T
        M=np.eye(4);x,y,z,w=d.get('rotation',(0,0,0,1));s=d.get('scale',(1,1,1));M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(s);M[:3,3]=d.get('translation',(0,0,0));return M
    imp=CM.get('import',{});a=math.radians(imp.get('turn_z_deg',0));R=np.array([[math.cos(a),-math.sin(a),0,0],[math.sin(a),math.cos(a),0,0],[0,0,1,0],[0,0,0,1]])@np.diag([imp.get('scale',1)]*3+[1])@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
    W={}
    def va(i,M):
        W[i]=M@mat(g['nodes'][i]);[va(c,W[i]) for c in g['nodes'][i].get('children',[])]
    [va(i,R) for i in g['scenes'][g.get('scene',0)]['nodes']]
    nom={d.get('name',''):W[i][:3,3] for i,d in enumerate(g['nodes']) if i in W};hubs=[np.array(h) for h in CM['wheels'].get('hubs',[])]+[nom[x] for x in CM['wheels'].get('empties',[])]
    f=[h for h in hubs if h[1]>0];r=[h for h in hubs if h[1]<0];fy=np.mean([h[1] for h in f]);ry=np.mean([h[1] for h in r]);hz=np.mean([h[2] for h in hubs]);sc=(AX[0]-AX[1])/(fy-ry)
    fit=lambda p:np.c_[p[:,0]*sc,(p[:,1]-(fy+ry)/2)*sc+(AX[0]+AX[1])/2,(p[:,2]-hz)*sc+AX[2]]
    T=[]
    for i,d in enumerate(g['nodes']):
        if 'mesh' not in d or i not in W or 'Icosphere' in d.get('name',''):continue
        for p in g['meshes'][d['mesh']]['primitives']:
            m=g['materials'][p['material']];nm=m['name']
            if not tout and (not any(k in nm for k in mots) or 'License' in nm or 'Wheel' in nm):continue
            M=W[i];P=fit(acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]);U=acc(p['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(P),2));I=acc(p['indices']).reshape(-1,3).astype(int)
            if np.linalg.det(M[:3,:3])<0:I=I[:,::-1]
            t=m.get('pbrMetallicRoughness',{}).get('baseColorTexture');k_=None if t is None else g['textures'][t['index']]['source'];T.append((P[I],U[I],nm,k_,d.get('name','')));q=m.get('normalTexture');q and k_ is not None and RELIEF.__setitem__((v,k_),g['textures'][q['index']]['source'])
    def image(k):
        b=g['bufferViews'][g['images'][k]['bufferView']];return Image.open(io.BytesIO(B[b.get('byteOffset',0):b.get('byteOffset',0)+b['byteLength']])).convert('RGBA')
    if tout:return T,image
    A=[]
    for P,U,nm,im,ob in T:   # amas : faces a sommets communs ou proches (lien)
        q=P.reshape(-1,3);_,w=np.unique(np.round(q/.0005),axis=0,return_inverse=True);w=w.ravel().reshape(-1,3);r=np.arange(w.max()+1)
        while 1:
            m=r[w].min(1);z=r.copy();[np.minimum.at(z,w[:,k],m) for k in range(3)];z=z[z]
            if (z==r).all():break
            r=z
        l=r[w[:,0]]
        for k in np.unique(l):
            s=l==k;p=P[s];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);A.append(dict(P=p,U=U[s],mat=nm,im=im,n=n.sum(0)/(np.linalg.norm(n.sum(0))+1e-12),aire=np.linalg.norm(n,axis=1).sum()/2,c=(p.min((0,1))+p.max((0,1)))/2,t=np.ptp(p.reshape(-1,3),0).max(),ob=ob))
    return A,image
if __name__=='__main__':
    for v in sys.argv[1:]:
        A,im=charge(v);print('==',v,len(A));(S/v/'emb').mkdir(exist_ok=True)
        for k in sorted({a['im'] for a in A if a['im'] is not None}):x=im(k);x.save(S/v/'emb'/f'im{k}.png');print('  image',k,x.size,'alpha' if np.asarray(x)[...,3].min()<250 else 'opaque')
        vu=[]
        for a in sorted(A,key=lambda a:-a['aire']):
            if a['aire']<1.5e-5:continue
            u=a['U'].reshape(-1,2);print('  c',np.round(a['c'],3).tolist(),'n',np.round(a['n'],1).tolist(),'t%.3f'%a['t'],'tri',len(a['P']),'im',a['im'],'uv',np.round(np.r_[u.min(0),u.max(0)],3).tolist(),a['mat'][-18:])
