"""paquets_ctrl.py <voitures...> : modele final : os annonce par paquet = os des sommets ? + paquets a plusieurs os ; compare a l'origine"""
import sys,glob;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvert9 as W;from cages_ctrl import H
def f(nom,c):
    for M in c.models:
        if M.level>0 and nom[1]!='o':continue
        pm=c.palette_map(M);nb=lambda k:c.bone_name(min(pm(int(k)),len(c.bones)-1));R={}
        for g in M.geometries:
            if g.count<4 or g.joints() is None:continue
            b=W.lu(g);J=np.asarray(g.joints());w=g.weights()
            for i,m in enumerate(g.meshlets):
                s=np.asarray(m.vertices);x=np.unique(b[s])
                k='mixte' if len(x)>1 else 'seul';mot=m.bone_word;ok=mot in(None,0xffff) or (len(x)==1 and mot in(int(x[0]),pm(int(x[0]))))
                y=(k,'mot vide' if mot in(None,0xffff) else 'mot juste' if ok else 'MOT FAUX');R.setdefault(y,[]).append((f'{M.index}.{g.index}',i,mot,[nb(z) for z in x][:5]))
        for y,l in sorted(R.items()):print(nom,'modele',M.index,'niv',M.level,*y,len(l),[z for z in l if y[1]=='MOT FAUX' or (y[0]=='mixte' and any('bonnet' in n for n in z[3]))][:6])
for v in sys.argv[1:]:
    for q in('hi','mid'):f((v,q),V.load(f'final/{v}/{q}'))
    if v=='bmw':f((v,'o'),V.load(glob.glob(f'../../donor/*/raw_hash_{H[v]}')[0]))
