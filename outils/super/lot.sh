cd /c/ps5-autoloader/krims-menu/vimod/game/custom/super; export PYTHONUTF8=1
for v in "$@"; do timeout 280 python voiture.py $v groupes logos > $v/journal/lot.txt 2>&1; echo "$v $?"; grep -a "ecussons\|^groups\|Error\|ECHEC" $v/journal/lot.txt; timeout 90 python vue_couleur.py $v; done
