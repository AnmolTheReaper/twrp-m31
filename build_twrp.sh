#!/usr/bin/env bash
# TWRP 12.1 for Galaxy M31 (SM-M315F) with a custom name and theme.
# Run: bash build_twrp.sh     (safe to run again if it stops)
set -eo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

NAME="Anmol"
ACCENT="#FF4F9A"      # main colour
BG="#0D0A1C"          # splash background
HEADER="#0D0A1C"      # splash header
TOP="$HOME/twrp"      # keep inside WSL, never under /mnt/

echo "== 1. packages"
sudo apt update
sudo apt install -y git curl zip unzip bc bison flex build-essential rsync python3 python-is-python3 \
  zlib1g-dev lib32z1-dev libc6-dev-i386 libssl-dev libxml2-utils xsltproc fontconfig python3-pil libncurses6 libtinfo6
for l in ncurses tinfo; do
  [ -e /usr/lib/x86_64-linux-gnu/lib$l.so.5 ] || sudo ln -s lib$l.so.6 /usr/lib/x86_64-linux-gnu/lib$l.so.5
done
mkdir -p "$HOME/bin" "$TOP"
curl -fsSL https://storage.googleapis.com/git-repo-downloads/repo -o "$HOME/bin/repo"
chmod +x "$HOME/bin/repo"
export PATH="$HOME/bin:$PATH"
git config --global user.name  >/dev/null || git config --global user.name "$NAME"
git config --global user.email >/dev/null || git config --global user.email "builder@localhost"
git config --global color.ui false

echo "== 2. source (large download)"
cd "$TOP"
[ -d .repo ] || repo init --depth=1 -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-12.1
repo sync -c -j4 --no-clone-bundle --no-tags
[ -d device/samsung/m31 ] || git clone -b android-12.1 https://github.com/TeamWin/android_device_samsung_m31.git device/samsung/m31

echo "== 3. name and theme"
sed -i "s/^TW_DEVICE_VERSION :=.*/TW_DEVICE_VERSION := $NAME/" device/samsung/m31/BoardConfig.mk
T=bootable/recovery/gui/theme
git -C bootable/recovery checkout -q -- gui/theme     # start from stock colours each run
sed -i "s/#0090CA/$ACCENT/gI" $T/portrait_hdpi/ui.xml $T/portrait_hdpi/splash.xml $T/common/portrait.xml
sed -i -e "s/\(name=\"background_color\" value=\"\)#[0-9A-Fa-f]*/\1$BG/" \
       -e "s/\(name=\"header_color\" value=\"\)#[0-9A-Fa-f]*/\1$HEADER/" \
       -e "s/Recovery Project %tw_version%/$NAME Recovery %tw_version%/" \
       -e "s/<text color=\"%header_color%\">/<text color=\"$ACCENT\">/" $T/portrait_hdpi/splash.xml

sed -i "s/\(name=\"background_color\" value=\"\)#[0-9A-Fa-f]*/\1$BG/" $T/portrait_hdpi/ui.xml
python3 "$HERE/theme.py" "$T"

echo "== 4. build"
export ALLOW_MISSING_DEPENDENCIES=true LC_ALL=C
set +e
source build/envsetup.sh
lunch twrp_m31-eng && mka recoveryimage -j"$(nproc)"
status=$?
set -e
[ $status -eq 0 ] || { echo "BUILD FAILED - send the first 'error:' lines"; exit 1; }

OUT="$TOP/out/target/product/m31"
tar -H ustar -C "$OUT" -cf "$OUT/TWRP-$NAME-m31.tar" recovery.img
ls -lh "$OUT/recovery.img" "$OUT/TWRP-$NAME-m31.tar"
