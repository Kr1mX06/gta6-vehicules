cd /c/ps5-autoloader/krims-menu/vimod/game/custom/super;export PYTHONUTF8=1;rm -f */bas/*.vu.npy
for v in "$@";do date +%T;python -u bas.py $v 2>&1|tail -3;done;python vue_bas.py C:/Users/UTILISATEUR/AppData/Local/Temp/essais/s/275372059355/scratchpad/bas.png "$@"
