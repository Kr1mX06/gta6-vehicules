# pose lot 2712 (accord Krimo 27/12 09:09 « go »), a lancer SEULEMENT apres voie libre du coordinateur ; GTA ferme attendu par pose_voitures.sh
cd /c/ps5-autoloader/krims-menu/vimod/game/custom
s(){ sha256sum "$1"|grep -q "^$2"||{ echo "EMPREINTE FAUSSE $1";exit 1;};}
s super/tempesta/out/vehicles_cars_super.rpf dbed9230;s super/rs6/out/vehicles_cars_sport.rpf 121e6ff1;s super/tex/textures_v16.ttpf 9272cd13
bash ../../tools/console/pose_voitures.sh pose 1 super=super/tempesta/out/vehicles_cars_super.rpf sport=super/rs6/out/vehicles_cars_sport.rpf tex=super/tex/textures_v16.ttpf
