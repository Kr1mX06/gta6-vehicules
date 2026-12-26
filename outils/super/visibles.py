"""visibles.py [prefixe] : pieces de l'archive hyper finie encore dessinees au niveau 0 (nom reel lu dans le fragment)."""
import sys,glob,os,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
S={x[5:21] for x in os.listdir('game/custom/super/emerus/from/vehicles_cars_c06c9f37.rpf')};from collections import Counter
k=Counter();ko=[]
for f in sorted(glob.glob('game/custom/super/tmp_pieces/**/*.virtual',recursive=True)):
    x=os.path.basename(f)[5:21]
    try:d=V.load(os.path.dirname(f));n=d.drawable_name
    except Exception as e:ko.append((x,str(e)[:60]));continue
    A=[(g.count,g.positions()) for M in d.models if not M.level for g in M.geometries if g.count>3];A=[(c,p) for c,p in A if np.ptp(p,axis=0).max()>.02]
    k[(n.split('_')[0],'visible' if A else 'vide')]+=1
    if A and (len(sys.argv)<2 or n.startswith(sys.argv[1]) or x in S):print(x,n,'dans from' if x in S else 'PAS dans from',len(d.bones),[b.name for b in d.bones][:3],sum(c for c,_ in A),np.min([p.min(0) for _,p in A],0).round(2).tolist(),np.max([p.max(0) for _,p in A],0).round(2).tolist())
print(k);print('illisibles',len(ko),ko[:12])
