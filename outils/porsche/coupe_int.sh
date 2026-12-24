# coupe.sh <dossier sortie> <budgets...>
cd /c/ps5-autoloader/krims-menu/vimod; R=C:/ps5-autoloader/krims-menu/vimod; Q=$R/game/custom/porsche; O=$1; shift
export VIMOD_TULIP_GLTF=$R/game/donor/vehicles_cars_sport/export/vehicles_cars_sport.rpf/hash_92058099bf07c8f0.fragment/hash_92058099bf07c8f0.gltf VIMOD_DONOR_AXLES=1.2110,-1.2130,-0.0695 VIMOD_BONE_ALIAS=bonnet_mesh=boot_mesh,boot_mesh=bonnet_mesh,taillight_l=taillight_m,taillight_r=taillight_m,taillight_l_glass=taillight_m_glass,taillight_r_glass=taillight_m_glass,Interior=interior PYTHONUTF8=1
BL=$(command -v blender || ls $HOME/scoop/apps/blender/current/blender.exe)
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/import/model_car_groups.py -- $Q/src/porsche_911_cab.glb $R/tools/import/models/porsche_911_cab_int.json $Q/$O "$@" > $Q/$O.log 2>&1; echo "$O code $?"
