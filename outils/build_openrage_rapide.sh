#!/bin/sh
# Recompile openrage-cli apres un changement : copie seulement les fichiers nommes (chemins relatifs a openrage)
set -e
A=/mnt/c/ps5-autoloader/krims-menu/vimod/third_party/openrage; B=/root/vi/src
pkill -x tar 2>/dev/null || true
cd $B
for f in $(find . -cmin -3 -type f) "$@"; do cp -p "$A/$f" "$B/$f"; done
for f in "$@"; do touch "$B/$f"; done
export CARGO_TARGET_DIR=/root/vi/target
cargo build --release --bin openrage-cli -j 3
cp /root/vi/target/release/openrage-cli /mnt/c/ps5-autoloader/krims-menu/vimod/bin/openrage-cli
sha256sum /root/vi/target/release/openrage-cli
