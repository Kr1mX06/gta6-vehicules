"""relit.py : re-exporte jantes depuis archive finie, compare a imp/, dessine de face -> relu.png"""
import subprocess,glob,sys,numpy as np;sys.path[:0]=['tools','game/custom/jantes'];from gta6hash import hash64;from lis import *;from separe import dessin,S;from PIL import Image,ImageDraw
A='game/custom/jantes/out3/vehicles_wheels.rpf';V=[('porsche','highend_040'),('bmw','uni_10_sports_005'),('sf90','highend_012'),('huracan','highend_023'),('senna','highend_021'),('pagani','uni_10_sports_010'),('aventador','uni_10_sports_008'),('f8','uni_10_sports_014'),('divo','uni_10_sports_019')]
o=Image.new('L',(S*9,(S+14)*3));dr=ImageDraw.Draw(o)
for i,(v,r) in enumerate(V):
    for k,niv in enumerate(('_hi','_mid','')):
        h=f'{hash64("rim_"+r+niv):016x}';d='game/custom/jantes/relu/'+h
        subprocess.run(['cmd','/c',r'bin\openrage-wsl.cmd','rpf9','export',A,'--out',d,'--kind','drawable','--under',f'vehicles_wheels.rpf/hash_{h}.drawable','--overwrite','--exe','game/eboot.self.bin'],capture_output=True)
        def geo(x):f,g,b=charge(x);p=g['meshes'][0]['primitives'][0];return {q:acc(g,b,j)[0].astype(float) for q,j in p['attributes'].items()},acc(g,b,p['indices'])[0].reshape(-1,3).astype(int)
        a,I=geo(d);b,K=geo(f'game/custom/jantes/imp/vehicles_wheels.rpf/hash_{h}.drawable');E={q:float(abs(a[q]-b[q]).max()) for q in a} if len(a['POSITION'])==len(b['POSITION']) else 'TAILLE'
        print(v,r+niv,len(I),'tri memes indices' if len(I)==len(K) and (I==K).all() else 'INDICES DIFFERENTS',{q:round(x,4) for q,x in E.items()} if isinstance(E,dict) else E,flush=True)
        P=a['POSITION']*[-1,1,1];o.paste(Image.fromarray(dessin(P[I][:,::-1])),(i*S,k*(S+14)+14));dr.text((i*S+3,k*(S+14)+2),v+niv,fill=255)
o.save('game/custom/jantes/relu.png')
