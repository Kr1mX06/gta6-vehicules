# BMW v11 + fragments Comet finis (memes emplacements, meme taille) -> porsche/out/pose/vehicles_cars_sport.rpf ; controle octet par octet
import json,os,hashlib
W='game/custom/porsche/';N='vehicles_cars_sport.rpf'
A,P,B=(open(x,'rb').read() for x in('game/custom/i8v8/out/fini/'+N,W+'out/fini/'+N,'game/custom/i8v11/out/fini/'+N))
assert len(A)==len(P)==len(B)==370294544
lire=lambda f:{r['hash'].upper():r for r in json.load(open(f))}
L,M=lire(W+'liste.json'),lire('game/custom/i8v11/liste.json');assert {h:r['start'] for h,r in L.items()}=={h:r['start'] for h,r in M.items()},'emplacements differents'
R=sorted(L.values(),key=lambda r:r['start']);fin=[r['start'] for r in R[1:]]+[len(A)]
comet={x.split('.')[0].replace('hash_','').upper() for x in os.listdir(W+'from/'+N)};bmw={'62367F8C81ABAB61','8301DB4A578F18C5'}
o=bytearray(B);cp=cb=0;hors=[]
print('entete : Porsche change',A[:R[0]['start']]!=P[:R[0]['start']],'BMW v11 change',A[:R[0]['start']]!=B[:R[0]['start']]);assert A[:R[0]['start']]==P[:R[0]['start']]
for r,z in zip(R,fin):
    s=r['start'];h=r['hash'][2:].upper();dp,db=A[s:z]!=P[s:z],A[s:z]!=B[s:z];cp+=dp;cb+=db
    if dp and h not in comet:hors.append(('P',h))
    if db and h not in bmw:hors.append(('B',h))
    assert not(dp and db),h
    if dp:o[s:z]=P[s:z]
print('entrees',len(R),'Comet changees',cp,'sur',len(comet),'BMW changees',cb,'hors liste',hors)
if not hors:
    os.makedirs(W+'out/pose',exist_ok=True);open(W+'out/pose/'+N,'wb').write(o);print('sha',hashlib.sha256(o).hexdigest(),len(o))
