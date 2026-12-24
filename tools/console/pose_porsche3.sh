#!/bin/bash
# Porsche 911 (place de la Comet S2 Cabrio) + BMW v11 (logo rond), blason recadre + relief efface : attend GTA ferme, envoie sous nom provisoire, relit sha256, puis echange par renommage.
# pose_porsche3.sh pose [heures d attente] | retire   (retire = Porsche v2 et son logo ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/porsche/out/pose/vehicles_cars_sport.rpf; LOGO=$V/game/custom/porsche/logo_v2/ttdb_vehicles.ttpf
RC=$B/levels/americas/vehicles/vehicles_cars_sport.rpf; RL=$B/ttdb/vehicles/ttdb_vehicles.ttpf
SHA=f960fa49c5e9be3395a73c5621beb496ff95d1cd9d8e955e37841b210e15c71e
SHL=6ddd57b61d35cb159e8167c1e599a8be9998f8052c0490a7ddb2d41878935891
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
  [ "$(s "$CAR")" = $SHA ] && [ "$(s "$LOGO")" = $SHL ] || { echo "fichier PC inattendu"; exit 1; }
  a $D/porsche_v2.rpf && { echo "porsche_v2.rpf existe deja : pose deja faite ?"; exit 1; }
  a $RC && a $RL && a $D/porsche_v1.rpf || { echo "Porsche v2 pas en place, rien fait"; exit 1; }
  envoie "$CAR" $D/porsche_v3.rpf $SHA; envoie "$LOGO" $D/logo_porsche_v3.ttpf $SHL
  attend
  mv_ $RC $D/porsche_v2.rpf || { echo "ECHEC mise de cote"; exit 1; }
  mv_ $D/porsche_v3.rpf $RC || { mv_ $D/porsche_v2.rpf $RC; echo "ECHEC, v2 remise"; exit 1; }
  mv_ $RL $D/logo_porsche_v2.ttpf && mv_ $D/logo_porsche_v3.ttpf $RL || {
    a $RL || mv_ $D/logo_porsche_v2.ttpf $RL; mv_ $RC $D/porsche_v3.rpf && mv_ $D/porsche_v2.rpf $RC; echo "ECHEC logo, v2 remise"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/porsche_v2.rpf && a $D/logo_porsche_v2.ttpf || { echo "v2 absente"; exit 1; }
  mv_ $RL $D/logo_porsche_v3.ttpf && mv_ $D/logo_porsche_v2.ttpf $RL && mv_ $RC $D/porsche_v3.rpf && mv_ $D/porsche_v2.rpf $RC && echo "RETIRE OK" || { echo "ECHEC retire, voir listes"; };;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $(dirname $RL) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
