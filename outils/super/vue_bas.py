"""vue_bas.py <png> <voitures...> : modele de chargement d'origine (gauche) / notre (droite)"""
import sys,json,glob,numpy as np;sys.argv0=sys.argv[:];sys.path[:0]=['../../../tools/research','.'];import ouvre as O;from PIL import Image
src=open('bas.py',encoding='utf8').read();i=src.index('D=dict(');ns={};exec(src[i:src.index('\n',i)],ns);L=[]
for v in sys.argv[2:]:
    a,n=ns['D'][v];d=f'../../donor/vehicles_cars_{a}/export/vehicles_cars_{a}.rpf/{n}/';g=json.load(open(glob.glob(d+'*.gltf')[0]));b=open(d+g['buffers'][0]['uri'],'rb').read()
    def acc(i,t,k):
        q=g['accessors'][i];w=g['bufferViews'][q['bufferView']];s=w.get('byteStride') or np.dtype(t).itemsize*k;o=w.get('byteOffset',0)+q.get('byteOffset',0);return np.stack([np.frombuffer(b,t,k,o+j*s) for j in range(q['count'])])
    T=[];C=[]
    for m in g['meshes']:
        for p in m['primitives']:
            P=acc(p['attributes']['POSITION'],'<f4',3).astype(float);q=g['accessors'][p['indices']];I=acc(p['indices'],{5123:'<u2',5125:'<u4',5121:'u1'}[q['componentType']],1).ravel().astype(int).reshape(-1,3);T.append(P[I]);id_=(acc(p['attributes']['COLOR_0'],'<f4',4)[:,3]*255).round() if 'COLOR_0' in p['attributes'] else np.zeros(len(P));C.append(np.where((id_[I[:,0]]<6)[:,None],(215.,170,40),(60,60,64)))
    T=np.concatenate(T);C=np.concatenate(C);e=np.load(f'{v}/bas/corps.npz');I=e['idx'].astype(int);U=e['pos'][I].astype(float);K=np.array([(215.,170,40),(60,60,64),(70,110,160)])[e['tag'][I[:,0]]]
    L.append(np.hstack([O.raster(t,c,np.array(p,float),(0,0,.2),44,480,270) for t,c in((T,C),(U,K)) for p in((-4,4.2,1.6),(-3.8,-4.6,1.8))]))
Image.fromarray(np.vstack(L)).save(sys.argv[1])
