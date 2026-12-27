# lot_2712.sh : Aventador baie complete, Huracan carter, RS6 (S calandre, vernis) ; montages + finitions + images + modeles finaux
set -eo pipefail;S=/c/ps5-autoloader/krims-menu/vimod/game/custom/super;cd $S;export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd
mkdir -p pose_2712;cp -n tempesta/out/vehicles_cars_super.rpf pose_2712/
bash ../finit.sh super;python laque.py super ecrit|tail -1;python loin.py super ecrit|tail -1;python capot_os.py super ecrit|cut -c1-90;VV=vitello python noirs_brillants.py super ecrit|grep verre;python bas_pose.py super|tail -3|cut -c1-160
bash europe.sh rs6 groupes logos limites assemble
python plaque_krm.py;python - <<'P'
import subprocess,os;from PIL import Image
os.chdir('C:/ps5-autoloader/krims-menu/vimod');S='game/custom/super/';T=S+'tex/';src=T+'textures_v15.ttpf'
for i,p,d in((610,S+'vitello/atlas_krm.png','pa'),(405,S+'rs6/atlas.png','pb')):
    q=subprocess.run(['cmd','/c','bin\\openrage-wsl.cmd','ttpf','replace',src,f'#{i}',p,'-o',T+d+'.ttpf','--srgb'],capture_output=True,text=True,encoding='utf8',errors='replace');print((q.stdout+q.stderr)[-90:]);assert q.returncode==0 and os.path.getsize(T+d+'.ttpf')==554217472;src=T+d+'.ttpf'
os.replace(T+'pb.ttpf',T+'textures_v16.ttpf');os.remove(T+'pa.ttpf')
P
python sort.py vitello tempesta furia|tail -3|cut -c1-120;EU=rs6 python extrait_fin.py rs6|tail -1|cut -c1-120
python baie.py vitello tempesta C:/Users/UTILISATEUR/AppData/Local/Temp/essais/s/275372059355/scratchpad/baie2.png
sha256sum tempesta/out/*.rpf rs6/out/*.rpf tex/textures_v16.ttpf|cut -c1-8,65-120;df -h /c|tail -1;echo LOT FINI
