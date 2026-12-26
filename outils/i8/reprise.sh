set -e
cd /c/ps5-autoloader/krims-menu/vimod; export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd; unset VIMOD_RAW
W=game/custom/i8v11; F=$W/out/fini/vehicles_cars_sport.rpf; R=C:/ps5-autoloader/krims-menu/vimod
python -u $W/outils/suite_reprise.py >> $W/suite.log 2>&1
python $W/outils/fin_v11.py > $W/fin.log 2>&1
cmd //c "bin\\openrage-wsl.cmd rpf9 list game/custom/i8v11/out/fini/vehicles_cars_sport.rpf --json --exe game/eboot.self.bin" 2>/dev/null > $W/liste.json
python tools/import/retouches_pieces.py $F $W/liste.json $W/from/vehicles_cars_sport.rpf game/donor/vehicles_cars_sport/export/vehicles_cars_sport.rpf
sha256sum < $F; stat -c %s $F; echo FINI
