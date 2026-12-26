# coupe.sh <voiture> <carte> <sortie> <budgets...> : variables propres dans <voiture>/env (GLB, FRAG, ARC, ESSIEUX, ALIAS)
cd /c/ps5-autoloader/krims-menu/vimod; R=C:/ps5-autoloader/krims-menu/vimod; Q=$R/game/custom/super/$1; . game/custom/super/$1/env; C=$2; O=$3; shift 3
export VIMOD_TULIP_GLTF=$R/game/donor/$ARC/export/$ARC.rpf/hash_$FRAG.fragment/hash_$FRAG.gltf VIMOD_DONOR_AXLES=$ESSIEUX VIMOD_BONE_ALIAS=$ALIAS PYTHONUTF8=1
$HOME/scoop/apps/blender/current/blender.exe -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/import/model_car_groups.py -- $Q/src/$GLB $R/tools/import/models/$C.json $Q/$O "$@" > $Q/$O.log 2>&1; echo "$O code $?"
