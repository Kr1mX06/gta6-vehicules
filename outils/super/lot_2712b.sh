S=/c/ps5-autoloader/krims-menu/vimod/game/custom/super;cd $S;export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd
r(){ for k in 1 2 3;do "$@"&&return 0;echo "  essai $k rate, attente";sleep 90;done;echo "ECHEC $*";exit 1;}
bp(){ python bas_pose.py super > bp.txt 2>&1&&grep -aq "^OK" bp.txt;}
im(){ cd ../../..;q=$(cmd //c 'bin\openrage-wsl.cmd' ttpf replace $1 "#$2" $3 -o $4 --srgb 2>&1);k=$(stat -c %s $4 2>/dev/null);cd $S;echo "$q"|tail -1|cut -c1-90;[ "$k" = 554217472 ]&&echo "$q"|grep -q "replaced";}
cp -n tempesta/out/vehicles_cars_super.rpf tempesta/super_avant_bas.rpf
[ -n "$SAUTE" ]||{ r bp;tail -3 bp.txt|cut -c1-150;}
eu(){ [ $(df --output=avail /c|tail -1) -gt 1500000 ]||{ echo "disque plein";return 1;};bash europe.sh rs6 $ET > rs6/journal/chaine2.txt 2>&1;grep -a "FINI rs6" rs6/journal/chaine2.txt;}
ET="limites assemble";r eu;grep -aE "laque|ECRIT verre|poses" rs6/journal/chaine2.txt|cut -c1-140
python plaque_krm.py;C=game/custom/super/tex;r im $C/textures_v15.ttpf 610 game/custom/super/vitello/atlas_krm.png $C/pa.ttpf;r im $C/pa.ttpf 405 game/custom/super/rs6/atlas.png $C/pb.ttpf;mv tex/pb.ttpf tex/textures_v16.ttpf;rm -f "$S/tex/pa.ttpf"
python sort.py vitello tempesta furia|tail -3|cut -c1-120;EU=rs6 python extrait_fin.py rs6|tail -1|cut -c1-120
python baie.py vitello tempesta C:/Users/UTILISATEUR/AppData/Local/Temp/essais/s/275372059355/scratchpad/baie2.png
sha256sum tempesta/out/*.rpf rs6/out/*.rpf tex/textures_v16.ttpf|cut -c1-8,65-120;df -h /c|tail -1;echo LOT FINI
