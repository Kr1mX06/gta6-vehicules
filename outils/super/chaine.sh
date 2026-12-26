# chaine.sh <voiture...> : assemblage + cles d'ecusson, l'une apres l'autre ; s'arrete au premier echec
cd /c/ps5-autoloader/krims-menu/vimod/game/custom/super;export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd;unset VIMOD_RAW
for v in "$@";do date +%H:%M;python assemble.py $v > $v/journal/assemble_ecu.log 2>&1||{ echo "ECHEC assemble $v";tail -25 $v/journal/assemble_ecu.log;exit 1;}
grep -a "^taille" $v/journal/assemble_ecu.log;python ecu_fin.py $v||{ echo "ECHEC cles $v";exit 1;};rm -rf $v/out/a;done;date +%H:%M
