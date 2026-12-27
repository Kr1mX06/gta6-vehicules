"""fusionne.py <groupe cible.npz> <groupe source.npz> : ajoute la source a la cible (memes champs), source renommee .npz.pris"""
import sys,os,numpy as np
a=dict(np.load(sys.argv[1]));b=dict(np.load(sys.argv[2]));t=[str(x) for x in a['tags']];r=[]
for x in b['tags']:
    if str(x) not in t:t.append(str(x))
    r.append(t.index(str(x)))
o=len(a['pos']);a['idx']=np.concatenate([a['idx'],b['idx']+o]).astype('u4')
for k in('pos','nrm','uv'):a[k]=np.concatenate([a[k],b[k]])
[a.__setitem__(k,np.concatenate([a[k],np.full((len(b['pos']),a[k].shape[1]),np.nan,a[k].dtype)])) for k in('uv1','tan') if k in a]   # champs de matiere.py : NaN = garde
a['tag']=np.concatenate([a['tag'],np.array(r)[b['tag']].astype(a['tag'].dtype)]);a['tags']=np.array(t);assert not set(a)-{'pos','nrm','uv','idx','tag','tags','uv1','tan'},set(a);np.savez(sys.argv[1],**a);os.replace(sys.argv[2],sys.argv[2]+'.pris');print(sys.argv[1],len(a['pos']),len(a['idx']),t)
