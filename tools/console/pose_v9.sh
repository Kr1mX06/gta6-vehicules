#!/bin/bash
# v9 : Aventador sur Vitello (archive super, 1re fois servie : entree index) + textures v9 (ecussons Lamborghini #610, relief plat #627). BMW/Porsche intactes. Attend GTA ferme, envoie, relit sha256.
# pose_v9.sh pose [heures d attente] | retire   (retire = sans Aventador ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/super/vitello/out/vehicles_cars_super.rpf;
RC=$B/levels/americas/vehicles/vehicles_cars_super.rpf
SHA=ede5c4b1c0efe47236a8da1915594e526c42d42e2a6eeedb23522f00fe5e49d8
LOGO=$V/game/custom/super/tex/textures_v9.ttpf; RL=$B/ttdb/vehicles/ttdb_vehicles.ttpf; SHL=9d2ecde6a1b35d1fec585ef6fb472db7780a3795d5730c7530e4c4d7b1039fa7
ferme() { curl.exe -s -m 8 $U/data/ps5-fg-ng/status.txt | tr -d '\r' | grep -m1 '^state=' | grep -qx state=waiting-for-game; }
attend() { while [ $(date +%s) -lt $FIN ]; do ferme && sleep 15 && ferme && return; sleep 20; done; echo "TEMPS ECOULE, rien echange"; exit 1; }
a() { curl.exe -s -m 10 "$U$(dirname "$1")/" | tr -d '\r' | awk '{print $NF}' | grep -qx "$(basename "$1")"; }
mv_() { curl.exe -s -m 20 -Q "RNFR $1" -Q "RNTO $2" $U/ -o /dev/null; a "$2" && ! a "$1"; }
s() { sha256sum < "$1" | cut -d' ' -f1; }
envoie() { # local distant sha
  for i in 1 2 3; do attend; echo "$(date +%T) envoi $(basename $2)"
    curl.exe -s -S -m 1500 -T "$(cygpath -m "$1")" "$U$2"
    [ "$(curl.exe -s -m 1500 "$U$2" | sha256sum | cut -d' ' -f1)" = $3 ] && { echo "$(date +%T) relu identique"; return; }
    echo "relecture differente, essai $i"; done; echo ECHEC; exit 1; }
IDX=/data/homebrew/backports/PPSA38500/ampr_emu.index; E=/app0/data/levels/americas/vehicles/vehicles_cars_super.rpf; T=$V/game/custom/super/index; mkdir -p "$T"
FIN=$(( $(date +%s) + ${2:-6}*3600 ))
# index : relu sur console, sans l'entree -> avec (ou inverse), renvoye, relu
index_() { # + ou -
  curl.exe -s -m 20 "$U$IDX" -o "$(cygpath -m "$T/avant.index")" && [ -s "$T/avant.index" ] || return 1
  if grep -qaF "$E" "$T/avant.index"; then [ "$1" = + ] && { echo "index deja bon"; return 0; }; x="-$E"; else [ "$1" = - ] && return 0; x="$E=$(stat -c %s "$CAR")"; fi
  (cd "$V" && MSYS2_ARG_CONV_EXCL='*' python tools/console/add_ampr_index_entry.py game/custom/super/index/avant.index game/custom/super/index/apres.index "$x") || return 1
  curl.exe -s -S -m 60 -T "$(cygpath -m "$T/apres.index")" "$U$IDX.new" || return 1
  [ "$(curl.exe -s -m 20 "$U$IDX.new" | sha256sum | cut -d' ' -f1)" = "$(s "$T/apres.index")" ] || return 1
  ferme || return 1
  mv_ $IDX $D/ampr_avant_$(date +%H%M%S).index && mv_ $IDX.new $IDX && echo "index ecrit"; }
case "$1" in
pose)
  [ "$(s "$CAR")" = $SHA ] && [ "$(s "$LOGO")" = $SHL ] || { echo "fichier PC inattendu"; exit 1; }
  a $RC && { echo "Aventador deja en place"; exit 1; }
  a $RL && ! a $D/textures_v8.ttpf || { echo "textures : etat inattendu"; exit 1; }
  envoie "$CAR" $D/super_v9.rpf $SHA; envoie "$LOGO" $D/textures_v9.ttpf $SHL
  attend
  mv_ $RL $D/textures_v8.ttpf || { echo "ECHEC mise de cote textures"; exit 1; }
  mv_ $D/textures_v9.ttpf $RL || { mv_ $D/textures_v8.ttpf $RL; echo "ECHEC textures, anciennes remises"; exit 1; }
  mv_ $D/super_v9.rpf $RC && index_ + || { index_ -; mv_ $RC $D/super_v9.rpf; echo "ECHEC voiture/index : voiture retiree, voir listes"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  index_ - || { echo "ECHEC index, rien retire"; exit 1; }
  mv_ $RC $D/super_v9.rpf && mv_ $RL $D/textures_v9.ttpf && mv_ $D/textures_v8.ttpf $RL && echo "RETIRE OK" || echo "ECHEC retire, voir listes";;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $D $(dirname $IDX); do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
