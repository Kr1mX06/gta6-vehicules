import sys,os,json,shutil
from pathlib import Path
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/import')
import import_car as I
I.PROFILE_NAME='coquette'
prof=I.load_profile('coquette'); work=I.ROOT/'game/custom/i8v11'; frm=work/'from'; groups=work/'groups'
arc_name,frag=prof['archive']['name'],prof['fragment']; out=work/'out/coquette'; 
result=out/arc_name
for f_,r_ in((frag,'raw'),(prof['mid']['fragment'],'raw_mid')):
    I.raw_export(result,f_,work/r_);I.run([sys.executable,I.TOOLS/'import/move_subtree.py',result,I.row_start(result,f_),work/r_,'steer_parent','steeringwheel=-0.3934,0.3593,0.5146']);I.raw_export(result,f_,work/r_)
print('SUITE OK',result)
