#!/bin/sh
# openrage-cli dans WSL sans Docker (sources deja clonees et patchees)
set -e
mkdir -p /root/vi/src
tar -C /mnt/c/ps5-autoloader/krims-menu/vimod/third_party/openrage --exclude=./.git --exclude=./target -cf - . | tar -C /root/vi/src -xf -
cd /root/vi/src
rustup toolchain install nightly-2026-10-08 --no-self-update --profile minimal -c rustfmt,clippy,rustc-codegen-cranelift-preview -t wasm32-unknown-unknown
export CARGO_TARGET_DIR=/root/vi/target
cargo build --release --bin openrage-cli -j 3
mkdir -p /mnt/c/ps5-autoloader/krims-menu/vimod/bin
cp /root/vi/target/release/openrage-cli /mnt/c/ps5-autoloader/krims-menu/vimod/bin/openrage-cli
ls -la /mnt/c/ps5-autoloader/krims-menu/vimod/bin/openrage-cli
