#!/bin/bash
# v10 : Aventador, logos avant/arriere/volant en vrai relief (textures et index inchanges, meme taille). Attend GTA ferme, envoie, relit sha256, echange.
# pose_v10.sh pose [heures d attente] | retire   (retire = Aventador v9 remise ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/super/vitello/out/vehicles_cars_super.rpf
RC=$B/levels/americas/vehicles/vehicles_cars_super.rpf; TAILLE=92142992
SHA=3609312b73c575a9db427fc3a749751d27d23fa47e22cd501c7e8cf0d61056cb
ferme() { curl.exe -s -m 8 $U/data/ps5-fg-ng/status.txt | tr -d '\r' | grep -m1 '^state=' | grep -qx state=waiting-for-game; }
attend() { while [ $(date +%s) -lt $FIN ]; do ferme && sleep 15 && ferme && return; sleep 20; done; echo "TEMPS ECOULE, rien echange"; exit 1; }
a() { curl.exe -s -m 10 "$U$(dirname "$1")/" | tr -d '\r' | awk '{print $NF}' | grep -qx "$(basename "$1")"; }
mv_() { curl.exe -s -m 20 -Q "RNFR $1" -Q "RNTO $2" $U/ -o /dev/null; a "$2" && ! a "$1"; }
envoie() { # local distant sha
  for i in 1 2 3; do attend; echo "$(date +%T) envoi $(basename $2)"
    curl.exe -s -S -m 1500 -T "$(cygpath -m "$1")" "$U$2"
    [ "$(curl.exe -s -m 1500 "$U$2" | sha256sum | cut -d' ' -f1)" = $3 ] && { echo "$(date +%T) relu identique"; return; }
    echo "relecture differente, essai $i"; done; echo ECHEC; exit 1; }
FIN=$(( $(date +%s) + ${2:-6}*3600 ))
case "$1" in
pose)
  [ "$(sha256sum < "$CAR" | cut -d' ' -f1)" = $SHA ] && [ $(stat -c %s "$CAR") = $TAILLE ] || { echo "fichier PC inattendu"; exit 1; }
  attend; a $RC && ! a $D/super_v9.rpf || { echo "console : etat inattendu"; exit 1; }
  envoie "$CAR" $D/super_v10.rpf $SHA; attend
  mv_ $RC $D/super_v9.rpf || { echo "ECHEC mise de cote v9"; exit 1; }
  mv_ $D/super_v10.rpf $RC || { mv_ $D/super_v9.rpf $RC; echo "ECHEC, v9 remise"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/super_v9.rpf || { echo "v9 absente"; exit 1; }
  mv_ $RC $D/super_v10.rpf && mv_ $D/super_v9.rpf $RC && echo "RETIRE OK" || echo "ECHEC retire, voir listes";;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
