# sport_bmw.sh : BMW refaite + greffe + reglages finaux sport (SF90 non reassemblee)
set -eo pipefail;cd /c/ps5-autoloader/krims-menu/vimod;export PYTHONUTF8=1;date +%H:%M
bash game/custom/i8v11/outils/tout.sh||{ tail -n 8 game/custom/i8v11/transplant.log;tail -n 6 game/custom/i8v11/suite.log;tail -n 6 game/custom/i8v11/fin.log;exit 1;}
python game/custom/i8v13/greffe.py|tail -2;cd game/custom/super
python drapeau_os.py sport ecrit|tail -1;python usure_ecu.py sport ecrit|tail -1;python plaques_cache.py sport|tail -1;python blason911.py ecrit;python rattache_volant.py porsche ecrit|tail -1
python vraies_matieres.py sport ecrit|tail -1;grep -h "past 31" ../i8v11/fin.log;python sort.py bmw porsche italirsx;python feux.py bmw italirsx;sha256sum ../i8v13/out/vehicles_cars_sport.rpf|cut -c1-8;date +%H:%M;echo "FINI sport"
