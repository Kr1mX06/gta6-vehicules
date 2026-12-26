# visible.sh <voiture> <glb> : 3 morceaux puis masque.npz
cd /c/ps5-autoloader/krims-menu/vimod; D=game/custom/super/$1; export PYTHONUTF8=1; mkdir -p $D/vis
for p in 0 1 2; do $HOME/scoop/apps/blender/current/blender.exe -b --factory-startup --disable-autoexec --python-exit-code 1 -P game/custom/super/visible.py -- $2 $D/vis/v.npz $p 3 > $D/vis/$p.log 2>&1 & done; wait
python - $D <<'P'
import sys,numpy as np
D=sys.argv[1]+'/vis/';a=[dict(np.load(D+f'v_{p}.npz')) for p in range(3)];a[0]['vu']=sum(x['vu'] for x in a);np.savez(D+'tout.npz',**a[0])
P
python tools/import/masque_visible.py $D/vis/tout.npz $D/vis/v_geo.npz $D/masque.npz
