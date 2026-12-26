"""donneur.py <archive .rpf du dossier donor> <hash hi> <hash mid> : exporte brut au besoin, puis os utiles, essieux, boite, emplacements"""
import sys,os;os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path[:0]=['tools/import','tools/research','game/custom/super'];import import_car as I,vehfmt as V,numpy as np,ouvre as O
a,*F=sys.argv[1:];D=I.ROOT/'game/donor'/a;A=D/(a+'.rpf')
for f,n in zip(F,('hi','mid')):
    d=D/f'raw_hash_{f}'
    if not any(d.rglob('*.virtual')):I.raw_export(A,'hash_'+f,d)
    c=V.load(str(next(d.rglob('*.virtual')).parent));B={b.name:b for b in c.bones};M=O.mats(c);print('==',n,f,'os',len(B))
    if n=='hi':print([x for x in B if any(k in x for k in('door','bonnet','boot','hatch','hub','seat','steer','plate','mirror','window','glass','light'))]);[print(' ',k,M[B[k].index][:3,3].round(3)) for k in B if any(k.startswith(w) for w in('wheel_','hub_','door_','bonnet','boot','steer','seat_','plate_'))]
    P=np.concatenate([g.positions() for m in c.models if not m.level for g in m.geometries if g.count>3]);print('boite',P.min(0).round(2),P.max(0).round(2));print(' | '.join(f'{m.index}.{g.index} {g.shader_hash>>16:x} v{g.count} t{len(g.triangles)}' for m in c.models if not m.level for g in m.geometries))
