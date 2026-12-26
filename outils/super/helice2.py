"""helice2.py [ecrit] : Senna, archive hyper finie. 1) os engine_fan_* renommes partout (hash et tag, 10 bits bas gardes = meme case de table) dans emerus_hi, emerus_mid, emerus : jeu les fait plus tourner. 2) pieces tuning emerus : niveau 1 (vu de loin) ecrase en 1 point. A refaire apres chaque assemblage hyper."""
import sys,os,json,re,struct,glob,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';W=sys.argv[1:]==['ecrit'];D=np.memmap(S+'zorrusso/out/vehicles_cars_c06c9f37.rpf',np.uint8,'r+' if W else 'r')
st={r['hash'][2:].lower():r['start'] for r in json.load(open(S+'zorrusso/liste.json',encoding='utf8'))};O=R+'game/donor/vehicles_cars_c06c9f37/export_brut/vehicles_cars_c06c9f37.rpf/'
def lit(x,d):
    c=V.load(O+d);at=st[x]+16;lv,lp=len(c.v),len(c.p);t=S+'tmp_h2';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    for e,o,l in(('virtual',at,lv),('physical',at+lv,lp)):open(f'{t}/x.{e}','wb').write(D[o:o+l].tobytes())
    return V.load(t),at,lv
XH,XT=0x5A5A0000,0x8000
for x,d in(('7164f988d9c2a34d','hash_7164f988d9c2a34d.fragment'),('26b23cb7757c2446','hash_26b23cb7757c2446.fragment'),('9132b1fa6b156c7c','emerus')):
    c,at,lv=lit(x,d);v=c.v;sk=V.ptr(v,c.drawable+0x18);ba=V.ptr(v,sk+0x28);inv=V.ptr(v,sk+0x38);ta=V.ptr(v,sk+0x20);cap=struct.unpack_from('<H',v,sk+0x18)[0];assert cap==1024
    F=[b for b in c.bones if b.name.startswith('engine_fan')];assert len(F)==4
    H={b.hash for b in c.bones};G={b.tag for b in c.bones}
    if F[0].hash==0xd073c262^XH:print(d,'deja fait');continue
    assert F[0].hash==0xd073c262
    tab=np.frombuffer(v[ta:ta+cap*8],'<u4').reshape(-1,2)
    for i,(k,n) in enumerate(tab):   # preuve du format : chaque entree a sa case ou juste apres
        if k!=0xffffffff:assert n<300 and k in(c.bones[n].hash,c.bones[n].tag) and (i-(int(k)&1023))%1024<40,(i,hex(k),n)
    for b in F:
        nh,nt=b.hash^XH,b.tag^XT;assert nh not in H and nt not in G and nh not in G
        e=[]
        for m in re.finditer(re.escape(struct.pack('<I',b.hash)),v):
            o=m.start();assert o==ba+0x50*b.index+0x1c or o==inv+64*b.index+0x3c or inv<=o<inv+64*300 or ta<=o<ta+cap*8 or struct.unpack_from('<I',v,o+8)[0]==b.index,hex(o);e.append((o,struct.pack('<I',nh)))
        e.append((ba+0x50*b.index+0x4a,struct.pack('<H',nt)))
        o=[ta+8*i for i,(k,n) in enumerate(tab) if k==b.tag and n==b.index];assert len(o)==1;e.append((o[0],struct.pack('<I',nt)))
        print(d[:22],b.name,'ecritures',[hex(o) for o,_ in e])
        if W:
            for o,y in e:D[at+o:at+o+len(y)]=np.frombuffer(y,np.uint8)
n=0
for f in sorted(os.listdir(S+'emerus/from/vehicles_cars_c06c9f37.rpf')):
    x=f[5:21]
    if x in('7164f988d9c2a34d','26b23cb7757c2446'):continue
    c,at,lv=lit(x,f)
    for M in c.models:
        if not M.level:continue
        for g in M.geometries:
            if g.count<4 or np.ptp(g.positions(),axis=0).max()<1e-3:continue
            C=g.channels[0];o=at+lv+g.data_at+C.offset;y=D[o:o+C.size*g.count].reshape(-1,C.size)
            assert np.asarray(y).tobytes()==np.array(g.elements(0)).tobytes();n+=1
            if W:y[:]=np.asarray(y[0]).copy()
print('geometries tuning ecrasees',n)
if W:D.flush()
shutil.rmtree(S+'tmp_h2',ignore_errors=True)
