"""os_limite.py <voiture> : par emplacement, os poses (groupes) contre taille d'indice du donneur (1 octet = 255 maxi) ; a lancer avant assemble"""
import sys,os,glob,json,re,numpy as np;os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path[:0]=['tools/research'];import vehfmt as V
v=sys.argv[1];W=f'game/custom/super/{v}/';E=dict(l.split('=',1) for l in open(W+'env').read().split('\n') if '=' in l);P=json.load(open(f"tools/import/profiles/{json.load(open(W+'reglages.json'))['profil']}.json"));ko=0
for f,g,t in((E['FRAG'],'groups',P['model_transplant']),(E['MID'],'groups_mid',P['mid']['model_transplant'])):
    c=V.load(os.path.dirname(glob.glob(f"game/donor/{E['ARC']}/raw_hash_{f}/**/*.virtual",recursive=True)[0]));ix={b.name:i for i,b in enumerate(c.bones)};G={f'{m.index}.{q.index}':q for m in c.models if not m.level for q in m.geometries}
    for x in t:
        if not x.startswith('put='):continue
        s,n=x[4:].split(':');d=np.load(W+f'{g}/{n}.npz');q=G[s];ch=q.channels.get(20);C=None if ch is None else (hex(ch.code),ch.size);im={str(z).split('@b.')[-1]:ix.get(str(z).split('@b.')[-1]) for z in d['tags']};haut={k:i for k,i in im.items() if i is None or i>255};mx=int(np.asarray(q.joints()).max()) if q.joints() is not None else None
        print(g,s,n,'canal',C,'max origine',mx,'hauts',haut)
