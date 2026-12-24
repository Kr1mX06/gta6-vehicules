import sys,os,json,shutil
from pathlib import Path
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/import')
import import_car as I
I.PROFILE_NAME='coquette'
prof=I.load_profile('coquette'); work=I.ROOT/'game/custom/i8v11'; frm=work/'from'; groups=work/'groups'
arc_name,frag=prof['archive']['name'],prof['fragment']; out=work/'out/coquette'; shutil.rmtree(out,ignore_errors=True)
arc,_=I.donor_paths(prof)
I.openrage('rpf9','import',I.rel(arc),'--from',I.rel(frm),'--out',I.rel(out),'--exe',I.rel(I.EXE)); result=out/arc_name
assert result.stat().st_size==prof['archive']['size'],'taille'
I.finish(prof,work,result,arc)
h=json.loads((groups/'hinges.json').read_text())['hinges']; mv=[b+'='+','.join('-' if x is None else f'{x:.4f}' for x in h[p]) for p,b in prof.get('hinge_bones',{}).items() if p in h]
if mv:
    I.raw_export(result,frag,work/'raw'); I.run([sys.executable,I.TOOLS/'import/move_hinges.py',result,I.row_start(result,frag),work/'raw',*mv]); I.raw_export(result,frag,work/'raw')
    mid=prof['mid']['fragment'];I.raw_export(result,mid,work/'raw_mid'); I.run([sys.executable,I.TOOLS/'import/move_hinges.py',result,I.row_start(result,mid),work/'raw_mid',*[m for m in mv if m.startswith('plate_')]]); I.raw_export(result,mid,work/'raw_mid')
print('SUITE OK',result)
