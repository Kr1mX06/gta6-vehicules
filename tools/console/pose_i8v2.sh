#!/bin/bash
# BMW v2 + logo : attend GTA ferme, envoie sous nom provisoire, relit sha256, puis echange par renommage.
# pose_i8v2.sh pose [heures d'attente] | retire   (retire = ancienne BMW, logo d'origine ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/i8v2/out/fini/vehicles_cars_sport.rpf; LOGO=$V/game/custom/i8v2/logo/ttdb_vehicles.ttpf
RC=$B/levels/americas/vehicles/vehicles_cars_sport.rpf; RL=$B/ttdb/vehicles/ttdb_vehicles.ttpf
SHA=2e293a14e062fe65ede66b6ee9cf74903ab9840adc4b9ab180a8de1f462c8b1f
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
  [ "$(s "$CAR")" = $SHA ] || { echo "archive PC inattendue"; exit 1; }
  a $D/i8_fenetre.rpf && { echo "i8_fenetre.rpf existe deja : pose deja faite ?"; exit 1; }
  a $RL && { echo "un paquet logo est deja en place, rien fait"; exit 1; }
  envoie "$CAR" $D/i8_v2.rpf $SHA; envoie "$LOGO" $D/logo_v2.ttpf "$(s "$LOGO")"
  attend
  curl.exe -s -m 20 -Q "*MKD $B/ttdb" -Q "*MKD $B/ttdb/vehicles" $U/ -o /dev/null
  a $B/ttdb && a $B/ttdb/vehicles || { echo "dossier logo pas cree, rien echange"; exit 1; }
  mv_ $RC $D/i8_fenetre.rpf || { echo "ECHEC mise de cote"; exit 1; }
  mv_ $D/i8_v2.rpf $RC || { mv_ $D/i8_fenetre.rpf $RC; echo "ECHEC voiture, ancienne remise"; exit 1; }
  mv_ $D/logo_v2.ttpf $RL || { echo "voiture posee, ECHEC logo (logo d'origine reste)"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/i8_fenetre.rpf || { echo "ancienne BMW absente"; exit 1; }
  mv_ $RL $D/logo_v2.ttpf; mv_ $RC $D/i8_v2.rpf && mv_ $D/i8_fenetre.rpf $RC && echo "RETIRE OK";;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $(dirname $RL) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
