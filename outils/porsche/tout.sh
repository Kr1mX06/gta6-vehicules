set -e
cd /c/ps5-autoloader/krims-menu/vimod; export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd; unset VIMOD_RAW
W=game/custom/porsche
python -u $W/outils/assemble.py > $W/assemble.log 2>&1
cmd //c "bin\\openrage-wsl.cmd rpf9 list game/custom/porsche/out/comet7/vehicles_cars_sport.rpf --json --exe game/eboot.self.bin" 2>/dev/null > $W/liste.json
python -u $W/outils/fin.py > $W/fin.log 2>&1
echo FINI
