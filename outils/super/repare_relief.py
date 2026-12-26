import numpy as np,glob,os
# Senna : repart de l'original, enleve seulement triangles deplaces
for g in('groups','groups_mid'):
    for n in('hab_a','hab_b','trim_a'):
        o=dict(np.load(f'emerus/{g}/avant_ext/{n}.npz'));c=np.load(f'emerus/{g}/{n}.npz')
        cle=lambda d:[(t,)+tuple(x) for t,x in zip(d['tags'].astype(str)[d['tag'][d['idx'][:,0]]],np.sort(d['pos'][d['idx'].astype(int)].astype(float).round(5),axis=1).reshape(-1,9).tolist())]
        from collections import Counter
        r=Counter(cle(c));m=[]
        for k in cle(o):
            m.append(r[k]>0);r[k]-=1
        m=np.array(m);I=o['idx'][m];u,j=np.unique(I,return_inverse=True);o['idx']=j.reshape(-1,3).astype(o['idx'].dtype)
        for k in('pos','nrm','uv','tag','tan','uv1'):o[k]=o[k][u]
        print(g,n,'tri',len(I),'attendu',len(c['idx']),'sommets',len(u));assert len(I)==len(c['idx']);np.savez(f'emerus/{g}/{n}.npz',**o)
# autres : rallonge relief des sommets ajoutes depuis version proche
for v in('italirsx','vitello','tempesta','thrax'):
    for f in glob.glob(f'{v}/groups_mid/*.npz'):
        d=dict(np.load(f))
        if 'uv1' not in d or len(d['uv1'])==len(d['pos']):continue
        h=np.load(f.replace('groups_mid','groups'));n0=len(d['uv1']);M={tuple(x):i for i,x in enumerate(np.c_[h['pos'],h['nrm'],h['uv']].astype(np.float32).tolist())};i=[M[tuple(x)] for x in np.c_[d['pos'],d['nrm'],d['uv']][n0:].astype(np.float32).tolist()]
        for k in('uv1','tan'):d[k]=np.concatenate([d[k],h[k][i]])
        np.savez(f,**d);print(f,'+',len(i),'sommets');assert all(len(d[k])==len(d['pos']) for k in('nrm','uv','tag','uv1','tan'))
