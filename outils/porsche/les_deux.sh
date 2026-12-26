# Porsche puis BMW puis greffe -> porsche/out/pose (jamais en parallele : memoire)
set -e
cd /c/ps5-autoloader/krims-menu/vimod
bash game/custom/porsche/outils/tout.sh || { echo ECHEC PORSCHE; tail -qn 5 game/custom/porsche/assemble.log game/custom/porsche/fin.log; exit 1; }
bash game/custom/i8v11/outils/tout.sh || { echo ECHEC BMW; tail -qn 5 game/custom/i8v11/{transplant,suite,fin}.log; exit 1; }
PYTHONUTF8=1 python game/custom/porsche/outils/greffe.py
grep -hE "vitre phares|past 31|sha" game/custom/porsche/{assemble,fin}.log game/custom/i8v11/fin.log
