# greffe.py : SF90 finie + Porsche refaite + BMW refaite -> i8v13/out/vehicles_cars_sport.rpf ; controle entree par entree
import json,os,hashlib
N='vehicles_cars_sport.rpf';L={r['hash'][2:].upper():r['start'] for r in json.load(open('game/custom/i8v11/liste.json'))};G=open('game/custom/porsche/out/pose/'+N,'rb').read()
S,P,B=(open(x+N,'rb').read() for x in('game/custom/super/italirsx/out/','game/custom/porsche/out/fini/','game/custom/i8v11/out/fini/'));assert len(S)==len(P)==len(B)==len(G)==370294544
s=lambda d:{x.split('.')[0].replace('hash_','').upper() for x in os.listdir(d+'/from/'+N)};C=s('game/custom/porsche');I=s('game/custom/super/italirsx');M={'62367F8C81ABAB61','8301DB4A578F18C5'};assert not(C&I or C&M or I&M)
R=sorted(L.items(),key=lambda r:r[1]);fin=[a for _,a in R[1:]]+[len(S)];o=bytearray(S);n={}
assert S[:R[0][1]]==G[:R[0][1]]
for (h,a),z in zip(R,fin):
    if h in C or h in M:o[a:z]=(P if h in C else B)[a:z];k='porsche' if h in C else 'bmw'
    else:k='sf90' if h in I else 'autre'
    d=o[a:z]!=G[a:z];n[k]=n.get(k,0)+d;assert k!='autre' or not d,h
print('entrees changees par rapport a pose actuelle',n);os.makedirs('game/custom/i8v13/out',exist_ok=True);open('game/custom/i8v13/out/'+N,'wb').write(o);print('sha',hashlib.sha256(o).hexdigest())
