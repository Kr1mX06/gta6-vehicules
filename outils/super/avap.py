"""avap.py <sortie dossier> <voitures...> : meme vue, meme animation (portes puis capots ouverts), version posee 14:36 (avant1436/) en haut, version finale en bas."""
import sys,json,os;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O,ouvert9 as W;from PIL import Image,ImageDraw
R='C:/ps5-autoloader/krims-menu/vimod/';S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
for l in open('usure_ecu.py',encoding='utf8').read().split('\n'):
    if l.startswith('H=dict'):exec(l)
NOM=dict(vitello='Lamborghini Aventador',tempesta='Lamborghini Huracan',furia='Ferrari F8',emerus='McLaren Senna',thrax='Bugatti Divo',zorrusso='Pagani',italirsx='Ferrari SF90',bmw='BMW i8',porsche='Porsche 911')
def avant(v):
    a,x=H[v][:2];st={r['hash'][2:].lower():r['start'] for r in json.load(open(dict(super='tempesta',hyper='zorrusso',sport='italirsx')[a]+'/liste.json',encoding='utf8'))}
    c=V.load(S+f'{v}/fen/hi' if v not in('bmw','porsche') else I8+x);D=np.memmap(f'avant1436/{a}.rpf',np.uint8,'r');t=f'avant1436/{v}';os.makedirs(t,exist_ok=True);at=st[x]+16
    open(t+'/x.virtual','wb').write(D[at:at+len(c.v)].tobytes());open(t+'/x.physical','wb').write(D[at+len(c.v):at+len(c.v)+len(c.p)].tobytes());return V.load(t)
def rang(c,v):
    N={b.name for b in c.bones};P={};K={}
    for s,g in(('door_dside_f',1),('door_pside_f',-1)):
        if s in N:P[s]=(0,-55) if v=='vitello' else (0,-50) if v in('emerus','zorrusso') else (2,-55*g)
    T,b,_=O.tris(c,{})
    for n in('bonnet','boot'):
        if n in N:
            y=O.mats(c)[c.bone_by_name[n].index][1,3];p=T[np.isin(b,[i for i,q in enumerate(c.bones) if q.name in(n,n+'_mesh')])]
            if len(p):K[n]=(0,45 if p[:,:,1].mean()>y else -45)
    B=W.scene(c,P,v);G=W.scene(c,K,v);w,h=640,400
    return np.hstack([W.vue(*B,(-3.9,2.9,1.5),(-.2,.3,.4),42,w,h),W.vue(*G,(-2.6,-4.3,2.0),(0,-1.1,.55),36,w,h),W.vue(*G,(2.4,4.3,1.8),(0,1.2,.5),36,w,h)])
for v in sys.argv[2:]:
    im=Image.fromarray(np.vstack([rang(avant(v),v),rang(V.load(f'final/{v}/hi'),v)]));d=ImageDraw.Draw(im);d.text((8,6),NOM[v]+'  AVANT (lot 14 h 36)',fill=(255,255,255),font_size=22);d.text((8,406),NOM[v]+'  APRES (lot final)',fill=(255,255,255),font_size=22);im.save(f'{sys.argv[1]}/avap_{v}.png');print(v,im.size,flush=True)
