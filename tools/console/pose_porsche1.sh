#!/bin/bash
# Porsche 911 (place de la Comet S2 Cabrio) + BMW v9 + blason : attend GTA ferme, envoie sous nom provisoire, relit sha256, puis echange par renommage.
# pose_porsche1.sh pose [heures d'attente] | retire   (retire = BMW v8 seule, logo d avant ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/porsche/out/pose_v1/vehicles_cars_sport.rpf; LOGO=$V/game/custom/porsche/logo/ttdb_vehicles.ttpf
RC=$B/levels/americas/vehicles/vehicles_cars_sport.rpf; RL=$B/ttdb/vehicles/ttdb_vehicles.ttpf
SHA=054a4908d0956959a96d82b8bf01084b4dee40803b137bbbad93521b1aa0e6f3
SHL=be56382aa0ad1aa7d52a79d5c93b1a6f13543b99de8ed3429483e922c6746444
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
FIN=$(( $(date +%s) + ${2:-6}*3600 ))
case "$1" in
pose)
  [ "$(s "$CAR")" = $SHA ] && [ "$(s "$LOGO")" = $SHL ] || { echo "fichiers PC inattendus"; exit 1; }
  a $D/i8_v8.rpf && { echo "i8_v8.rpf existe deja : pose deja faite ?"; exit 1; }
  a $RC && a $RL && a $D/i8_v7.rpf || { echo "BMW v8 ou logo pas en place, rien fait"; exit 1; }
  envoie "$CAR" $D/porsche_v1.rpf $SHA; envoie "$LOGO" $D/logo_porsche.ttpf $SHL
  attend
  mv_ $RC $D/i8_v8.rpf || { echo "ECHEC mise de cote voiture"; exit 1; }
  mv_ $D/porsche_v1.rpf $RC || { mv_ $D/i8_v8.rpf $RC; echo "ECHEC voiture, v8 remise"; exit 1; }
  mv_ $RL $D/logo_bmw_seul.ttpf && mv_ $D/logo_porsche.ttpf $RL || {
    a $RL || mv_ $D/logo_bmw_seul.ttpf $RL; mv_ $RC $D/porsche_v1.rpf && mv_ $D/i8_v8.rpf $RC; echo "ECHEC logo, v8 remise"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/i8_v8.rpf && a $D/logo_bmw_seul.ttpf || { echo "BMW v8 ou son logo absents"; exit 1; }
  mv_ $RL $D/logo_porsche.ttpf && mv_ $D/logo_bmw_seul.ttpf $RL && mv_ $RC $D/porsche_v1.rpf && mv_ $D/i8_v8.rpf $RC && echo "RETIRE OK" || { echo "ECHEC retire, voir listes"; };;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $(dirname $RL) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
