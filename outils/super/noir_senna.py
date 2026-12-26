"""noir_senna.py [ecrit] : noir (matiere 23) Lamborghini lu a un point clair de la texture (pare-chocs argente en jeu 25/12) -> point de la Senna, vu noir en jeu. A refaire apres assemblage super."""
import sys,json,os,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';F=S+'tempesta/out/vehicles_cars_super.rpf';W=sys.argv[1:]==['ecrit'];D=np.memmap(F,np.uint8,'r+' if W else 'r');st={r['hash'][2:].lower():r['start'] for r in json.load(open(S+'tempesta/liste.json',encoding='utf8'))}
OLD={24:'07030317',25:'7f80813f',28:'3d122a11',29:'2e01c01d',30:'0d00ed1f',31:'0900f51f'};NEW={24:'0000ff17',25:'9980803f',28:'2de6010f',29:'031b6b1d',30:'00000020',31:'1b00ee1f'}
h=lambda s:np.frombuffer(bytes.fromhex(s),np.uint8)
for q,x in(('hi','cc782a6096986729'),('mid','8a9521423a19b516')):
    d=V.load(S+'vitello/fen/'+q);lv,lp=len(d.v),len(d.p);at=st[x]+16;t=S+'tmp_noir';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes());c=V.load(t)
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            if g.count<4 or not all(k in g.channels and g.channels[k].size==4 for k in OLD):continue
            e24=np.asarray(g.elements(24));print(q,f'{M.index}.{g.index}','deja' if (e24==h(NEW[24])).all(1).any() else '',end=' ')
            s=(e24==h(OLD[24])).all(1)&(np.asarray(g.elements(28))==h(OLD[28])).all(1)
            print('sommets noirs',int(s.sum()),'/',g.count,{k:int((np.asarray(g.elements(k))[s]!=h(OLD[k])).any(1).sum()) for k in OLD} if s.any() else '')
            if not s.any():continue
            b=c.p.find(g.data);assert b>=0 and c.p.find(g.data,b+1)<0 and len(g.data)>256
            for k,w in NEW.items():
                C=g.channels[k];y=D[at+lv+b+C.offset:at+lv+b+C.offset+4*g.count].reshape(-1,4);assert (np.asarray(y)==np.asarray(g.elements(k))).all()
                if W:y[s]=h(w)
    shutil.rmtree(t)
if W:D.flush();print('ECRIT')
