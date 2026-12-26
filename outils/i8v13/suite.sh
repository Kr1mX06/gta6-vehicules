# suite.sh : Porsche (plaques seuil) puis BMW (eDrive, bandeaux) puis greffe avec SF90
set -e;cd /c/ps5-autoloader/krims-menu/vimod;date +%H:%M;bash game/custom/porsche/outils/tout.sh||{ echo ECHEC PORSCHE;tail -n 6 game/custom/porsche/assemble.log;tail -n 6 game/custom/porsche/fin.log;exit 1;}
D=game/donor/vehicles_cars_sport;python - <<'P'
import json,subprocess,sys
W='game/custom/porsche/';st={r['hash'][2:].upper():r['start'] for r in json.load(open(W+'liste.json'))}
for n,h in(('hi','92058099bf07c8f0'),('mid','cef88580b8f15c31')):subprocess.run([sys.executable,'game/custom/super/matiere_ecu.py',W+'out/fini/vehicles_cars_sport.rpf',hex(st[h.upper()]),W+'fen/'+n,'1.3','C5F5A03A7E02C750'],check=True)
P
date +%H:%M;bash game/custom/i8v11/outils/tout.sh||{ echo ECHEC BMW;tail -n 6 game/custom/i8v11/transplant.log;tail -n 6 game/custom/i8v11/suite.log;tail -n 6 game/custom/i8v11/fin.log;exit 1;}
python game/custom/i8v13/greffe.py;grep -h "past 31" game/custom/porsche/fin.log game/custom/i8v11/fin.log;date +%H:%M
