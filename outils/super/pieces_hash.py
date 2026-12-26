import sys,struct,glob,os,json,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
c=V.load('game/custom/super/emerus/fen/hi');H={b.name:b.hash for b in c.bones};B={b.index:b.name for b in c.bones}
K={n:struct.pack('<I',h) for n,h in H.items() if 'fan' in n};print({k:v.hex() for k,v in K.items()})
S={x[5:21] for x in os.listdir('game/custom/super/emerus/from/vehicles_cars_c06c9f37.rpf')}
G=game='game/donor/vehicles_cars_c06c9f37/export_brut'
for R,nom in((G,'origine'),('game/custom/super/tmp_pieces','fini')):
    n=0
    for f in sorted(glob.glob(R+'/**/*.virtual',recursive=True)):
        n+=1;b=open(f,'rb').read();k=[x for x,h in K.items() if h in b]
        if k:print(nom,os.path.basename(f)[:28],len(b),k,'vide par nous' if os.path.basename(f)[5:21] in S else 'PAS touche')
    print(nom,n)
# pieces emerus : etat fini, os et boite
ko=0
for f in sorted(glob.glob('game/custom/super/tmp_pieces/**/*.virtual',recursive=True)):
    x=os.path.basename(f)[5:21]
    if x not in S or x in('7164f988d9c2a34d','26b23cb7757c2446'):continue
    try:c=V.load(os.path.dirname(f))
    except Exception as e:ko+=1;continue
    L=[]
    for M in c.models:
        for g in M.geometries:
            if g.count<4:continue
            P=g.positions();e=np.ptp(P,axis=0)
            if e.max()>.02:J=g.joints();L.append((M.level,M.index,g.index,g.count,P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),None if J is None else sorted({c.bone_name(int(i)) for i in J[:,0]})[:3],[c.bone_name(m.bone_word) for m in g.meshlets if m.bone_word not in(None,65535)][:2]))
    if L:print(x,'PAS VIDE',len(c.bones),'os',L[:3])
print('illisibles',ko)
