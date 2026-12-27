#!/bin/bash
# installe.sh [racine] : remet les scripts de outils/ a la place attendue (game/custom, bin, third_party). N'ecrase aucun fichier existant.
set -e; R=$(cd "$(dirname "$0")/.." && pwd); D=${1:-$R}; O=$R/outils; G=$D/game/custom
pose() { mkdir -p "$2"; cp -rn "$1"/. "$2"/; echo "${2#$D/}"; }
pose $O/super $G/super; pose $O/jantes $G/jantes; pose $O/porsche $G/porsche/outils; pose $O/i8 $G/i8v11/outils; pose $O/plaques_krm $D/plaques_krm
for v in i8v12 i8v13 i8v14; do pose $O/$v $G/$v; done
cp -n $O/finit.sh $O/sport_bmw.sh $G/; mkdir -p $D/bin $D/third_party; cp -n $O/openrage-wsl.cmd $D/bin/; cp -n $O/build_*_wsl.sh $O/build_openrage_rapide.sh $D/third_party/; echo OK
