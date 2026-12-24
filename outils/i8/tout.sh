set -e
cd /c/ps5-autoloader/krims-menu/vimod; export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd; unset VIMOD_RAW
W=game/custom/i8v11; F=$W/out/fini/vehicles_cars_sport.rpf; R=C:/ps5-autoloader/krims-menu/vimod
python - <<'P' > $W/transplant.log 2>&1
import sys;sys.path.insert(0,'tools/import')
import import_car as I
p=I.load_profile('coquette');n,f=p['archive']['name'],p['fragment'];w=I.ROOT/'game/custom/i8v11';_,e=I.donor_paths(p)
import shutil;shutil.rmtree(w/'from'/n/f'{f}.fragment',ignore_errors=True)
S=.9832;y=lambda v:v*S+.0067;z=lambda v:(v-.348)*S+.0521
T=[a.replace('2.9,2.10,2.11','2.10') if a.startswith('empty=') else a for a in p['model_transplant']];assert T!=p['model_transplant']
c=f'{-.395*S:.4f},{y(.6569)-.004:.4f},{z(.8246):.4f}:.63,.63,.63:-4,0';ec=f'{.0179*S:.4f},{y(.6539)-.004:.4f},{z(.8855):.4f}:1.05,1,.66:-4,-5.3'
T+=['move=2.11:-1,-.2:'+c,'move=2.9:-1,-.2:'+c,'move=2.9:-.2,1:'+ec]
I.run([sys.executable,I.TOOLS/'import/transplant_groups.py',e/n/f'{f}.fragment',f,w/'groups',w/'from'/n/f'{f}.fragment',p['bone'],*T])
g=p['mid']['fragment'];shutil.rmtree(w/'from'/n/f'{g}.fragment')
I.run([sys.executable,I.TOOLS/'import/transplant_groups.py',e/n/f'{g}.fragment',g,w/'groups_mid',w/'from'/n/f'{g}.fragment',p['bone'],*p['mid']['model_transplant']])
P
python -u $W/outils/suite.py > $W/suite.log 2>&1
python $W/outils/fin_v11.py > $W/fin.log 2>&1
cmd //c "bin\\openrage-wsl.cmd rpf9 list game/custom/i8v11/out/fini/vehicles_cars_sport.rpf --json --exe game/eboot.self.bin" 2>/dev/null > $W/liste.json
python tools/import/retouches_pieces.py $F $W/liste.json $W/from/vehicles_cars_sport.rpf game/donor/vehicles_cars_sport/export/vehicles_cars_sport.rpf
sha256sum < $F; stat -c %s $F; echo FINI
