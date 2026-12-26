"""soude_vernis.py : vernis BMW, sommets au meme point, meme piece, normales a <40 deg -> 1 seul (repart de .avant_soude, ecrit .avant_nrm ; relancer normales.py bmw apres)"""
import os,shutil,numpy as np
for g in('groups','groups_mid'):
    f=f'../i8v11/{g}/glass.npz.avant_nrm'
    if not os.path.exists(f+'.avant_soude'):shutil.copy2(f,f+'.avant_soude')
    with open(f+'.avant_soude','rb') as h:d=dict(np.load(h))
    K={};m=np.zeros(len(d['pos']),int);G=[];N=d['nrm']/np.linalg.norm(d['nrm'],axis=1)[:,None]
    for i,p in enumerate(np.round(d['pos'].astype(float)/2e-4).astype(int)):
        L=K.setdefault((*p,int(d['tag'][i])),[])
        for j in L:
            if N[G[j][0]]@N[i]>np.cos(np.radians(40)):m[i]=j;G[j].append(i);break
        else:m[i]=len(G);L.append(len(G));G.append([i])
    q=np.array([x[0] for x in G]);e={k:(v[q] if k not in('idx','tags') else v) for k,v in d.items()};n=np.array([N[x].sum(0) for x in G]);e['nrm']=(n/np.linalg.norm(n,axis=1)[:,None]).astype(d['nrm'].dtype)
    I=m[d['idx'].astype(int)];ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]);e['idx']=I[ok].astype(d['idx'].dtype)
    with open(f,'wb') as h:np.savez(h,**e)
    print(g,'sommets',len(m),'->',len(G),'triangles',len(ok),'->',ok.sum())
