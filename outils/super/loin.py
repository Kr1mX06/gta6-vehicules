"""loin.py <super|hyper|sport|europe> [ecrit] : modele moyen (_mid) = niveau 0 a nous jusqu'a 30 m, niveau 1 = voiture D'ORIGINE du jeu au-dela (amortisseurs, aileron, pare-chocs d'origine : noir elastique a l'apparition,
lame a ~30 m, pieces visibles seulement de loin). Distance du niveau 0 (drawable +0x70) 30 -> 9998 : notre modele a toute distance. A refaire apres chaque assemblage."""
import sys,json,struct,numpy as np,vraies_matieres as Z;V=Z.V
n=sys.argv[1];W=sys.argv[-1]=='ecrit';S=Z.S;st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
F=open(Z.A[n],'r+b' if W else 'rb')
C={v:h[1] for v,(a,*h) in Z.H.items() if a==n or n=='europe' and a=='sport' and Z.A[n].endswith('sport.rpf')}   # archive sport europe : contient aussi SF90, BMW, Porsche
for v,m in C.items():
    d=V.load(S+f'{v}/fen/mid' if v not in('bmw','porsche') else Z.I8+m).drawable;at=st[m]+16+d+0x70;F.seek(at);x=struct.unpack('<4f',F.read(16));assert x[1:]==(9998.,)*3 and x[0] in(30.,9998.),x
    if W and x[0]!=9998.:F.seek(at);F.write(struct.pack('<f',9998.))
    F.seek(at);print(v,x[0],'->',struct.unpack('<f',F.read(4))[0],'ECRIT' if W else 'lecture')
