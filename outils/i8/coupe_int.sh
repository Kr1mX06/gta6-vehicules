# coupe_int.sh <dossier sortie> <budgets...>
cd /c/ps5-autoloader/krims-menu/vimod; R=C:/ps5-autoloader/krims-menu/vimod; Q=$R/game/custom/i8v11; O=$1; shift
export VIMOD_TULIP_GLTF=$R/game/donor/vehicles_cars_sport/export/vehicles_cars_sport.rpf/hash_62367f8c81abab61.fragment/hash_62367f8c81abab61.gltf VIMOD_DONOR_AXLES=1.3832,-1.3698,0.0521 VIMOD_BONE_ALIAS=taillight_l=brakelight_l,taillight_r=brakelight_r,boot=bodyshell,boot_mesh=bodyshell PYTHONUTF8=1
$HOME/scoop/apps/blender/current/blender.exe -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/import/model_car_groups.py -- $R/game/custom/i8glb/src/source/2015-bmw-i8_xs_car.glb $R/tools/import/models/bmw_i8_vecarz_int.json $Q/$O "$@" > $Q/$O.log 2>&1; echo "$O code $?"
