#!/bin/bash
# Essai BMW i8 en 2 temps, GTA ferme : essai_i8.sh prepare|temoin|bmw|retire
# temoin = bibliotheque de lecture + archive d'ORIGINE ; bmw = pareil + archive BMW ; retire = tout de cote
U=ftp://${PS5_HOST:?adresse PS5}:${FTP_PORT:-2121}; D=/data/krm/i8_desactive; B=/data/homebrew/backports; L=/data/shadowmount/fakelib/libSceAmpr.sprx
A=data/levels/americas/vehicles/vehicles_cars_sport.rpf; SHA=f7a369bd4817743e64d8140a189c1667807bd50b72c3b27315722640d2f7505f
V=$(cd "$(dirname "$0")/../.." && pwd); O=$V/game/donor/vehicles_cars_sport/vehicles_cars_sport.rpf
ferme() { s=$(curl.exe -s -m 8 $U/data/ps5-fg-ng/status.txt | tr -d '\r' | grep -m1 '^state='); [ "$s" = state=waiting-for-game ] || { echo "GTA pas ferme ($s), rien fait"; exit 1; }; }
liste() { curl.exe -s -m 10 "$U$1/" | tr -d '\r' | awk '{print $NF}'; }
a() { liste "$1" | grep -qx "$2"; }
mv_() { curl.exe -s -m 20 -Q "RNFR $1" -Q "RNTO $2" $U/ -o /dev/null; }
retire() {
  if a $B PPSA38500; then
    if a $D PPSA38500; then n=PPSA38500_temoin; else n=PPSA38500; fi
    a $D $n && { echo "$n deja de cote : rien fait"; exit 1; }
    mv_ $B/PPSA38500 $D/$n
  fi
  a /data/shadowmount/fakelib libSceAmpr.sprx && mv_ $L $D/libSceAmpr_sans_journal.sprx
}
pose() {
  a $B PPSA38500 && retire
  a $D $1 && a $D libSceAmpr_sans_journal.sprx || { echo "manque $1 ou bibliotheque"; exit 1; }
  mv_ $D/$1 $B/PPSA38500; mv_ $D/libSceAmpr_sans_journal.sprx $L
}
etat() { echo "en place : $(liste $B | grep -v '^\.' | xargs) / $(liste /data/shadowmount/fakelib | grep -v '^\.' | xargs)"; echo "de cote : $(liste $D | grep -v '^\.' | xargs)"; }
[ "$1" = etat ] && { etat; exit; }
ferme
case "$1" in
prepare)
  [ "$(sha256sum < "$O" | cut -d' ' -f1)" = $SHA ] || { echo "archive d'origine PC abimee"; exit 1; }
  T=$(mktemp -d); W=$(cygpath -m $T)
  curl.exe -s -m 20 -o $W/i "$U$D/PPSA38500/ampr_emu.index" && [ -s $T/i ] || { echo "index absent"; exit 1; }
  curl.exe -s -m 20 --ftp-create-dirs -T $W/i "$U$D/PPSA38500_temoin/ampr_emu.index"
  curl.exe -s -m 600 --ftp-create-dirs -T "$(cygpath -m "$O")" "$U$D/PPSA38500_temoin/$A"
  r=$(curl.exe -s -m 600 "$U$D/PPSA38500_temoin/$A" | sha256sum | cut -d' ' -f1); [ $r = $SHA ] && echo "temoin pret, relu identique" || { echo "copie abimee"; exit 1; };;
temoin) pose PPSA38500_temoin;;
bmw) pose PPSA38500;;
retire) retire;;
*) echo "prepare|temoin|bmw|retire|etat"; exit 1;;
esac
etat
