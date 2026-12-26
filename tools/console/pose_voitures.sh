#!/bin/bash
# Pose generique d'archives de voitures : attend GTA ferme, envoie, relit sha256, met l'ancienne de cote, echange, ajoute l'entree d'index si l'archive n'etait pas encore servie.
# pose_voitures.sh pose <heures> super=<fichier> [hyper=<fichier>] [sport=<fichier>] [tex=<fichier ttpf>] [jantes=<fichier>]
# pose_voitures.sh retire super|hyper|sport|tex   (remet la version d'avant, ou retire l'archive si elle etait nouvelle ; GTA ferme)
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports/PPSA38500
V=$(cd "$(dirname "$0")/../.." && pwd); T=$V/game/custom/super/index; mkdir -p "$T"; IDX=$B/ampr_emu.index; X=data/levels/americas/vehicles
curl_() { curl.exe -s "$@"; }
ferme() { curl_ -m 8 $U/data/ps5-fg-ng/status.txt | tr -d '\r' | grep -m1 '^state=' | grep -qx state=waiting-for-game; }
attend() { while [ $(date +%s) -lt $FIN ]; do ferme && sleep 15 && ferme && return; sleep 20; done; echo "TEMPS ECOULE, reste inchange"; exit 1; }
taille() { curl_ -m 10 "$U$(dirname "$1")/" | tr -d '\r' | awk -v n="$(basename "$1")" '$NF==n{print $5}'; }
nom() { [ $1 = jantes ] && echo vehicles_wheels.rpf || echo vehicles_cars_$1.rpf; }
rp() { [ $1 = tex ] && echo $B/data/ttdb/vehicles/ttdb_vehicles.ttpf || echo $B/$X/$(nom $1); }   # tex = images des ecussons, sans index
a() { [ -n "$(taille "$1")" ]; }
mv_() { curl_ -m 20 -Q "RNFR $1" -Q "RNTO $2" $U/ -o /dev/null; a "$2" && ! a "$1"; }
s() { sha256sum < "$1" | cut -d' ' -f1; }
envoie() { # local distant sha
  for i in 1 2 3; do attend; echo "$(date +%T) envoi $(basename $2)"
    curl_ -S -m 1500 -T "$(cygpath -m "$1")" "$U$2"
    [ "$(curl_ -m 1500 "$U$2" | sha256sum | cut -d' ' -f1)" = $3 ] && { echo "$(date +%T) relu identique"; return; }
    echo "relecture differente, essai $i"; done; echo ECHEC envoi; exit 1; }
index_() { # + ou -, archive, taille
  [ $2 = tex ] && return 0
  local E=/app0/$X/$(nom $2) x
  curl_ -m 20 "$U$IDX" -o "$(cygpath -m "$T/avant.index")" && [ -s "$T/avant.index" ] || return 1
  if grep -qaF "$E" "$T/avant.index"; then [ "$1" = + ] && { echo "index deja bon"; return 0; }; x="-$E"; else [ "$1" = - ] && return 0; x="$E=$3"; fi
  (cd "$V" && MSYS2_ARG_CONV_EXCL='*' python tools/console/add_ampr_index_entry.py game/custom/super/index/avant.index game/custom/super/index/apres.index "$x") || return 1
  curl_ -S -m 60 -T "$(cygpath -m "$T/apres.index")" "$U$IDX.new" || return 1
  [ "$(curl_ -m 20 "$U$IDX.new" | sha256sum | cut -d' ' -f1)" = "$(s "$T/apres.index")" ] && ferme || return 1
  mv_ $IDX $D/ampr_avant_$(date +%H%M%S).index && mv_ $IDX.new $IDX && echo "index ecrit"; }
case "$1" in
pose)
  FIN=$(( $(date +%s) + $2*3600 )); shift 2; H=$(date +%d%H%M); [ $# -gt 0 ] || { echo "aucune archive"; exit 1; }
  for p in "$@"; do n=${p%%=*}; f=${p#*=}; [[ $n =~ ^(super|hyper|sport|sedan|compact|coupe|suv|tex|jantes)$ ]] && [ -s "$f" ] || { echo "argument inattendu : $p"; exit 1; }; done
  attend
  for p in "$@"; do n=${p%%=*}; f=${p#*=}; t=$(taille $(rp $n)); [ -z "$t" ] || [ "$t" = $(stat -c %s "$f") ] || { echo "$n : taille differente de la console ($t)"; exit 1; }; done
  for p in "$@"; do n=${p%%=*}; f=${p#*=}; envoie "$f" $D/${n}_neuf.rpf $(s "$f"); done
  attend
  for p in "$@"; do n=${p%%=*}; f=${p#*=}; R=$(rp $n); O=$D/${n}_avant_$H.rpf; vieux=
    if a $R; then vieux=1; mv_ $R $O || { echo "$n : ECHEC mise de cote"; exit 1; }; fi
    mv_ $D/${n}_neuf.rpf $R && index_ + $n $(stat -c %s "$f") || { [ -n "$vieux" ] || index_ - $n; a $R && mv_ $R $D/${n}_neuf.rpf; [ -n "$vieux" ] && mv_ $O $R; echo "$n : ECHEC, etat d'avant remis, voir listes"; exit 1; }
    echo "$n en place"; done
  echo "$(date +%T) POSE OK";;
retire)
  n=$2; [[ $n =~ ^(super|hyper|sport|sedan|compact|coupe|suv|tex|jantes)$ ]] || { echo "retire super|hyper|sport"; exit 1; }; R=$(rp $n)
  ferme || { echo "GTA pas ferme"; exit 1; }
  O=$(curl_ -m 10 "$U$D/" | tr -d '\r' | awk '{print $NF}' | grep "^${n}_avant_" | sort | tail -1); K=$D/${n}_retiree_$(date +%d%H%M).rpf
  if [ -n "$O" ]; then mv_ $R $K && mv_ $D/$O $R && echo "RETIRE OK, remis $O" || echo "ECHEC, voir listes"
  elif [[ $n =~ ^(hyper|jantes|sedan|compact|coupe|suv)$ ]]; then index_ - $n && mv_ $R $K && echo "RETIRE OK" || echo "ECHEC, voir listes"; else echo "pas de version d'avant"; fi;;
*) sed -n 2,4p "$0"; exit 1;;
esac
for d in $B/$X $B/data/ttdb/vehicles $D; do echo "[$d]"; curl_ -m 10 "$U$d/"; done
