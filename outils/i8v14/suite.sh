cd /c/ps5-autoloader/krims-menu/vimod;export PYTHONUTF8=1;date +%H:%M
bash game/custom/i8v11/outils/tout.sh||{ echo ECHEC BMW;tail -n 8 game/custom/i8v11/transplant.log;tail -n 6 game/custom/i8v11/suite.log;tail -n 6 game/custom/i8v11/fin.log;exit 1;}
set -e
python game/custom/i8v13/greffe.py;python game/custom/super/usure_ecu.py sport ecrit;python game/custom/super/plaques_cache.py sport
grep -h "past 31" game/custom/i8v11/fin.log;sha256sum game/custom/i8v13/out/vehicles_cars_sport.rpf|cut -c1-8;date +%H:%M;echo TOUT FINI
