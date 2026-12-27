# pose lot 2612b (accord Krimo 27/12 01:31 « go envoi ps ») : attend GTA ferme, recopie archive sport posee, puis 5 fichiers
cd /c/ps5-autoloader/krims-menu/vimod/game/custom;U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}
f(){ curl.exe -s -m 8 $U/data/ps5-fg-ng/status.txt|tr -d '\r'|grep -qx state=waiting-for-game; }
FIN=$(($(date +%s)+36000));until f&&sleep 15&&f;do [ $(date +%s) -gt $FIN ]&&{ echo "TEMPS ECOULE";exit 1;};sleep 15;done;echo "$(date +%T) GTA FERME"
curl.exe -s -m 900 -o super/pose_2612/vehicles_cars_sport.rpf $U/data/homebrew/backports/PPSA38500/data/levels/americas/vehicles/vehicles_cars_sport.rpf;sha256sum super/pose_2612/vehicles_cars_sport.rpf|grep -q ^989ff0f9&&echo "$(date +%T) ancienne sport sauvee sur PC (989ff0f9)"||{ echo "COPIE SPORT DIFFERENTE, ARRET";sha256sum super/pose_2612/vehicles_cars_sport.rpf;exit 1;}
bash ../../tools/console/pose_voitures.sh pose 10 super=super/tempesta/out/vehicles_cars_super.rpf sport=super/rs6/out/vehicles_cars_sport.rpf sedan=super/m5/out/vehicles_cars_sedan.rpf tex=super/tex/textures_v15.ttpf jantes=jantes/out5/vehicles_wheels.rpf
