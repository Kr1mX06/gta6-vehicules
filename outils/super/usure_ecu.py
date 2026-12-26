"""usure_ecu.py <super|hyper|sport> [ecrit] : point d'usure des ecussons (id 120, canaux 29/30/31) = celui de la Divo, vu propre en jeu, au lieu d'un point tombe sur une salissure."""
import sys,json,shutil,os,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
A=dict([(EU:=(lambda v,e:(v,e['ARC'],e['FRAG'],e['MID']))(__import__('os').environ.get('EU','rs6'),dict(l.split('=',1) for l in open(S+__import__('os').environ.get('EU','rs6')+'/env').read().split('\n') if '=' in l)))][:0],super=S+'tempesta/out/vehicles_cars_super.rpf',hyper=S+'zorrusso/out/vehicles_cars_c06c9f37.rpf',sport=R+'game/custom/i8v13/out/vehicles_cars_sport.rpf',europe=S+EU[0]+'/out/'+EU[1]+'.rpf')
H=dict(vitello=('super','cc782a6096986729','8a9521423a19b516'),tempesta=('super','0814dd16a74f787f','a0469e0509a41059'),furia=('super','eb5015bffbc30a47','b6cd93c60c0047b6'),emerus=('hyper','7164f988d9c2a34d','26b23cb7757c2446'),thrax=('hyper','db9f66b029a10184','d57d3daa22ca804b'),zorrusso=('hyper','028aedf71471c6fd','a55d73b74a79f41c'),italirsx=('sport','58ab37f8234ffabd','6acd047416ddfab2'),bmw=('sport','62367f8c81abab61','8301db4a578f18c5'),porsche=('sport','92058099bf07c8f0','cef88580b8f15c31'),**{EU[0]:('europe',EU[2],EU[3])})
B={29:(207,6,54,18),30:(235,254,121,20),31:(6,25,253,23)}
n=sys.argv[1];F=A[n];W=sys.argv[2:]==['ecrit'];D=np.memmap(F,np.uint8,'r+' if W else 'r')
starts={r['hash'][2:].lower():r['start'] for r in json.load(open(sys.argv[3] if len(sys.argv)>3 else {'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
for v,(a,*h) in H.items():
    if a!=n:continue
    for q,x in zip(('hi','mid'),h):
        d=(S+f'{v}/fen/{q}') if v not in('bmw','porsche') else I8+x
        c0=V.Car(d);lv,lp=len(c0.v),len(c0.p);at=starts[x]+16;t=S+'tmp_usure_'+n;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
        for e,o,l in(('virtual',at,lv),('physical',at+lv,lp)):open(f'{t}/x.{e}','wb').write(D[o:o+l].tobytes())
        c=V.Car(t);k=m=0
        for M in c.models:
            for g in M.geometries:
                if 24 not in g.channels:continue
                s=np.array(g.elements(24)).reshape(g.count,-1)[:,3]==120
                if not s.any() or not all(z in g.channels for z in B):continue
                if len(np.unique(np.array(g.elements(30)).reshape(-1,4)[s],axis=0))>1:continue  # pas fige : pieces du jeu, intactes
                b=c.p.find(g.data);assert b>=0 and c.p.find(g.data,b+1)<0 and len(g.data)>256
                for z,w in B.items():
                    C=g.channels[z];assert C.size==4;y=D[at+lv+b+C.offset:at+lv+b+C.offset+4*g.count].reshape(-1,4)
                    assert (np.asarray(y)==np.array(g.elements(z)).reshape(-1,4)).all();m+=int((np.asarray(y)[s]!=w).any(1).sum())
                    if W:y[s]=w
                k+=int(s.sum());print(f'  {v} {q} M{M.index} niveau {M.level} emplacement {g.index} : {int(s.sum())} sommets id 120, valeurs', len(np.unique(np.array(g.elements(30)).reshape(-1,4)[s],axis=0)))
        print(v,q,'sommets',k,'octets differents',m,'ECRIT' if W else 'lecture')
if W:D.flush()
shutil.rmtree(S+'tmp_usure_'+n,ignore_errors=True)
