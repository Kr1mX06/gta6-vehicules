"""cages_ctrl.py <voitures...> : canal 33 du modele final : la place dans la cage redonne-t-elle la position ? (cellules calees sur la voiture d'origine, tous niveaux) ; forme os : place locale."""
import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvert9 as W,ouvre as O
def lit(c,lv):
    for M in c.models:
        if M.level!=lv:continue
        f=c.palette_map(M)
        for g in M.geometries:
            if g.count<4 or 33 not in g.channels:continue
            e=np.ascontiguousarray(np.asarray(g.elements(33)).astype(np.uint8)).view('<u2').reshape(g.count,4).astype(float)
            b=np.array([min(f(int(k)),len(c.bones)-1) for k in W.lu(g)]) if g.joints() is not None else np.zeros(g.count,int)
            yield f'{M.index}.{g.index}',g,e,b
def base(e):
    u=e[:,1:]/65535;x,y,z=u.T;return np.c_[np.ones(len(e)),x,y,z,x*y,x*z,y*z,x*y*z]
import glob
H=dict(vitello='cc782a6096986729',tempesta='0814dd16a74f787f',furia='eb5015bffbc30a47',emerus='7164f988d9c2a34d',thrax='db9f66b029a10184',zorrusso='028aedf71471c6fd',italirsx='58ab37f8234ffabd',bmw='62367f8c81abab61',porsche='92058099bf07c8f0')
for v in (sys.argv[1:] if __name__=="__main__" else []):
    A={};src=glob.glob(f'../../donor/*/raw_hash_{H[v]}')
    for m,ls in([(V.load(x),(0,1,2,3)) for x in src]+[(V.load(f'final/{v}/mid'),(1,))]):
        for lv in ls:
            for n,g,e,b in lit(m,lv):
                for k in np.unique(e[:,0]):s=e[:,0]==k;A.setdefault(int(k),[]).append((e[s],g.positions()[s]))
    print(v,'origine',src)
    F={}
    for k,l in A.items():
        if k>=32768:continue
        e=np.concatenate([x[0] for x in l]);p=np.concatenate([x[1] for x in l]);B=base(e) if len(e)>=16 else base(e)[:,:4]
        if len(e)<5:continue
        X,_,r,_=np.linalg.lstsq(B,p,rcond=None);er=np.linalg.norm(B@X-p,axis=1)
        if r==B.shape[1] and er.max()<.02:F[k]=X
    for q in('hi','mid'):
        c=V.load(f'final/{v}/{q}');tot=bad=0;non={}
        for n,g,e,b in lit(c,0):
            p=g.positions()
            for k in np.unique(e[:,0]):
                s=e[:,0]==k;k=int(k)
                if k>=32768:non[k-32768]=non.get(k-32768,0)+int(s.sum());continue
                if k not in F:non[('cell',k)]=int(s.sum());continue
                B=base(e[s])[:,:len(F[k])];d=np.linalg.norm(B@F[k]-p[s],axis=1);tot+=len(d);w=d>.03;bad+=int(w.sum())
                if w.any():print(v,q,n,hex(g.shader_hash>>16),'cage',k,{c.bone_name(int(x)):int((b[s][w]==x).sum()) for x in np.unique(b[s][w])},'n',int(w.sum()),'max %.2f m'%d.max(),p[s][w].min(0).round(2),p[s][w].max(0).round(2))
        print(v,q,'cages calees',len(F),'controles',tot,'faux',bad,'autres',{(c.bone_name(k) if isinstance(k,int) and k<len(c.bones) else k):x for k,x in non.items()},flush=True)
