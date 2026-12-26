"""extrait_fin.py <voiture europe> : tranche hi + mid de l'archive finie -> final/<voiture>/"""
import sys,json,os,numpy as np,vraies_matieres as Z;V=Z.V;v=sys.argv[1];a,*h=Z.H[v];D=np.memmap(Z.A[a],np.uint8,'r');st={r['hash'][2:].lower():r['start'] for r in json.load(open(Z.S+v+'/liste.json',encoding='utf8'))}
for q,x in zip(('hi','mid'),h):
    c=V.load(Z.S+f'{v}/fen/{q}');n,m=len(c.v),len(c.p);at=st[x]+16;d=Z.S+f'final/{v}/{q}';os.makedirs(d,exist_ok=True);open(d+'/x.virtual','wb').write(D[at:at+n].tobytes());open(d+'/x.physical','wb').write(D[at+n:at+n+m].tobytes())
