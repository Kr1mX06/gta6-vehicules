# finit.sh <hyper|sport|super> : assemblage complet + reglages finaux d'une archive, arret net au premier echec
set -eo pipefail;cd /c/ps5-autoloader/krims-menu/vimod/game/custom/super;export PYTHONUTF8=1
case $1 in hyper) V="emerus thrax zorrusso";; sport) V="italirsx";; super) V="vitello furia tempesta";; esac
bash chaine.sh $V 2>&1|tail -25
if [ $1 = sport ];then (cd ../../..;python game/custom/i8v13/greffe.py|tail -2);fi
python drapeau_os.py $1 ecrit|tail -1;python usure_ecu.py $1 ecrit|tail -1;python plaques_cache.py $1|tail -1
case $1 in hyper) python ventilo.py ecrit|tail -1;python helice2.py ecrit|tail -2;O=zorrusso/out/vehicles_cars_c06c9f37.rpf;; sport) python blason911.py ecrit;O=../i8v13/out/vehicles_cars_sport.rpf;; super) python noir_senna.py ecrit|tail -2;O=tempesta/out/vehicles_cars_super.rpf;; esac
case $1 in super) python rattache_volant.py furia ecrit|tail -1;; sport) python rattache_volant.py porsche ecrit|tail -1;; esac
python vraies_matieres.py $1 ecrit|tail -1
for v in $V;do grep -h "past 31" $v/journal/assemble_ecu.log;done;sha256sum $O|cut -c1-8;echo "FINI $1"
