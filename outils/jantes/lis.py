import json,glob,os,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def charge(dos):
    g=glob.glob(dos+'/**/*.gltf',recursive=True)[0];d=json.load(open(g));b=bytearray(open(os.path.join(os.path.dirname(g),d['buffers'][0]['uri']),'rb').read());return g,d,b
def acc(d,b,i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);k=NC[a['type']];s=t.itemsize*k;st=v.get('byteStride') or s;o=v.get('byteOffset',0)+a.get('byteOffset',0);B=np.frombuffer(bytes(b),np.uint8)
    return np.lib.stride_tricks.as_strided(B[o:],(a['count'],s),(st,1)).copy().view(t).reshape(-1,k),a.get('normalized',False)
