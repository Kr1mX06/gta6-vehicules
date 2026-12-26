#!/bin/bash
# v8 : BMW (colonne volant entiere deplacee, miroirs, glace retro, portes) + Porsche (blason dans grille de choc du capot). Textures inchangees. Attend GTA ferme, envoie, relit sha256.
# pose_v8.sh pose [heures d attente] | retire   (retire = v7 ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/porsche/out/pose/vehicles_cars_sport.rpf;
RC=$B/levels/americas/vehicles/vehicles_cars_sport.rpf
SHA=544fb6e6479697bd7c7b8047bfe6502d46eed1fade9aa67cadc223f6d962af99
LOGO=$V/game/custom/i8v12/tex/textures_v7.ttpf; RL=$B/ttdb/vehicles/ttdb_vehicles.ttpf; SHL=03d5591a4efbecc3756b9037fc775a1105ebd2e5fae47fe7251253c76014cd0d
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
  a $D/porsche_v7.rpf && { echo "porsche_v7.rpf existe deja : pose deja faite ?"; exit 1; }
  a $RC && a $RL && a $D/porsche_v6.rpf || { echo "v7 pas en place, rien fait"; exit 1; }
  envoie "$CAR" $D/porsche_v8.rpf $SHA
  attend
  mv_ $RC $D/porsche_v7.rpf || { echo "ECHEC mise de cote"; exit 1; }
  mv_ $D/porsche_v8.rpf $RC || { mv_ $D/porsche_v7.rpf $RC; echo "ECHEC, v7 remise"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/porsche_v7.rpf || { echo "v7 absente"; exit 1; }
  mv_ $RC $D/porsche_v8.rpf && mv_ $D/porsche_v7.rpf $RC && echo "RETIRE OK" || { echo "ECHEC retire, voir listes"; };;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
