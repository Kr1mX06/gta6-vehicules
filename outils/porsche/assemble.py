import sys,os,json,shutil,subprocess
from pathlib import Path
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/import')
import import_car as I
I.PROFILE_NAME='comet7'
prof=I.load_profile('comet7');work=I.ROOT/'game/custom/porsche';frm=work/'from';groups=work/'groups'
nom,frag,mid=prof['archive']['name'],prof['fragment'],prof['mid']['fragment'];base=I.ROOT/'game/custom/i8v8/out/fini'/nom
_,export=I.donor_paths(prof);T=I.TOOLS/'import'
import numpy as np
for g in(groups,work/'groups_mid'):   # verre feux 3 mm dehors, plaque dans logement noir
    j=json.loads((g/'hinges.json').read_text())
    if 'plate_r' not in j['hinges']:
        d=dict(np.load(g/'lens_r.npz'));k=[i for i,t in enumerate(d['tags']) if 'taillight' in str(t)];m=np.isin(d['tag'],k)
        d['pos']=d['pos'].copy();d['pos'][m]+=(.003*d['nrm'][m]/np.linalg.norm(d['nrm'][m],axis=1,keepdims=True)).astype(d['pos'].dtype);np.savez(g/'lens_r.npz',**d)
        j['hinges']['plate_r']=[0.0,-2.232,-0.04];(g/'hinges.json').write_text(json.dumps(j,indent=1));print('verre decale',int(m.sum()))
shutil.rmtree(frm,ignore_errors=True)
for f,g,r in((frag,groups,prof['model_transplant']),(mid,work/'groups_mid',prof['mid']['model_transplant'])):
    I.run([sys.executable,T/'transplant_groups.py',export/nom/f'{f}.fragment',f,g,frm/nom/f'{f}.fragment',prof['bone'],*r])
I.run([sys.executable,T/'blank_parts.py',export/nom,frm/nom,prof['blank_parts']['regex'],'--except',','.join(prof['blank_parts']['except'])])
print('TRANSPLANT OK',flush=True)
if '--sec' in sys.argv:sys.exit()
out=work/'out/comet7';shutil.rmtree(out,ignore_errors=True)
I.openrage('rpf9','import',I.rel(base),'--from',I.rel(frm),'--out',I.rel(out),'--exe',I.rel(I.EXE));res=out/nom
assert res.stat().st_size==prof['archive']['size'],'taille'
I.finish(prof,work,res,base)
h=json.loads((groups/'hinges.json').read_text())['hinges'];mv=[b+'='+','.join('-' if x is None else f'{x:.4f}' for x in h[p]) for p,b in prof['hinge_bones'].items() if p in h]
print('charnieres',mv)
I.raw_export(res,frag,work/'raw');I.run([sys.executable,T/'move_hinges.py',res,I.row_start(res,frag),work/'raw',*mv]);I.raw_export(res,frag,work/'raw')
pl=[m for m in mv if m.startswith('plate_')]
if pl:I.raw_export(res,mid,work/'raw_mid');I.run([sys.executable,T/'move_hinges.py',res,I.row_start(res,mid),work/'raw_mid',*pl]);I.raw_export(res,mid,work/'raw_mid')
print('ASSEMBLE OK',res)
