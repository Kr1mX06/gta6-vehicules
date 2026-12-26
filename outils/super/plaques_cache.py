"""plaques_cache.py <super|hyper|sport> : os plate_r (plaque posee par le jeu) recule 6 cm derriere notre plaque ; en place, archive finie, hi + mid."""
import sys,os,shutil,subprocess,json;sys.argv=[sys.argv[0],sys.argv[1]]
R='C:/ps5-autoloader/krims-menu/vimod/';S=R+'game/custom/super/';s=open(S+'usure_ecu.py',encoding='utf8').read();ns={};exec(s[:s.index("n=sys.argv[1]")],ns);H,A=ns['H'],ns['A'];V=ns['V'];n=sys.argv[1]
P=dict(vitello='0,-2.18,0.02',furia='0,-2.02,0.186',thrax='0,-2.11,0.315',zorrusso='0,-1.99,-0.115',italirsx='0,-2.12,0.025')
st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
for v,p in P.items():
    a,*h=H[v]
    if a!=n:continue
    for q,x in zip(('hi','mid'),h):
        c=V.Car(S+f'{v}/fen/{q}');t=S+'tmp_plaque_'+n;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
        with open(A[n],'rb') as f:
            f.seek(st[x]+16)
            for e,l in(('virtual',len(c.v)),('physical',len(c.p))):open(f'{t}/x.{e}','wb').write(f.read(l))
        r=subprocess.run([sys.executable,R+'tools/import/move_hinges.py',A[n],str(st[x]),t,'plate_r='+p],capture_output=True,text=True);print(v,q,r.returncode,(r.stdout.strip().split('\n')[-1] if not r.returncode else r.stderr[-400:]));assert not r.returncode
        shutil.rmtree(t)
