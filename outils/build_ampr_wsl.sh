#!/bin/sh
# libSceAmpr.sprx dans WSL sans Docker, SDK local /opt/ps5-payload-sdk
S=/opt/ps5-payload-sdk; export PS5_PAYLOAD_SDK=$S
ls $S; ls -d $S/target/include/c++ $S/target/include/c++/v1; $S/bin/prospero-llvm-config --version
rm -rf /root/vi/ampr; mkdir -p /root/vi/ampr
tar -C /mnt/c/ps5-autoloader/krims-menu/vimod/third_party/ampr_emu --exclude=./.git -cf - . | tar -C /root/vi/ampr -xf -
cd /root/vi/ampr || exit 1
make -B -j1 verify AMPR_DEBUG_LOG=1 'LOG_DEFINES=-DAMPR_EMU_DEBUG_LOG=1 -DAMPR_EMU_COMMAND_LOG=0 -DAMPR_EMU_DEBUG_LOG_CRITICAL_SYNC_FSYNC=0' > build.log 2>&1
r=$?; echo make=$r; tail -n 25 build.log | cut -c1-600
[ $r = 0 ] || exit $r
D=/mnt/c/ps5-autoloader/krims-menu/vimod/bin; mkdir -p $D
cp out/payload-sdk/libSceAmpr.sprx $D/; ls -la $D; sha256sum $D/libSceAmpr.sprx
