# masque_visible.py <vis_0.npz> <F/V npz (option)> <sortie.npz> : centres des faces a jeter = jamais vues, ni voisines (sommet commun) d'une face vue
import sys,numpy as np
from collections import Counter
a=np.load(sys.argv[1]);g=np.load(sys.argv[2]);V,F=g['V'],g['F'];vu=a['vu'];assert len(F)==vu.shape[1] and abs(V[F].mean(1)-a['c']).max()<1e-6
_,w=np.unique(V.round(5),axis=0,return_inverse=True);w=w.ravel()[F];ok=vu.sum(0)>0;s=np.zeros(w.max()+1,bool);s[w[ok].ravel()]=1;ok2=ok|s[w].any(1)
jete=~ok2&~a['roue'];np.savez(sys.argv[3],c=a['c'][jete]);M=np.array([m.split('|')[1] for m in a['M']])
T,O,K=Counter(M[~a['roue']]),Counter(M[ok]),Counter(M[ok2&~a['roue']])
for m,n in T.most_common(14):print(f'{m[:36]:38}{n:7} vues {O[m]:6} gardees {K[m]:6}')
print('TOTAL',sum(T.values()),'vues',ok.sum(),'gardees',(ok2&~a['roue']).sum(),'jetees',jete.sum())
