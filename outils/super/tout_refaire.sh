# tout_refaire.sh : 3 archives refaites l'une apres l'autre + laque + modeles finaux ressortis ; s'arrete au premier echec
set -eo pipefail;S=/c/ps5-autoloader/krims-menu/vimod/game/custom/super;export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd
f(){ python laque.py $1 ecrit;python loin.py $1 ecrit;python capot_os.py $1 ecrit;echo "LAQUE $1 $(date +%H:%M)"; }
cd $S;bash ../finit.sh super;f super
bash ../finit.sh hyper;f hyper
bash chaine.sh italirsx|tail -5;bash ../sport_bmw.sh;f sport
python sort.py;sha256sum tempesta/out/vehicles_cars_super.rpf zorrusso/out/vehicles_cars_c06c9f37.rpf ../i8v13/out/vehicles_cars_sport.rpf|cut -c1-8;echo TOUT FINI
