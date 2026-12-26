"""sort.py : ressort les 18 modeles des archives finales vers final/<voiture>/<hi|mid> (controle du vrai contenu pose)."""
import sys,json,os,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
for l in open(S+'usure_ecu.py',encoding='utf8').read().split('\n'):
    if l.startswith(('A=dict','H=dict')):exec(l)
for v,(a,*h) in H.items():
    if sys.argv[1:] and v not in sys.argv[1:]:continue
    st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[a],encoding='utf8'))};D=np.memmap(A[a],np.uint8,'r')
    for q,x in zip(('hi','mid'),h):
        c=V.load(S+f'{v}/fen/{q}' if v not in('bmw','porsche') else I8+x);lv,lp=len(c.v),len(c.p);at=st[x]+16;t=S+f'final/{v}/{q}';os.makedirs(t,exist_ok=True)
        open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes())
