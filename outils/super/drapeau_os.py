"""drapeau_os.py <super|hyper|sport> [ecrit] : drapeau 0x20000 en tete des paquets quand os par sommet = 2 octets sans poids (canal 20 code 0x39).
Origine : 203/203 l'ont, os 1 octet 0/356. Sans lui le jeu lit mauvais os : pieces ouvrantes figees ou en plaques (preuve_drapeau.py). A refaire apres chaque assemblage."""
import sys,json,os,shutil,struct,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
src=open(R+'game/custom/super/usure_ecu.py',encoding='utf8').read().split('\n');S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
for l in src:
    if l.startswith(('A=dict','H=dict')):exec(l)
n=sys.argv[1];W=sys.argv[2:]==['ecrit'];D=np.memmap(A[n],np.uint8,'r+' if W else 'r')
st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
t=S+'tmp_drapeau_'+n;tot=0
for v,(a,*h) in H.items():
    if a!=n:continue
    for q,x in zip(('hi','mid'),h):
        d=S+f'{v}/fen/{q}' if v not in('bmw','porsche') else I8+x
        c0=V.load(d);lv,lp=len(c0.v),len(c0.p);at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
        open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes());c=V.load(t);L=[];ok=0
        for M in c.models:
            for g in M.geometries:
                j=g.channels.get(20);w=struct.unpack('<I',g.index_data[:4])[0]
                if not j or 16 in g.channels:continue
                if j.code!=0x39:assert not w>>17&1;continue
                if w>>17&1:ok+=1;continue
                assert w>>16==0xc000 and w&0xffff==len(g.meshlets),hex(w)
                b=g.index_at if c.p[g.index_at:g.index_at+len(g.index_data)]==g.index_data else c.p.find(g.index_data);assert b>=0 and c.p[b:b+len(g.index_data)]==g.index_data
                o=at+lv+b;assert D[o:o+4].tobytes()==g.index_data[:4]
                if W:D[o:o+4]=np.frombuffer(struct.pack('<I',w|0x20000),np.uint8)
                L.append(f'{M.index}.{g.index}');tot+=1
        print(v,q,'corriges' if W else 'a corriger',len(L),'deja bons',ok,' '.join(L))
shutil.rmtree(t,ignore_errors=True)
if W:D.flush()
print('TOTAL',tot,'ECRIT' if W else 'lecture')
