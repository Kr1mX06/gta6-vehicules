"""catalogue.py : exporte (version moyenne) et dessine de face les jantes candidates du jeu -> game/custom/jantes/cat_*.png"""
import sys,json,subprocess,glob,os,shutil,struct,base64,numpy as np;sys.path.insert(0,'tools');from gta6hash import hash64
from concurrent.futures import ThreadPoolExecutor;from PIL import Image,ImageDraw
A='game/donor/vehicles_wheels/';H={int(r['hash'],16) for r in json.load(open(A+'liste.json',encoding='utf8'))};N={int(k,16):v for k,v in json.load(open(A+'noms.json')).items()}
for c in('uni_10_alloy','uni_00_alloy','uni_90_alloy','uni_80_alloy','uni_70_alloy','uni_alloy','uni_steel','hotrod','uni_10_steel','uni_90_steel','uni_00_steel','uni_80_steel','uni_70_steel','uni_10_classic','uni_00_suv','uni_90_suv','motorbike_wheelchair'):
    for i in range(0,60):
        for s in('','_hi','_mid'):
            n=f'rim_{c}_{i:03d}{s}';h=hash64(n)
            if h in H:N[h]=n
print('nommees',len(N),flush=True)
C=sorted(int(r['hash'],16) for r in json.load(open(A+'liste.json',encoding='utf8')) if r['kind']=='drawable' and int(r['hash'],16) not in N);print(len(C),'inconnus',flush=True)
D=A+'inc/'
def ex(h):
    n=f'{h:016x}'
    o=D+n
    if not glob.glob(o+'/**/*.gltf',recursive=True):subprocess.run(['cmd','/c',r'bin\openrage-wsl.cmd','rpf9','export',A+'vehicles_wheels.rpf','--out',o,'--kind','drawable','--under',f'vehicles_wheels.rpf/hash_{n}.drawable','--exe','game/eboot.self.bin'],capture_output=True)
with ThreadPoolExecutor(2) as p:list(p.map(ex,C))
def lire(n):
    g=glob.glob(D+n+'/**/*.gltf',recursive=True)
    if not g:return None
    d=json.load(open(g[0]));B=[]
    for b in d['buffers']:u=b['uri'];B.append(base64.b64decode(u.split(',')[1]) if u.startswith('data:') else open(os.path.join(os.path.dirname(g[0]),u),'rb').read())
    def acc(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC3':3}[a['type']];s=np.dtype(t).itemsize*k;st=v.get('byteStride') or s;o=v.get('byteOffset',0)+a.get('byteOffset',0);b=np.frombuffer(B[v['buffer']],np.uint8)
        return np.stack([b[o+j*st:o+j*st+s] for j in range(a['count'])]).copy().view(t).reshape(-1,k)
    T=[]
    for m in d['meshes']:
        for p in m['primitives']:P=acc(p['attributes']['POSITION']);I=acc(p['indices']).reshape(-1,3).astype(int);T.append(P[I])
    return np.concatenate(T).astype(float)
S=230
def dessin(T,sg):
    Z=np.full((S,S),-9.);O=np.full((S,S),20,np.uint8);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1)+1e-12;L=abs(n[:,0])/l*.65+abs(n[:,2]+n[:,1]*.4)/l*.35
    s=np.stack([T[...,1]*sg,T[...,2]],-1) if np.ptp(T[...,2])>.8 else T[...,:2];q=(s*.96+.5)*S
    for i in range(len(T)):
        a,b,c=q[i];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-6:continue
        x0,y0=np.floor(q[i].min(0)).astype(int).clip(0,S-1);x1,y1=np.ceil(q[i].max(0)).astype(int).clip(0,S-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;z=(T[i][0,0]*(1-u-w)+T[i][1,0]*u+T[i][2,0]*w)*sg;R=(slice(y0,y1+1),slice(x0,x1+1));k=(u>=0)&(w>=0)&(u+w<=1)&(z>Z[R]);Z[R]=np.where(k,z,Z[R]);O[R]=np.where(k,int(30+225*L[i]),O[R])
    v=Z>-8;O=np.where(v,(O*(.45+.55*((Z-Z[v].min())/(np.ptp(Z[v])+1e-9)).clip(0,1))),12).astype(np.uint8);return O[::-1]
K=[]
for n in C:
    T=lire(f'{n:016x}')
    if T is not None and len(T)>300:K.append(n)
C=K;print(len(C),'dessinables',flush=True)
for p in range(0,len(C),24):
    o=Image.new('L',(S*8,(S+14)*3));dr=ImageDraw.Draw(o)
    for i,n in enumerate(C[p:p+24]):
        T=lire(f'{n:016x}')
        if T is None:continue
        x,y=i%8*S,i//8*(S+14);o.paste(Image.fromarray(dessin(T,-1)),(x,y+14));dr.text((x+3,y+2),f'{n:016x}'+f' {len(T)}',fill=255)
    o.save(f'game/custom/jantes/inc_{p//24}.png');print('planche',p//24,flush=True)
