#!/bin/bash
# Porsche v5 + BMW v12 (interieurs detailles, vitres de porte forme os, vitre phares Porsche) : archive voiture seule, textures inchangees. Attend GTA ferme, envoie, relit sha256, echange par renommage.
# pose_porsche5.sh pose [heures d attente] | retire   (retire = Porsche v4 ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500/data
V=$(cd "$(dirname "$0")/../.." && pwd); CAR=$V/game/custom/porsche/out/pose/vehicles_cars_sport.rpf;
RC=$B/levels/americas/vehicles/vehicles_cars_sport.rpf
SHA=0fd0e1adbeb097774d21a8022c7f0cc787b369469fd4473d2dd97c32db285d66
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
  [ "$(s "$CAR")" = $SHA ] || { echo "fichier PC inattendu"; exit 1; }
  a $D/porsche_v4.rpf && { echo "porsche_v4.rpf existe deja : pose deja faite ?"; exit 1; }
  a $RC && a $D/porsche_v3.rpf || { echo "Porsche v4 pas en place, rien fait"; exit 1; }
  envoie "$CAR" $D/porsche_v5.rpf $SHA
  attend
  mv_ $RC $D/porsche_v4.rpf || { echo "ECHEC mise de cote"; exit 1; }
  mv_ $D/porsche_v5.rpf $RC || { mv_ $D/porsche_v4.rpf $RC; echo "ECHEC, v4 remise"; exit 1; }
  echo "$(date +%T) POSE OK";;
retire)
  ferme || { echo "GTA pas ferme"; exit 1; }
  a $D/porsche_v4.rpf || { echo "v4 absente"; exit 1; }
  mv_ $RC $D/porsche_v5.rpf && mv_ $D/porsche_v4.rpf $RC && echo "RETIRE OK" || { echo "ECHEC retire, voir listes"; };;
*) echo "pose|retire"; exit 1;;
esac
for d in $(dirname $RC) $D; do echo "[$d]"; curl.exe -s -m 10 "$U$d/"; done
