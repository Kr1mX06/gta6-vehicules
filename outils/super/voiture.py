"""voiture.py <nom> <etape...|tout|etat> : modele 3D (.glb) -> vraie voiture du jeu, une seule commande.
Etapes : analyse (releves du modele et du donneur), decoupe, groupes, logos, limites, assemble, controle, rendu, pose (ecrit et lance le script de pose, GTA ferme).
tout = reprend apres la derniere etape reussie, jusqu'a rendu ; la pose se demande toujours a part.
Dossier <nom>/ : env (GLB, FRAG, ARC, ESSIEUX, ALIAS), reglages.json (places, volant, sieges, relief), outil.json (carte, coupes, cap, fusion, logos)."""
import sys,os,re,json,time,shutil,hashlib,subprocess
from pathlib import Path
R=Path('C:/ps5-autoloader/krims-menu/vimod');os.chdir(R);S=R/'game/custom/super';BL=__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe');PY=sys.executable
os.environ.update(PYTHONUTF8='1',OPENRAGE='C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd');os.environ.pop('VIMOD_RAW',None)
nom=sys.argv[1];W=S/nom;ENV=dict(l.split('=',1) for l in (W/'env').read_text().split('\n') if '=' in l);O=json.loads((W/'outil.json').read_text());J=json.loads((W/'reglages.json').read_text()) if (W/'reglages.json').exists() else {}
prof=lambda:json.loads((R/f"tools/import/profiles/{J['profil']}.json").read_text(encoding='utf8'));G=('groups','groups_mid');BRUT={'groups':'g_hi','groups_mid':'g_mid'}
def bl(script,*a):return [BL,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P',script,'--',*map(str,a)]
def ensemble(taches,n=2):
    """lance n commandes a la fois ; chacune = (nom, commande, environnement en plus) ; journal dans <nom>/journal/"""
    (W/'journal').mkdir(exist_ok=True);att=list(taches);cours=[]
    while att or cours:
        while att and len(cours)<n:
            k,c,e=att.pop(0);f=open(W/'journal'/(k+'.txt'),'w',encoding='utf8');cours.append((k,subprocess.Popen(list(map(str,c)),stdout=f,stderr=subprocess.STDOUT,env={**os.environ,**e}),time.time()))
        for x in cours[:]:
            if x[1].poll() is not None:
                cours.remove(x);print(f'  {x[0]} code {x[1].returncode} {time.time()-x[2]:.0f}s',flush=True)
                if x[1].returncode:
                    [y[1].wait() for y in cours];print((W/'journal'/(x[0]+'.txt')).read_text(encoding='utf8',errors='replace')[-900:]);sys.exit('ECHEC '+x[0])
        time.sleep(.3)
def emplacements():
    """limites du donneur : {'hi':{'1.0':(sommets,triangles)},'mid':...}"""
    o=[{},{}];k=-1
    for l in (W/'slots.txt').read_text().split('\n'):
        m=re.match(r'(\d+\.\d+) L0 sh \w+ v(\d+) t(\d+)',l)
        if m:
            if m[1]=='0.0':k+=1
            o[k][m[1]]=(int(m[2]),int(m[3]))
    return dict(zip(G,o))
def analyse():
    D=R/'game/donor'/ENV['ARC'];gl=W/'src'/ENV['GLB'];p=prof() if J else {};fr=[ENV['FRAG'],ENV['MID']]
    ensemble([('slots',[PY,S/'slots.py',ENV['ARC'],*fr],{}),('pieces',bl(S/'pieces.py',gl),{}),('panneaux',bl(S/'panneaux.py',gl,W/'panneaux.txt'),{})])
    ensemble([('visible',['C:/Program Files/Git/bin/bash.exe',S/'visible.sh',nom,gl],{'VIMOD_CARTE':str(R/f"tools/import/models/{O['carte']}.json")})])
    for a in('slots','pieces'):shutil.copy(W/'journal'/(a+'.txt'),W/(a+'.txt'))
    ensemble([(f'mat_{n}',[PY,S/'mat.py',D/f'raw_hash_{f}'],{}) for n,f in zip(('hi','mid'),fr)]);[shutil.copy(W/'journal'/f'mat_{n}.txt',W/f'mat_{n}.txt') for n in('hi','mid')]
def decoupe():
    f=ENV['FRAG'];e=dict(VIMOD_TULIP_GLTF=str(R/f"game/donor/{ENV['ARC']}/export/{ENV['ARC']}.rpf/hash_{f}.fragment/hash_{f}.gltf"),VIMOD_DONOR_AXLES=ENV['ESSIEUX'],VIMOD_BONE_ALIAS=ENV.get('ALIAS',''))
    ensemble([(BRUT[g],bl(R/'tools/import/model_car_groups.py',W/'src'/ENV['GLB'],R/f"tools/import/models/{O['carte']}.json",W/BRUT[g],*[f'{k}={v}' for k,v in O['coupes'][g].items()]),e) for g in G if os.environ.get('SEUL',g)==g])   # SEUL=groups_mid : 1 seul modele
def groupes():
    for g in G:shutil.rmtree(W/g,ignore_errors=True)
    ensemble([('matiere_'+g,[PY,S/'matiere.py',W/'reglages.json',W/BRUT[g],W/g,O['cap'][g]],{}) for g in G])
    if J.get('repartition'):ensemble([('repartit_'+g,[PY,S/'repartit.py',nom,g],{}) for g in G])
    for g in G:
        for a,b in O.get('fusion',[]):ensemble([(f'fusion_{g}',[PY,S/'fusionne.py',W/g/(a+'.npz'),W/g/(b+'.npz')],{})])
        v='g_verre' if g=='groups' else 'g_verre_mid'
        if not (W/v/'glass.npz').exists():(W/v).mkdir(exist_ok=True);shutil.copy(W/BRUT[g]/'glass.npz',W/v/'glass.npz')
def os_donneur():
    """os 'interior' ecrit autrement chez le donneur (reglages "os_interieur") : dernier geste, apres logos"""
    import numpy as np
    n=J.get('os_interieur')
    for p in ([p for g in G for p in (W/g).glob('*.npz')] if J.get('os_noms') else []):   # "os_noms" {ancien:nouveau} : emplacement a indice d'os sur 1 octet (os_limite.py)
        with np.load(p) as z:d=dict(z)
        if 'tags' in d:d['tags']=np.array([(lambda t:t[0]+'@b.'+J['os_noms'].get(t[1],t[1]) if len(t)>1 else t[0])(str(x).split('@b.')) for x in d['tags']]);np.savez(p,**d)
    for p in ([p for g in G for p in (W/g).glob('*.npz')] if n else []):
        with np.load(p) as z:d=dict(z)
        if 'tags' in d and any(str(t).endswith('@b.interior') for t in d['tags']):d['tags']=np.char.replace(d['tags'].astype(str),'@b.interior','@b.'+n);np.savez(p,**d)
def logos():
    if J.get('couleur'):ensemble([('logos',[PY,S/'logos_couleur.py',nom],{})]);print((W/'journal/logos.txt').read_text(encoding='utf8',errors='replace'));return os_donneur()
    if O.get('logos'):   # chaine propre a la voiture
        for g in G:ensemble([(f'logos_{g}',[PY,W/O['logos'][0],*[str(x).replace('{g}',g) for x in O['logos'][1:]]],{})])
    elif J.get('relief'):ensemble([('logos',[PY,S/'logos_relief.py',nom],{}),('vue_logos',[PY,S/'vue_relief.py',nom,W/'vue_logos.png'],{})],1)
    os_donneur()
def limites():
    import numpy as np
    E=emplacements();P=prof();ko=0
    for g,t in((G[0],P['model_transplant']),(G[1],P['mid']['model_transplant'])):
        for x in t:
            if not x.startswith('put='):continue
            s,n=x[4:].split(':');d=np.load(W/g/(n+'.npz'));v,i=len(d['pos']),len(d['idx']);V,I=E[g][s];mal=v>V or i>I;ko+=mal;print(f"  {g:10} {s:5} {n:9} {v:6}/{V:<6} {i:6}/{I:<6}{' TROP' if mal else ''}")
    for n,t in(('hi',P['model_transplant']),('mid',P['mid']['model_transplant'])):   # matieres citees par le profil : presentes dans le donneur ?
        ids={};h=''
        for l in (W/f'mat_{n}.txt').read_text(errors='replace').split('\n'):
            l=l.split()
            if l[:1]==['==']:h=l[1]
            elif l[:1]==['id']:ids.setdefault(h,set()).add(l[1])
        us={x[4:].split(':')[1] for x in t if x.startswith('put=')};tg=set().union(*({str(q).split('@')[0] for q in np.load(p)['tags']} for p in (W/('groups' if n=='hi' else 'groups_mid')).glob('*.npz') if 'tags' in np.load(p).files and p.stem in us))
        for x in t:
            m=re.match(r'(style=[\d.]+|tag=(\w+)):([\d.]+):id:(\d+)$',x)
            if m and (not m[2] or m[2] in tg) and m[4] not in ids.get(m[3],()):print('  matiere absente',n,x);ko+=1
    if ko:sys.exit(f'{ko} problemes (depassement : baisser "coupes" dans outil.json ; matiere : profil)')
def assemble():
    ensemble([('assemble',[PY,'-u',S/'assemble.py',nom]+(['--reprise'] if os.environ.get('REPRISE') else []),{})])
    t=(W/'journal/assemble.txt').read_text(encoding='utf8',errors='replace');print('  '+[l for l in t.split('\n') if l.startswith('taille')][-1]);r=[l for l in t.split('\n') if 'not taken' in l];print('\n'.join(r[:5]))
def controle():
    P=prof();a=W/'out'/P['archive']['name'];n=a.stat().st_size;assert n==P['archive']['size'],('taille',n)
    ensemble([(f'relu_{k}',[PY,'game/custom/porsche/outils/rendu_jeu.py',W/'fen'/k,W/'fen'/(k+'.npz')],{}) for k in('hi','mid')]);ensemble([('depuis_jeu',[PY,S/'depuis_jeu.py',W/'fen/hi',W/'jeu_hi'],{})]);print('  taille',n,'sha',hashlib.sha256(a.read_bytes()).hexdigest())
def rendu():
    e={k:str(R/v) for k,v in O.get('images',{}).items()};(W/'rendu').mkdir(exist_ok=True)
    c=J.get('volant_centre');z=min(0,c[2]-.38) if c else 0
    if z<-.1:e['YEUX']=f'{c[0]+.375},{c[1]-.6},{z}'   # voiture tres basse
    ensemble([('rendu_'+v.split(',')[0],bl(S/'rendu.py',W/'jeu_hi',W/'rendu/vue'),{**e,'VUES':v}) for v in('avant,arriere','dedans,volant','av_pres,ar_pres')]);ensemble([('planche',[PY,S/'planche6.py',W/'rendu/vue',W/'rendu/planche.png'],{})]);print('  ',W/'rendu/planche.png')
def pose():
    n={'vehicles_cars_super':'super','vehicles_cars_c06c9f37':'hyper','vehicles_cars_sport':'sport'}[ENV['ARC']];f=W/'out'/(ENV['ARC']+'.rpf')
    if 'controle' not in fait:sys.exit('controle pas fait')
    print('a lancer (attend GTA ferme) :\nbash tools/console/pose_voitures.sh pose 10',f'{n}={f.relative_to(R).as_posix()}')
ET=['analyse','decoupe','groupes','logos','limites','assemble','controle','rendu'];F=W/'fait.json';fait=json.loads(F.read_text()) if F.exists() else []
d=sys.argv[2:] or ['etat']
if d==['etat']:print(nom,'fait :',fait,'reste :',[x for x in ET if x not in fait]);sys.exit()
if d==['tout']:d=[x for x in ET if x not in fait]
for x in d:
    print('==',nom,x,flush=True);t0=time.time();globals()[x]();print(f'   OK {time.time()-t0:.0f}s',flush=True)
    if x in ET:fait=[y for y in ET if y in fait and ET.index(y)<ET.index(x)]+[x];F.write_text(json.dumps(fait))
